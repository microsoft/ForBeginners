# Copyright (c) Microsoft. All rights reserved.
# Licensed under the MIT license.
# See LICENSE file in the project root for full license information.
import asyncio
import csv
import json
import os
import tempfile
import unittest
from types import ModuleType, SimpleNamespace
from unittest.mock import AsyncMock, Mock, call, patch
from azure.identity.aio import DefaultAzureCredential

from api.search_index_manager import SearchIndexManager
from azure.ai.projects.aio import AIProjectClient
from azure.ai.projects.models._enums import ConnectionType
from azure.core.exceptions import HttpResponseError

connection_string = os.environ.get("AZURE_EXISTING_AIPROJECT_CONNECTION_STRING") if os.environ.get("AZURE_EXISTING_AIPROJECT_CONNECTION_STRING") else os.environ.get("AZURE_AIPROJECT_CONNECTION_STRING")

class MockAsyncIterator:

    def __init__(self, list_data):
        assert list_data and isinstance(list_data, list)
        self._data = list_data

    async def __aiter__(self):
        for dt in self._data:
            yield dt


class TestSearchIndexManager(unittest.IsolatedAsyncioTestCase):
    """Tests for the RAG helper."""

    INPUT_DIR = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'files')
    # INPUT_DIR = os.path.join(
    #     os.path.dirname(
    #         os.path.dirname(
    #             os.path.dirname(os.path.dirname(__file__)))), 'data_')
    EMBEDDINGS_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)),
                                   'src', 'api', 'data', 'embeddings.csv')

    @classmethod
    def setUpClass(cls) -> None:
        super(TestSearchIndexManager, cls).setUpClass()

    def setUp(self) -> None:
        self.search_endpoint = "https://example.search.windows.net"
        self.index_name = "test_index"
        self.embed_key = "unit-test-placeholder"
        self.model = "text-embedding-3-small"
        unittest.TestCase.setUp(self)

    async def test_create_delete_mock(self):
        """Test that if index is deleteed the appropriate error is raised."""
        mock_ix_client = AsyncMock()
        mock_aenter = AsyncMock()
        with patch(
            'api.search_index_manager.SearchIndexClient',
                return_value=mock_ix_client):
            mock_ix_client.__aenter__.return_value = mock_aenter
            rag = self._get_mock_rag(AsyncMock())
            self.assertTrue(await rag.create_index())
            mock_aenter.create_index.assert_called_once()
            mock_aenter.get_index.assert_not_called()
            mock_aenter.create_index.reset_mock()
            mock_aenter.create_index.side_effect = HttpResponseError(
                'Mock http error')
            self.assertFalse(await rag.create_index())
            mock_aenter.create_index.assert_called_once()
            mock_aenter.get_index.assert_called_once()
            with self.assertRaisesRegex(HttpResponseError, 'Mock http error'):
                await rag.create_index(raise_on_error=True)
            await rag.delete_index()
            mock_aenter.create_index.side_effect = ValueError(
                'Mock value error')
            with self.assertRaisesRegex(ValueError, 'Mock value error'):
                await rag.create_index()

            mock_aenter.delete_index.assert_called_once()
            with self.assertRaisesRegex(
                    ValueError,
                    "Unable to perform the operation "
                    "as the index is absent.+"):
                await rag.delete_index()

    async def test_exception_no_dinmensions(self):
        """Test the exception shown if no dimensions were provided."""
        rag = SearchIndexManager(
            endpoint=self.search_endpoint,
            credential=AsyncMock(),
            index_name=self.index_name,
            dimensions=None,
            model=self.model,
            deployment_name="mock_embedding_model",
            embedding_endpoint="",
            embedding_client=AsyncMock(),
            embed_api_key=self.embed_key,
        )
        with self.assertRaisesRegex(
          ValueError, "No embedding dimensions were provided.+"):
            await rag.create_index(vector_index_dimensions=None)

    async def test_exception_different_dimmensions(self):
        """Test the exception shown if dimensions
        and dinensions_override are different."""
        rag = SearchIndexManager(
            endpoint=self.search_endpoint,
            credential=AsyncMock(),
            index_name=self.index_name,
            dimensions=41,
            model=self.model,
            embedding_client=AsyncMock(),
            deployment_name=self.model,
            embedding_endpoint=self.search_endpoint,
            embed_api_key=self.embed_key,
        )
        with self.assertRaisesRegex(
                ValueError,
                "vector_index_dimensions is different "
                "from dimensions provided to constructor."):
            await rag.create_index(vector_index_dimensions=42)

    @unittest.skip("Classic live test requires migration and approved disposable Azure scope.")
    async def test_e2e(self):
        """Run search end to end."""
        async with DefaultAzureCredential() as creds:
            async with AIProjectClient.from_connection_string(
                credential=creds,
                conn_str=connection_string,
            ) as project:
                aoai_connection = await project.connections.get_default(
                    connection_type=ConnectionType.AZURE_OPEN_AI,
                    include_credentials=True)
                self.assertIsNotNone(aoai_connection)
                rag = SearchIndexManager(
                    endpoint=self.search_endpoint,
                    credential=creds,
                    index_name=self.index_name,
                    dimensions=100,
                    model=self.model,
                    deployment_name=self.model,
                    embedding_endpoint=aoai_connection.endpoint_url,
                    embed_api_key=aoai_connection.key,
                )
                self.assertTrue(await rag.create_index(raise_on_error=True))
                await rag.upload_documents(
                    os.path.join(
                        os.path.dirname(
                            os.path.dirname(
                                __file__)), 'data', 'embeddings.csv'))

                result = await rag.search(
                    "What is the temperature rating "
                    "of the cozynights sleeping bag?")
                result_semantic = await rag.semantic_search(
                    "What is the temperature rating "
                    "of the cozynights sleeping bag?")
                await rag.delete_index()
                await rag.close()
                self.assertTrue(bool(result), "The regular search is empty.")
                self.assertTrue(bool(result_semantic), "The semantic search is empty.")

    async def test_life_cycle_mock(self):
        """Test create, upload, search and delete"""
        mock_ix_client = AsyncMock()
        mock_aenter = AsyncMock()
        mock_serch_client = AsyncMock()
        mock_serch_client.search.return_value = MockAsyncIterator([
            {'token': 'a', 'title': 'a.txt'},
            {'token': 'b', 'title': 'b.txt'}
        ])
        with patch(
            'api.search_index_manager.SearchIndexClient',
                return_value=mock_ix_client):
            with patch(
                'api.search_index_manager.SearchClient',
                    return_value=mock_serch_client):
                mock_ix_client.__aenter__.return_value = mock_aenter
                rag = self._get_mock_rag(AsyncMock())
                self.assertTrue(await rag.create_index())

                # Upload documents.
                await rag.upload_documents(
                    TestSearchIndexManager.EMBEDDINGS_FILE)
                mock_serch_client.upload_documents.assert_called_once()

                search_result = await rag.search('test')
                mock_serch_client.search.assert_called_once()
                self.assertEqual(search_result,
                                 "a, source: a.txt\n------\nb, source: b.txt")

    async def test_search_yields_during_delay(self):
        rag = self._get_mock_rag(AsyncMock())
        rag._index = Mock()
        rag._client = AsyncMock()
        rag._client.search.return_value = MockAsyncIterator([
            {'token': 'result', 'title': 'source.md'}
        ])

        search_task = asyncio.create_task(rag.search('test'))
        await asyncio.sleep(0)
        self.assertFalse(search_task.done(), "Search blocked the event loop")
        self.assertEqual(await search_task, "result, source: source.md")

    async def test_embeddings_keep_file_boundaries(self):
        embedding_client = AsyncMock()
        embedding_client.embeddings.create.return_value = SimpleNamespace(data=[
            SimpleNamespace(embedding=[1]),
            SimpleNamespace(embedding=[2]),
            SimpleNamespace(embedding=[3]),
            SimpleNamespace(embedding=[4]),
        ])
        rag = self._get_mock_rag(embedding_client)
        tokenizer = ModuleType("nltk.tokenize")
        tokenizer.sent_tokenize = Mock(side_effect=lambda line: line.split('|'))
        with tempfile.TemporaryDirectory() as d:
            first = os.path.join(d, 'first.md')
            second = os.path.join(d, 'second.md')
            with open(first, 'w', encoding='utf-8') as f:
                f.write('First sentence.|Second sentence.|Another first-file sentence.')
            with open(second, 'w', encoding='utf-8') as f:
                f.write('Third sentence.|Fourth sentence.|Fifth sentence.')
            output = os.path.join(d, 'embeddings.csv')
            with patch.dict("sys.modules", {"nltk": ModuleType("nltk"), "nltk.tokenize": tokenizer}), patch(
                "api.search_index_manager.glob.glob", return_value=[first, second]
            ):
                await rag.build_embeddings_file(d, output, sentences_per_embedding=2)
            with open(output, newline='', encoding='utf-8') as fp:
                rows = list(csv.DictReader(fp))

        self.assertEqual(
            [(row['token'], row['title']) for row in rows],
            [
                ('First sentence. Second sentence.', 'first.md'),
                ('Another first-file sentence.', 'first.md'),
                ('Third sentence. Fourth sentence.', 'second.md'),
                ('Fifth sentence.', 'second.md'),
            ],
        )

    async def test_build_embeddings_file_mock(self):
        """Generate grounded CSV rows using the current OpenAI embeddings API."""
        for size, count in ((2, 5), (4, 5), (1, 2001)):
            with self.subTest(sentences_per_embedding=size, sentence_count=count):
                sentences = [
                    f"This is sentence {i} with information about Contoso products and their specifications."
                    for i in range(count)
                ]
                chunks = [
                    ' '.join(sentences[i:i+size])
                    for i in range(0, len(sentences), size)
                ]
                embedding_client = AsyncMock()
                embedding_client.embeddings.create.side_effect = [
                    SimpleNamespace(data=[
                        SimpleNamespace(embedding=[i, i])
                        for i in range(start, min(start + 2000, len(chunks)))
                    ])
                    for start in range(0, len(chunks), 2000)
                ]
                rag = SearchIndexManager(
                    endpoint=self.search_endpoint,
                    credential=AsyncMock(),
                    index_name=self.index_name,
                    dimensions=2,
                    model=self.model,
                    deployment_name="embedding-deployment",
                    embedding_endpoint=self.search_endpoint,
                    embed_api_key=self.embed_key,
                    embedding_client=embedding_client
                )
                tokenizer = ModuleType("nltk.tokenize")
                tokenizer.sent_tokenize = Mock(side_effect=lambda line: line.split('|'))
                nltk = ModuleType("nltk")
                nltk.download = Mock(side_effect=AssertionError("Unexpected download"))
                with tempfile.TemporaryDirectory() as d:
                    files = {'input.md': sentences[:2000]}
                    if count > 2000:
                        files['last.md'] = sentences[2000:]
                    for name, content in files.items():
                        with open(os.path.join(d, name), 'w', encoding='utf-8') as f:
                            f.write('|'.join(content))
                    out_file = os.path.join(d, 'embeddings.csv')
                    with patch.dict("sys.modules", {"nltk": nltk, "nltk.tokenize": tokenizer}), patch(
                        "api.search_index_manager.glob.glob",
                        return_value=[os.path.join(d, name) for name in files],
                    ):
                        await rag.build_embeddings_file(d, out_file, size)
                    with open(out_file, newline='', encoding='utf-8') as fp:
                        rows = list(csv.DictReader(fp))
                    self.assertEqual(len(rows), len(chunks))
                    for index, row in enumerate(rows):
                        self.assertEqual(row['token'], chunks[index])
                        self.assertEqual(json.loads(row['embedding']), [index, index])
                        self.assertEqual(row['title'], 'input.md' if index * size < 2000 else 'last.md')
                expected_calls = [
                    call(input=chunks[i:i+2000], dimensions=2, model="embedding-deployment")
                    for i in range(0, len(chunks), 2000)
                ]
                embedding_client.embeddings.create.assert_has_awaits(expected_calls)
                self.assertEqual(embedding_client.embeddings.create.await_count, len(expected_calls))
                nltk.download.assert_not_called()

    async def test_build_embeddings_rejects_invalid_configuration(self):
        with tempfile.TemporaryDirectory() as d:
            output = os.path.join(d, "embeddings.csv")
            for client, path, size, error in [
                (None, d, 4, ValueError),
                (AsyncMock(), d, 0, ValueError),
                (AsyncMock(), d, -1, ValueError),
                (AsyncMock(), os.path.join(d, "missing"), 4, NotADirectoryError),
            ]:
                with self.subTest(path=path, size=size, error=error):
                    with self.assertRaises(error):
                        await self._get_mock_rag(client).build_embeddings_file(path, output, size)
                    self.assertFalse(os.path.exists(output))

    @unittest.skip("Classic live test requires migration and approved disposable Azure scope.")
    async def test_build_embeddings_file(self):
        """Use this test to build the new
        embeddings file in the data directory."""
        async with DefaultAzureCredential() as creds:
            async with AIProjectClient.from_connection_string(
                credential=creds,
                conn_str=connection_string,
            ) as project:
                aoai_connection = await project.connections.get_default(
                    connection_type=ConnectionType.AZURE_OPEN_AI)
                self.assertIsNotNone(aoai_connection)
                async with (
                  await project.inference.get_embeddings_client()) as embed:
                    rag = SearchIndexManager(
                        endpoint=self.search_endpoint,
                        credential=creds,
                        index_name=self.index_name,
                        dimensions=100,
                        model=self.model,
                        deployment_name=self.model,
                        embedding_endpoint=aoai_connection.endpoint_url,
                        embed_api_key=self.embed_key,
                        embedding_client=embed
                    )
                    await rag.build_embeddings_file(
                        input_directory=TestSearchIndexManager.INPUT_DIR,
                        output_file=TestSearchIndexManager.EMBEDDINGS_FILE,
                        sentences_per_embedding=10
                    )

    @unittest.skip("Classic live test requires migration and approved disposable Azure scope.")
    async def test_get_or_create(self):
        """Test index_name creation."""
        async with DefaultAzureCredential() as cred:
            self.AssertTrue(await SearchIndexManager.create_index(
                endpoint=self.search_endpoint,
                credential=cred,
                index_name=self.index_name,
                dimensions=100))
            self.AssertFalse(await SearchIndexManager.create_index(
                endpoint=self.search_endpoint,
                credential=cred,
                index_name=self.index_name,
                dimensions=100500))

    def _get_mock_rag(self, embedding_client):
        """Return the mock RAG """
        return SearchIndexManager(
            endpoint=self.search_endpoint,
            credential=AsyncMock(),
            index_name=self.index_name,
            dimensions=100,
            model="mock_embedding_model",
            deployment_name="mock_embedding_model",
            embedding_client=embedding_client,
            embedding_endpoint="",
            embed_api_key=self.embed_key

        )


if __name__ == "__main__":
    # import sys;sys.argv = ['', 'Test.testName']
    unittest.main()
