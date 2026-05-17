import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from batch_context import BatchContextManager


def test_context_grows_with_articles():
    ctx = BatchContextManager()
    assert ctx.get_context_prompt() == ""

    ctx.add_completed_article(
        "Topic A",
        "## First Point\nContent here.\n## Second Point\nMore content.",
        ["Google", "Ahrefs"],
    )
    prompt = ctx.get_context_prompt()
    assert "Topic A" in prompt
    assert "Previously Written" in prompt
