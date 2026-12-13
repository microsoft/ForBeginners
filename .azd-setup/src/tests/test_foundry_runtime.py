"""Offline contract tests for the current Foundry Agents integration."""

import importlib.util
import csv
import json
import os
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock, MagicMock, patch

import fastapi
import httpx
from azure.ai.projects.models import (
    AgentVersionDetails,
    ApiKeyCredentials,
    ConnectionType,
    FileSearchTool,
    PromptAgentDefinition,
)
from openai.types.responses.response_output_text import AnnotationFileCitation, AnnotationURLCitation

from api.agents import get_agent_version
from api import routes
from api import main

SOURCE = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("agent_bootstrap", SOURCE / "gunicorn.conf.py")
bootstrap = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bootstrap)


class AsyncItems:
    def __init__(self, items):
        self.items = items

    def __aiter__(self):
        return self.iterate()

    async def iterate(self):
        for item in self.items:
            yield item


class Stream(AsyncItems):
    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        self.closed = True


def message(text, role="assistant", annotations=None):
    return SimpleNamespace(
        type="message", role=role,
        content=[SimpleNamespace(type="output_text", text=text, annotations=annotations or [])],
    )


class FoundryRuntimeTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.agent = AgentVersionDetails(
            id="sample:2", name="sample", version="2",
            definition=PromptAgentDefinition(
                model="chat-deployment", instructions="Use the documents.",
                tools=[FileSearchTool(vector_store_ids=["vs_docs"])],
            ),
        )
        self.client = MagicMock()
        self.client.conversations.create = AsyncMock(return_value=SimpleNamespace(id="conv_new"))
        self.client.conversations.retrieve = AsyncMock(return_value=SimpleNamespace(id="conv_existing"))
        self.client.conversations.items.create = AsyncMock()
        self.app = fastapi.FastAPI()
        self.app.include_router(routes.router)
        self.app.state.agent = self.agent
        self.app.state.openai_client = self.client
        self.http = httpx.AsyncClient(
            transport=httpx.ASGITransport(app=self.app), base_url="http://test",
        )

    async def asyncTearDown(self):
        await self.http.aclose()

    async def test_resolves_explicit_version_and_rejects_classic_id(self):
        project = MagicMock()
        project.agents.get_version = AsyncMock(return_value=self.agent)
        with patch.dict(os.environ, {"AZURE_EXISTING_AGENT_ID": "sample:2"}):
            self.assertIs(await get_agent_version(project), self.agent)
        project.agents.get_version.assert_awaited_once_with(agent_name="sample", agent_version="2")
        with patch.dict(os.environ, {"AZURE_EXISTING_AGENT_ID": "asst_classic"}):
            with self.assertRaisesRegex(ValueError, "classic"):
                await get_agent_version(project)

    async def test_resolves_latest_version_by_name(self):
        project = MagicMock()
        project.agents.get = AsyncMock(
            return_value=SimpleNamespace(versions=SimpleNamespace(latest=self.agent)),
        )
        with patch.dict(os.environ, {
            "AZURE_EXISTING_AGENT_ID": "", "AZURE_AI_AGENT_ID": "", "AZURE_AI_AGENT_NAME": "sample",
        }):
            self.assertIs(await get_agent_version(project), self.agent)
        project.agents.get.assert_awaited_once_with(agent_name="sample")

    async def test_startup_owns_and_closes_async_clients_and_credential(self):
        project = MagicMock()
        project.close = AsyncMock()
        project.get_openai_client.return_value = self.client
        self.client.close = AsyncMock()
        credential = MagicMock()
        credential.close = AsyncMock()
        with patch.object(main, "DefaultAzureCredential", return_value=credential), patch.object(
            main, "AIProjectClient", return_value=project,
        ) as constructor, patch.object(
            main, "get_agent_version", new_callable=AsyncMock, return_value=self.agent,
        ), patch.object(main, "enable_trace", False), patch.object(main, "logger", MagicMock()):
            async with main.lifespan(self.app):
                self.assertIs(self.app.state.openai_client, self.client)
                self.assertIs(self.app.state.agent, self.agent)
            self.assertNotIn("api_version", constructor.call_args.kwargs)
        project.close.assert_awaited_once()
        self.client.close.assert_awaited_once()
        credential.close.assert_awaited_once()

    async def test_chat_reuses_conversation_and_preserves_sse_contract(self):
        completed = message("Grounded answer")
        stream = Stream([
            SimpleNamespace(type="response.output_text.delta", delta="Grounded "),
            SimpleNamespace(type="response.completed", response=SimpleNamespace(output=[completed])),
        ])
        self.client.responses.create = AsyncMock(return_value=stream)
        self.http.cookies.update({"thread_id": "conv_existing", "agent_id": self.agent.id})
        response = await self.http.post("/chat", json={"message": "Question"})
        self.assertEqual(response.status_code, 200)
        self.client.conversations.retrieve.assert_awaited_once_with(conversation_id="conv_existing")
        self.client.conversations.items.create.assert_awaited_once_with(
            conversation_id="conv_existing",
            items=[{"type": "message", "role": "user", "content": "Question"}],
        )
        self.client.responses.create.assert_awaited_once_with(
            conversation="conv_existing", stream=True, tool_choice="required",
            extra_body={"agent_reference": {
                "name": "sample", "version": "2", "type": "agent_reference",
            }},
        )
        events = [json.loads(line[6:]) for line in response.text.splitlines() if line.startswith("data: ")]
        self.assertEqual([e["type"] for e in events], [
            "message", "completed_message", "thread_run", "stream_end",
        ])
        self.assertEqual(events[1]["content"], "Grounded answer")
        self.assertTrue(stream.closed)
        self.assertEqual(response.cookies["thread_id"], "conv_existing")

    async def test_history_resets_classic_cookie_and_excludes_tool_calls(self):
        self.http.cookies.update({"thread_id": "thread_old", "agent_id": self.agent.id})
        self.client.conversations.items.list.return_value = AsyncItems([
            SimpleNamespace(type="file_search_call"), message("Answer"), message("Question", role="user"),
        ])
        response = await self.http.get("/chat/history")
        self.assertEqual(response.status_code, 200)
        self.client.conversations.create.assert_awaited_once()
        self.client.conversations.retrieve.assert_not_awaited()
        self.client.conversations.items.list.assert_called_once_with(
            conversation_id="conv_new", order="desc",
        )
        self.assertEqual([item["content"] for item in response.json()], ["Answer", "Question"])
        self.assertEqual(response.json()[0]["created_at"], "")
        self.assertEqual(response.cookies["thread_id"], "conv_new")

    async def test_failed_response_reports_error_and_terminates_stream(self):
        self.client.responses.create = AsyncMock(return_value=Stream([
            SimpleNamespace(type="response.failed"),
        ]))
        response = await self.http.post("/chat", json={"message": "Question"})
        events = [json.loads(line[6:]) for line in response.text.splitlines() if line.startswith("data: ")]
        self.assertEqual([e["type"] for e in events], ["error", "stream_end"])
        self.assertIn("message", events[0]["error"])

    async def test_agent_endpoint_keeps_flat_model_and_tools(self):
        response = await self.http.get("/agent")
        self.assertEqual(response.json()["model"], "chat-deployment")
        self.assertEqual(response.json()["tools"][0]["vector_store_ids"], ["vs_docs"])

    async def test_file_search_uploads_original_files_before_creating_agent_version(self):
        project = MagicMock()
        openai = MagicMock()
        project.get_openai_client.return_value.__aenter__ = AsyncMock(return_value=openai)
        openai.vector_stores.create = AsyncMock(return_value=SimpleNamespace(id="vs_docs"))
        openai.vector_stores.files.upload_and_poll = AsyncMock(
            return_value=SimpleNamespace(id="file_docs", status="completed"),
        )
        project.agents.create_version = AsyncMock(return_value=self.agent)
        filename = bootstrap.FILES_NAMES[0]
        with patch.dict(os.environ, {
            "AZURE_AI_SEARCH_INDEX_NAME": "", "AZURE_AI_AGENT_NAME": "sample",
            "AZURE_AI_AGENT_DEPLOYMENT_NAME": "chat-deployment",
        }), patch.object(bootstrap, "FILES_NAMES", [filename]):
            await bootstrap.create_agent(project, MagicMock())
        call = openai.vector_stores.files.upload_and_poll.await_args
        self.assertEqual(call.kwargs["vector_store_id"], "vs_docs")
        self.assertEqual(Path(call.kwargs["file"].name), SOURCE / "files" / filename)
        definition = project.agents.create_version.await_args.kwargs["definition"]
        self.assertIsInstance(definition, PromptAgentDefinition)
        self.assertEqual(definition.tools[0].vector_store_ids, ["vs_docs"])

    async def test_failed_file_ingestion_never_creates_ungrounded_agent(self):
        project = MagicMock()
        openai = MagicMock()
        project.get_openai_client.return_value.__aenter__ = AsyncMock(return_value=openai)
        openai.vector_stores.create = AsyncMock(return_value=SimpleNamespace(id="vs_failed"))
        openai.vector_stores.delete = AsyncMock()
        openai.vector_stores.files.upload_and_poll = AsyncMock(
            return_value=SimpleNamespace(status="failed"),
        )
        project.agents.create_version = AsyncMock()
        with patch.dict(os.environ, {"AZURE_AI_SEARCH_INDEX_NAME": ""}), patch.object(
            bootstrap, "FILES_NAMES", bootstrap.FILES_NAMES[:1],
        ):
            with self.assertRaisesRegex(RuntimeError, "ingestion failed"):
                await bootstrap.create_agent(project, MagicMock())
        project.agents.create_version.assert_not_awaited()
        openai.vector_stores.delete.assert_awaited_once_with("vs_failed")

    async def test_search_tool_uses_current_connection_schema(self):
        project = MagicMock()
        project.connections.list.return_value = AsyncItems([
            SimpleNamespace(type=ConnectionType.AZURE_AI_SEARCH, id="/project/connections/search"),
        ])
        with patch.dict(os.environ, {"AZURE_AI_SEARCH_INDEX_NAME": "products"}), patch.object(
            bootstrap, "create_index_maybe", new_callable=AsyncMock,
        ) as create_index:
            tool = await bootstrap.get_available_tool(project, MagicMock())
        create_index.assert_awaited_once()
        index = tool.azure_ai_search.indexes[0]
        self.assertEqual(index.project_connection_id, "/project/connections/search")
        self.assertEqual(index.index_name, "products")
        project.get_openai_client.assert_not_called()

    async def test_configured_search_does_not_silently_change_grounding(self):
        project = MagicMock()
        project.connections.list.return_value = AsyncItems([])
        with patch.dict(os.environ, {"AZURE_AI_SEARCH_INDEX_NAME": "products"}):
            with self.assertRaisesRegex(RuntimeError, "requires an Azure AI Search connection"):
                await bootstrap.get_available_tool(project, MagicMock())
        project.get_openai_client.assert_not_called()

    async def test_search_initialization_uploads_bundled_vectors_with_matching_dimensions(self):
        project = MagicMock()
        project.connections.get_default = AsyncMock(return_value=SimpleNamespace(
            credentials=ApiKeyCredentials(api_key="offline-test-key"),
            target="https://example.openai.azure.com/",
        ))
        manager = MagicMock()
        manager.create_index = AsyncMock(return_value=True)
        manager.upload_documents = AsyncMock()
        manager.close = AsyncMock()
        with patch.dict(os.environ, {
            "AZURE_AI_SEARCH_ENDPOINT": "https://example.search.windows.net/",
            "AZURE_AI_EMBED_DEPLOYMENT_NAME": "text-embedding-3-small",
            "AZURE_AI_SEARCH_INDEX_NAME": "products",
            "AZURE_AI_EMBED_DIMENSIONS": "100",
        }), patch("api.search_index_manager.SearchIndexManager", return_value=manager):
            await bootstrap.create_index_maybe(project, MagicMock())
        path = Path(manager.upload_documents.await_args.args[0])
        self.assertEqual(path, SOURCE / "api" / "data" / "embeddings.csv")
        with path.open(newline="") as file:
            row = next(csv.DictReader(file))
        dimensions = len(json.loads(row["embedding"]))
        manager.create_index.assert_awaited_once_with(vector_index_dimensions=dimensions)
        manager.close.assert_awaited_once()


