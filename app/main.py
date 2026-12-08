"""FastAPI app: /health and the streaming /chat endpoint.

The chat widget sends the conversation to POST /chat. The answer comes back as
Server-Sent Events (SSE): small "data:" messages, one per piece of text, so
the customer sees the reply appear word by word instead of waiting.
"""

import json
import logging
import time
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app import config
from app.bedrock_client import ModelError, stream_reply

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s %(message)s")
logger = logging.getLogger("scinq.main")

SORRY_MESSAGE = (
    "Sorry, I'm having trouble answering right now. "
    "Please try again in a minute, or email support@scinq.in."
)

app = FastAPI(title="Scinq Chatbot")

# CORS: which websites may call this API from a customer's browser.
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.ALLOWED_ORIGINS,
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1)(:\d+)?" if config.ALLOW_LOCALHOST else None,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

# Serve the chat widget files, so /widget/demo.html works on your laptop.
WIDGET_DIR = Path(__file__).resolve().parent.parent / "widget"
app.mount("/widget", StaticFiles(directory=WIDGET_DIR), name="widget")


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=4000)


class ChatRequest(BaseModel):
    # The whole conversation so far, oldest first. The last one is the new question.
    # (+1 so a chat that is one turn too long gets the friendly "too long" message.)
    messages: list[ChatMessage] = Field(min_length=1, max_length=2 * config.MAX_TURNS + 1)


@app.get("/health")
def health():
    """A quick "is the server up?" check. Doesn't call Bedrock."""
    return {"status": "ok"}


@app.post("/chat")
def chat(request: ChatRequest):
    """Check the request, then stream the bot's answer as Server-Sent Events."""
    messages = request.messages

    if messages[-1].role != "user":
        raise HTTPException(400, "The last message must be from the user.")
    if len(messages[-1].content) > config.MAX_MESSAGE_CHARS:
        raise HTTPException(400, f"Please keep your message under {config.MAX_MESSAGE_CHARS} characters.")
    if sum(1 for m in messages if m.role == "user") > config.MAX_TURNS:
        raise HTTPException(400, "This chat is getting long. Please start a new chat, or email support@scinq.in.")

    # Rate limiting per IP (DynamoDB) gets added here in Phase 6.

    history = [m.model_dump() for m in messages]
    return StreamingResponse(_sse_events(history), media_type="text/event-stream")


def _sse(event: str, data: dict) -> str:
    """Format one Server-Sent Event. JSON keeps newlines in the text safe."""
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


def _sse_events(history):
    """Turn the model's text pieces into SSE events: many 'text', then 'done' (or 'error')."""
    start = time.monotonic()
    pieces = _fake_reply(history) if config.USE_FAKE_MODEL else stream_reply(history)
    try:
        for text in pieces:
            yield _sse("text", {"text": text})
        yield _sse("done", {})
    except ModelError:
        yield _sse("error", {"message": SORRY_MESSAGE})
    except Exception as error:
        # Log only the error type, never the customer's message.
        logger.exception("unexpected error=%s", type(error).__name__)
        yield _sse("error", {"message": SORRY_MESSAGE})
    finally:
        logger.info("chat finished total_ms=%d", (time.monotonic() - start) * 1000)


def _fake_reply(history):
    """A pretend answer for testing without AWS. Used when USE_FAKE_MODEL=1."""
    answer = "Hi! I'm the SCINQ assistant (test mode). This is a fake answer, sent word by word."
    for word in answer.split(" "):
        time.sleep(0.05)
        yield word + " "
