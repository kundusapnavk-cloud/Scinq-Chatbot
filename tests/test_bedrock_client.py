"""Tests for app/bedrock_client.py, using a fake Bedrock (no AWS needed, no cost)."""

import pytest
from botocore.exceptions import ClientError

from app import bedrock_client, config

PRIMARY = "primary-model"
BACKUP = "backup-model"


def answer(*pieces):
    """A fake Bedrock stream that sends these text pieces, then usage numbers."""
    def stream():
        for piece in pieces:
            yield {"contentBlockDelta": {"delta": {"text": piece}}}
        yield {"metadata": {"usage": {"inputTokens": 10, "outputTokens": 5}}}
    return stream


def fails(after_pieces=()):
    """A fake Bedrock stream that sends some pieces, then fails."""
    def stream():
        for piece in after_pieces:
            yield {"contentBlockDelta": {"delta": {"text": piece}}}
        raise ClientError({"Error": {"Code": "ThrottlingException", "Message": "busy"}}, "ConverseStream")
    return stream


class FakeBedrock:
    def __init__(self, behaviours):
        self.behaviours = behaviours  # model ID -> fake stream
        self.models_called = []

    def converse_stream(self, **request):
        self.models_called.append(request["modelId"])
        return {"stream": self.behaviours[request["modelId"]]()}


@pytest.fixture
def fake_bedrock(monkeypatch):
    """Swap the real Bedrock client and prompt for fakes."""
    monkeypatch.setattr(config, "PRIMARY_MODEL_ID", PRIMARY)
    monkeypatch.setattr(config, "BACKUP_MODEL_ID", BACKUP)
    monkeypatch.setattr(
        bedrock_client, "_system_blocks",
        lambda: [{"text": "rules"}, {"cachePoint": {"type": "default"}}],
    )

    def install(behaviours):
        fake = FakeBedrock(behaviours)
        monkeypatch.setattr(bedrock_client, "_client", lambda: fake)
        return fake

    return install


HELLO = [{"role": "user", "content": "Hello"}]


def test_uses_main_model_when_it_works(fake_bedrock):
    fake = fake_bedrock({PRIMARY: answer("Hi ", "there!")})

    assert "".join(bedrock_client.stream_reply(HELLO)) == "Hi there!"
    assert fake.models_called == [PRIMARY]


def test_switches_to_backup_when_main_model_fails(fake_bedrock):
    fake = fake_bedrock({PRIMARY: fails(), BACKUP: answer("Backup answer")})

    assert "".join(bedrock_client.stream_reply(HELLO)) == "Backup answer"
    assert fake.models_called == [PRIMARY, BACKUP]


def test_no_switch_after_words_were_sent(fake_bedrock):
    fake = fake_bedrock({PRIMARY: fails(after_pieces=["Hi "]), BACKUP: answer("x")})

    with pytest.raises(bedrock_client.ModelError):
        list(bedrock_client.stream_reply(HELLO))
    assert fake.models_called == [PRIMARY]


def test_error_when_both_models_fail(fake_bedrock):
    fake_bedrock({PRIMARY: fails(), BACKUP: fails()})

    with pytest.raises(bedrock_client.ModelError):
        list(bedrock_client.stream_reply(HELLO))


def test_history_is_trimmed_and_starts_with_user():
    history = []
    for i in range(5):
        history.append({"role": "user", "content": f"q{i}"})
        history.append({"role": "assistant", "content": f"a{i}"})

    messages = bedrock_client.to_converse_messages(history)

    assert len(messages) <= config.MAX_HISTORY_MESSAGES
    assert messages[0]["role"] == "user"
    assert messages[-1]["content"] == [{"text": "a4"}]
