"""Tests for app/prompt.py. They use a temporary fake knowledge/ folder."""

import pytest

from app.prompt import build_system_blocks, load_knowledge


def test_loads_files_in_alphabetical_order(tmp_path):
    (tmp_path / "products.md").write_text("Night Cream info", encoding="utf-8")
    (tmp_path / "faq.md").write_text("FAQ info", encoding="utf-8")

    text = load_knowledge(tmp_path)

    assert text.index("faq.md") < text.index("products.md")
    assert "Night Cream info" in text


def test_empty_knowledge_folder_is_an_error(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_knowledge(tmp_path)


def test_system_blocks_have_rules_knowledge_and_cache_point(tmp_path):
    (tmp_path / "faq.md").write_text("FAQ info", encoding="utf-8")

    blocks = build_system_blocks(tmp_path)

    assert "support@scinq.in" in blocks[0]["text"]
    assert "consult a dermatologist" in blocks[0]["text"]
    assert "FAQ info" in blocks[1]["text"]
    assert blocks[-1] == {"cachePoint": {"type": "default"}}
