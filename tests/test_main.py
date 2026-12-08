"""Tests for app/main.py. Bedrock is replaced with a fake, so no AWS is needed."""

import pytest
from fastapi.testclient import TestClient

from app import main
from app.bedrock_client import ModelError

client = TestClient(main.app)

HELLO = {"messages": [{"role": "user", "content": "Hello"}]}


@pytest.fixture
def fake_model(monkeypatch):
    """Replace the real Bedrock call with one that returns these pieces (or fails)."""
    def install(pieces=(), error=None):
        def fake_stream_reply(history):
            yield from pieces
            if error:
                raise error
        monkeypatch.setattr(main, "stream_reply", fake_stream_reply)
    return install


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_chat_streams_text_then_done(fake_model):
    fake_model(pieces=["Hi ", "there!"])

    response = client.post("/chat", json=HELLO)

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    body = response.text
    assert 'event: text\ndata: {"text": "Hi "}' in body
    assert 'data: {"text": "there!"}' in body
    assert body.endswith("event: done\ndata: {}\n\n")


def test_chat_sends_friendly_error_when_model_fails(fake_model):
    fake_model(error=ModelError("down"))

    response = client.post("/chat", json=HELLO)

    assert "event: error" in response.text
    assert "support@scinq.in" in response.text


def test_rejects_too_long_message():
    long_text = "a" * 501
    response = client.post("/chat", json={"messages": [{"role": "user", "content": long_text}]})
    assert response.status_code == 400


def test_rejects_when_last_message_is_not_from_user():
    response = client.post("/chat", json={"messages": [
        {"role": "user", "content": "Hi"},
        {"role": "assistant", "content": "Hello!"},
    ]})
    assert response.status_code == 400


def test_rejects_too_many_turns():
    messages = []
    for i in range(16):
        messages.append({"role": "user", "content": f"q{i}"})
        messages.append({"role": "assistant", "content": f"a{i}"})
    messages = messages[:-1]  # end on a user message

    response = client.post("/chat", json={"messages": messages})

    assert response.status_code in (400, 422)


def test_cors_allows_scinq_but_not_other_sites():
    allowed = client.options("/chat", headers={
        "Origin": "https://scinq.in", "Access-Control-Request-Method": "POST",
    })
    blocked = client.options("/chat", headers={
        "Origin": "https://evil.example", "Access-Control-Request-Method": "POST",
    })
    assert allowed.headers.get("access-control-allow-origin") == "https://scinq.in"
    assert "access-control-allow-origin" not in blocked.headers


def test_widget_files_are_served():
    for name in ("chat.js", "chat.css", "demo.html"):
        assert client.get(f"/widget/{name}").status_code == 200


def test_one_turn_too_many_gets_friendly_message():
    messages = []
    for i in range(15):
        messages.append({"role": "user", "content": f"q{i}"})
        messages.append({"role": "assistant", "content": f"a{i}"})
    messages.append({"role": "user", "content": "one more"})

    response = client.post("/chat", json={"messages": messages})

    assert response.status_code == 400
    assert "new chat" in response.json()["detail"]
