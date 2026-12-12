# Copyright (c) Microsoft. All rights reserved.
# Licensed under the MIT license.

import json
import logging
import os
import re
import secrets
from datetime import datetime
from typing import Dict, Optional

import fastapi
from fastapi import Depends, HTTPException, Request, status
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.templating import Jinja2Templates
from opentelemetry import trace
from opentelemetry.trace.propagation.tracecontext import TraceContextTextMapPropagator

from .agents import agent_details, agent_reference

logger = logging.getLogger("azureaiapp")
logging.getLogger("azure.core.pipeline.policies.http_logging_policy").setLevel(logging.WARNING)
tracer = trace.get_tracer(__name__)
templates = Jinja2Templates(directory=os.path.join(os.path.dirname(__file__), "templates"))
router = fastapi.APIRouter()
security = HTTPBasic()
username = os.getenv("WEB_APP_USERNAME")
password = os.getenv("WEB_APP_PASSWORD")
basic_auth = username and password


def authenticate(credentials: Optional[HTTPBasicCredentials] = Depends(security)) -> None:
    if not basic_auth:
        return
    correct_username = secrets.compare_digest(credentials.username, username)
    correct_password = secrets.compare_digest(credentials.password, password)
    if not (correct_username and correct_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Basic"},
        )


auth_dependency = Depends(authenticate) if basic_auth else None


def get_agent(request: Request):
    return request.app.state.agent


def get_openai_client(request: Request):
    return request.app.state.openai_client


def serialize_sse_event(data: Dict) -> str:
    return f"data: {json.dumps(data)}\n\n"


def get_message_and_annotations(message) -> Dict:
    """Translate Responses text/citations into the existing frontend contract."""
    content = ""
    annotations = []
    for part in message.content:
        if part.type == "refusal":
            content += part.refusal
            continue
        if part.type not in ("output_text", "input_text"):
            continue
        text = part.text
        offset = len(content)
        for citation in getattr(part, "annotations", []):
            annotation = citation.model_dump()
            if citation.type == "url_citation":
                annotation.update(
                    file_name=citation.title,
                    start_index=offset + citation.start_index,
                    end_index=offset + citation.end_index,
                    text=text[citation.start_index:citation.end_index],
                )
                annotation["url_citation"] = {"url": citation.url, "title": citation.title}
            elif citation.type == "file_citation":
                # Responses file citations have a file-list index, not character offsets.
                marker = re.search(r"filecite[^]*file" + str(citation.index) + r"", text)
                start, end = marker.span() if marker else (len(text), len(text))
                annotation.update(
                    file_name=citation.filename,
                    start_index=offset + start,
                    end_index=offset + end,
                    text=text[start:end],
                )
                annotation["file_citation"] = {"file_id": citation.file_id}
            else:
                continue
            annotations.append(annotation)
        content += text
    return {"content": content, "annotations": sorted(annotations, key=lambda a: a["start_index"])}


async def get_conversation(request, client, agent):
    # Keep the cookie names so the frontend's "new thread" action still works.
    conversation_id = request.cookies.get("thread_id")
    if conversation_id and conversation_id.startswith("conv_") and request.cookies.get("agent_id") == agent.id:
        return await client.conversations.retrieve(conversation_id=conversation_id)
    return await client.conversations.create()


def set_conversation_cookies(response, conversation, agent):
    response.set_cookie("thread_id", conversation.id)
    response.set_cookie("agent_id", agent.id)
    return response


@router.get("/", response_class=HTMLResponse)
async def index(request: Request, _=auth_dependency):
    return templates.TemplateResponse("index.html", {"request": request})


