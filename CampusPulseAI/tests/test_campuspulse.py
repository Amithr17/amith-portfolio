from __future__ import annotations

import json
from unittest.mock import Mock

import pytest

from ai_engine import AIServiceError, _parse_json, chat
from ingestion import chunk_text
from retrieval import build_index, retrieve, tokenize


def sample_chunks():
    return [
        {"text": "Normalization reduces database redundancy and improves data integrity.", "source": "DBMS.pdf", "metadata": {"course": "DBMS", "page": 2}},
        {"text": "A primary key uniquely identifies each row in a relational table.", "source": "DBMS.pdf", "metadata": {"course": "DBMS", "page": 3}},
        {"text": "TCP provides reliable, ordered delivery of data between applications.", "source": "CN.pdf", "metadata": {"course": "Networks", "page": 1}},
    ]


def test_chunk_text_creates_chunks_and_metadata():
    chunks = chunk_text("First sentence. " * 100, "notes.txt", "AI", chunk_size=300, overlap=40)
    assert len(chunks) > 1
    assert all(chunk["source"] == "notes.txt" for chunk in chunks)
    assert all(chunk["metadata"]["course"] == "AI" for chunk in chunks)


def test_chunk_text_empty_returns_empty():
    assert chunk_text("  \n", "empty.txt", "AI") == []


def test_build_index_and_retrieve_relevant_passage():
    chunks = sample_chunks()
    index = build_index(chunks)
    result = retrieve("database redundancy normalization", chunks, index, top_k=2)
    assert result
    assert result[0]["source"] == "DBMS.pdf"
    assert result[0]["score"] > 0


def test_retrieve_empty_query_returns_empty():
    chunks = sample_chunks()
    assert retrieve("the and of", chunks, build_index(chunks)) == []


def test_tokenize_removes_common_stop_words():
    tokens = tokenize("The database is important for data integrity")
    assert "the" not in tokens
    assert "database" in tokens


def test_parse_json_supports_markdown_fence():
    parsed = _parse_json('```json\n{"questions": []}\n```')
    assert parsed == {"questions": []}


def test_chat_requires_key(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    with pytest.raises(AIServiceError, match="GROQ_API_KEY"):
        chat("system", "question")


def test_chat_uses_configured_groq_api(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    response = Mock()
    response.status_code = 200
    response.raise_for_status.return_value = None
    response.json.return_value = {"choices": [{"message": {"content": "Hello"}}]}
    captured = {}

    def fake_post(url, headers, json, timeout):
        captured.update({"url": url, "headers": headers, "json": json})
        return response

    monkeypatch.setattr("ai_engine.requests.post", fake_post)
    assert chat("system", "question") == "Hello"
    assert captured["headers"]["Authorization"] == "Bearer test-key"
    assert captured["json"]["model"] == "openai/gpt-oss-20b"


def test_chat_reports_rate_limit(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    response = Mock()
    response.status_code = 429
    response.text = "rate limited"
    monkeypatch.setattr("ai_engine.requests.post", lambda *args, **kwargs: response)
    with pytest.raises(AIServiceError, match="rate limit"):
        chat("system", "question")
