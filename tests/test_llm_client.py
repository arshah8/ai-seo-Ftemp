import sys
from pathlib import Path
from unittest.mock import AsyncMock, patch

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from llm_client import LLMClient


def test_count_tokens():
    client = LLMClient(api_key="test")
    count = client.count_tokens("hello world")
    assert count > 0


def test_generate_retries_on_429():
    import asyncio

    client = LLMClient(api_key="test-key")

    mock_response_ok = type("R", (), {})()
    mock_response_ok.status_code = 200
    mock_response_ok.raise_for_status = lambda: None
    mock_response_ok.json = lambda: {
        "choices": [{"message": {"content": "Generated text"}}]
    }

    mock_response_429 = type("R", (), {})()
    mock_response_429.status_code = 429

    call_count = {"n": 0}

    async def mock_post(*args, **kwargs):
        call_count["n"] += 1
        if call_count["n"] == 1:
            return mock_response_429
        return mock_response_ok

    mock_client = AsyncMock()
    mock_client.post = mock_post
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=None)

    with patch("httpx.AsyncClient", return_value=mock_client):
        result = asyncio.run(
            client.generate("system", "user", max_tokens=100)
        )
    assert result == "Generated text"
    assert call_count["n"] >= 2