async def get_result(client, conversation_id, agent, carrier):
    ctx = TraceContextTextMapPropagator().extract(carrier=carrier)
    with tracer.start_as_current_span("get_result", context=ctx):
        try:
            async with await client.responses.create(
                conversation=conversation_id,
                stream=True,
                tool_choice="required",
                extra_body={"agent_reference": agent_reference(agent)},
            ) as stream:
                async for event in stream:
                    if event.type == "response.output_text.delta":
                        yield serialize_sse_event({"content": event.delta, "type": "message"})
                    elif event.type == "response.completed":
                        completed = {"content": "", "annotations": [], "type": "completed_message"}
                        for item in event.response.output:
                            if item.type == "message":
                                formatted = get_message_and_annotations(item)
                                offset = len(completed["content"])
                                for annotation in formatted["annotations"]:
                                    annotation["start_index"] += offset
                                    annotation["end_index"] += offset
                                completed["content"] += formatted["content"]
                                completed["annotations"].extend(formatted["annotations"])
                        yield serialize_sse_event(completed)
                        yield serialize_sse_event({
                            "type": "thread_run",
                            "content": f"Response status: completed, conversation ID: {conversation_id}",
                        })
                    elif event.type in ("response.failed", "response.incomplete", "error"):
                        yield serialize_sse_event({
                            "type": "error",
                            "error": {"message": "The agent could not complete this response. Please try again."},
                        })
        except Exception:
            logger.exception("Exception while streaming a Foundry response")
            yield serialize_sse_event({
                "type": "error", "error": {"message": "An internal error has occurred."},
            })
        yield serialize_sse_event({"type": "stream_end"})


@router.get("/chat/history")
async def history(
    request: Request,
    client=Depends(get_openai_client),
    agent=Depends(get_agent),
    _=auth_dependency,
):
    try:
        conversation = await get_conversation(request, client, agent)
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Unable to open the conversation") from exc
    try:
        content = []
        async for message in client.conversations.items.list(conversation_id=conversation.id, order="desc"):
            if message.type != "message":
                continue
            formatted = get_message_and_annotations(message)
            formatted["role"] = message.role
            created_at = getattr(message, "created_at", None)
            formatted["created_at"] = (
                datetime.fromtimestamp(created_at).astimezone().strftime("%m/%d/%y, %I:%M %p")
                if created_at else ""
            )
            content.append(formatted)
        return set_conversation_cookies(JSONResponse(content=content), conversation, agent)
    except Exception as exc:
        logger.exception("Error listing conversation messages")
        raise HTTPException(status_code=500, detail="Unable to list conversation messages") from exc


@router.get("/agent")
async def get_chat_agent(request: Request):
    return JSONResponse(content=agent_details(get_agent(request)))


@router.post("/chat")
async def chat(
    request: Request,
    agent=Depends(get_agent),
    client=Depends(get_openai_client),
    _=auth_dependency,
):
    try:
        conversation = await get_conversation(request, client, agent)
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Unable to open the conversation") from exc
    try:
        user_message = await request.json()
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Invalid JSON in request") from exc
    try:
        await client.conversations.items.create(
            conversation_id=conversation.id,
            items=[{"type": "message", "role": "user", "content": user_message.get("message", "")}],
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Unable to add the message") from exc

    carrier = {}
    TraceContextTextMapPropagator().inject(carrier)
    response = StreamingResponse(
        get_result(client, conversation.id, agent, carrier),
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive", "Content-Type": "text/event-stream"},
    )
    return set_conversation_cookies(response, conversation, agent)


@router.get("/config/azure")
async def get_azure_config(_=auth_dependency):
    """Get Azure configuration for frontend use."""
    resource_id = os.environ.get("AZURE_EXISTING_AIPROJECT_RESOURCE_ID", "")
    parts = resource_id.split("/")
    return JSONResponse({
        "subscriptionId": os.environ.get("AZURE_SUBSCRIPTION_ID", ""),
        "tenantId": os.environ.get("AZURE_TENANT_ID", ""),
        "resourceGroup": os.environ.get("AZURE_RESOURCE_GROUP", ""),
        "resourceName": parts[8] if len(parts) > 8 else "",
        "projectName": parts[10] if len(parts) > 10 else "",
        "wsid": resource_id,
    })
