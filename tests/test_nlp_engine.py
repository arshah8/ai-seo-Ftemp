import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from nlp_engine import NLPEngine


def test_entity_coverage_scoring():
    engine = NLPEngine()
    score = engine.score_content_coverage(
        "Google and Microsoft compete in cloud services.",
        ["Google", "Amazon", "Microsoft"],
    )
    assert score > 50


def test_tfidf_keywords_empty_with_single_doc():
    engine = NLPEngine()
    gaps = engine.calculate_tfidf_keywords("only one doc", [])
    assert gaps == []
