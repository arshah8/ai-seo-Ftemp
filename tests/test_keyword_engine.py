import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from keyword_engine import KeywordEngine


def test_google_suggest_returns_list():
    engine = KeywordEngine()
    results = engine.google_suggest("python programming")
    assert isinstance(results, list)


def test_build_keyword_brief_structure():
    engine = KeywordEngine()
    brief = engine.build_keyword_brief("SEO tools")
    assert "primary_keyword" in brief
    assert "keywords" in brief
    assert "suggestions" in brief  # backwards-compat alias
    assert "by_intent" in brief
    assert "source" in brief
    assert "clusters" in brief


def test_keyword_engine_falls_back_without_ads_creds(monkeypatch):
    for v in (
        "GOOGLE_ADS_DEVELOPER_TOKEN",
        "GOOGLE_ADS_CUSTOMER_ID",
        "GOOGLE_ADS_JSON_KEY_FILE_PATH",
        "GOOGLE_ADS_CLIENT_ID",
    ):
        monkeypatch.delenv(v, raising=False)
    engine = KeywordEngine()
    assert engine.ads_client.is_configured() is False
    brief = engine.build_keyword_brief("python tutorial")
    assert brief["source"] in ("google_suggest", "ads_api")
    assert isinstance(brief["keywords"], list)
