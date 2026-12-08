"""Calls Claude Haiku 5.5 on Bedrock with converse_stream, and falls back to Nova.

stream_reply() takes the chat history and yields the answer piece by piece as
Bedrock sends it. If Haiku fails or is silent for too long before writing
anything, it quietly retries once on the Nova backup model.
"""

import logging
import time
from functools import lru_cache

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError

from app import config
from app.prompt import build_system_blocks

logger = logging.getLogger("scinq.bedrock")


class ModelError(Exception):
    """Raised when no model could answer. main.py turns this into a friendly message."""


@lru_cache
def _client():
    """Create the Bedrock client once and reuse it."""
    return boto3.client(
        "bedrock-runtime",
        region_name=config.AWS_REGION,
        config=Config(
            connect_timeout=3,
            # If no data arrives for this long, botocore raises a timeout error.
            read_timeout=config.FIRST_TOKEN_TIMEOUT_SECONDS,
            # No automatic retries: we "retry" by switching to the backup model.
            retries={"mode": "standard", "max_attempts": 1},
        ),
    )


@lru_cache
def _system_blocks():
    """Build the system prompt once (it never changes while the app runs)."""
    return build_system_blocks()


def to_converse_messages(history):
    """Turn [{"role": "user", "content": "hi"}, ...] into Bedrock's format.

    Keeps only the last few messages, and makes sure the first one is from
    the user (Bedrock requires that).
    """
    recent = history[-config.MAX_HISTORY_MESSAGES:]
    while recent and recent[0]["role"] != "user":
        recent = recent[1:]
    if not recent:
        raise ValueError("History must contain at least one user message")
    return [{"role": m["role"], "content": [{"text": m["content"]}]} for m in recent]


def _build_request(model_id, messages):
    """The arguments for converse_stream. Haiku and Nova need slightly different ones."""
    request = {
        "modelId": model_id,
        "messages": messages,
        "inferenceConfig": {"maxTokens": config.MAX_OUTPUT_TOKENS},
    }
    if model_id == config.PRIMARY_MODEL_ID:
        request["system"] = list(_system_blocks())
        # Thinking off: faster first words, and support answers don't need it.
        request["additionalModelRequestFields"] = {"thinking": {"type": "disabled"}}
    else:
        # Leave out the cache point for the backup, to keep its request simple.
        request["system"] = [b for b in _system_blocks() if "cachePoint" not in b]
    return request


def _stream_one_model(model_id, messages):
    """Stream one model's answer, yielding text pieces, and log the usage at the end."""
    start = time.monotonic()
    response = _client().converse_stream(**_build_request(model_id, messages))
    for event in response["stream"]:
        if "contentBlockDelta" in event:
            text = event["contentBlockDelta"]["delta"].get("text")
            if text:
                yield text
        elif "metadata" in event:
            usage = event["metadata"].get("usage", {})
            # Numbers only, never the message text (privacy rule in CLAUDE.md).
            logger.info(
                "model=%s input_tokens=%s output_tokens=%s cache_read_tokens=%s latency_ms=%d",
                model_id,
                usage.get("inputTokens"),
                usage.get("outputTokens"),
                usage.get("cacheReadInputTokens", 0),
                (time.monotonic() - start) * 1000,
            )


def stream_reply(history):
    """Yield the bot's answer piece by piece. Tries Haiku first, then Nova once."""
    messages = to_converse_messages(history)

    started = False
    try:
        for text in _stream_one_model(config.PRIMARY_MODEL_ID, messages):
            started = True
            yield text
        return
    except (ClientError, BotoCoreError) as error:
        logger.warning("model=%s error=%s", config.PRIMARY_MODEL_ID, type(error).__name__)
        # Once words are on the customer's screen we can't switch models mid-answer.
        if started or not config.BACKUP_MODEL_ID:
            raise ModelError("The main model failed") from error

    try:
        yield from _stream_one_model(config.BACKUP_MODEL_ID, messages)
    except (ClientError, BotoCoreError) as error:
        logger.warning("model=%s error=%s", config.BACKUP_MODEL_ID, type(error).__name__)
        raise ModelError("Both models failed") from error


if __name__ == "__main__":
    # Quick manual test against real Bedrock:
    #   python -m app.bedrock_client "What is neurocosmetics?"
    import sys

    logging.basicConfig(level=logging.INFO)
    question = " ".join(sys.argv[1:]) or "Hi! What do you sell?"
    for piece in stream_reply([{"role": "user", "content": question}]):
        print(piece, end="", flush=True)
    print()