class CitationTests(unittest.TestCase):
    def test_file_and_url_citations_keep_frontend_character_offsets(self):
        text = "Answer fileciteturn0file0 and web"
        file_citation = AnnotationFileCitation(
            type="file_citation", file_id="file_docs", filename="products.md", index=0,
        )
        url_citation = AnnotationURLCitation(
            type="url_citation", url="https://example.com", title="Web",
            start_index=len(text) - 3, end_index=len(text),
        )
        result = routes.get_message_and_annotations(message(text, annotations=[file_citation, url_citation]))
        for annotation, expected in zip(result["annotations"], ["fileciteturn0file0", "web"]):
            self.assertEqual(text[annotation["start_index"]:annotation["end_index"]], expected)
        self.assertEqual(result["annotations"][0]["file_name"], "products.md")
        self.assertEqual(result["annotations"][1]["url_citation"]["title"], "Web")

    def test_file_citation_without_marker_does_not_replace_answer_text(self):
        citation = AnnotationFileCitation(
            type="file_citation", file_id="file_docs", filename="products.md", index=5,
        )
        result = routes.get_message_and_annotations(message("Answer", annotations=[citation]))
        annotation = result["annotations"][0]
        self.assertEqual(annotation["start_index"], len("Answer"))
        self.assertEqual(annotation["end_index"], len("Answer"))


if __name__ == "__main__":
    unittest.main()
