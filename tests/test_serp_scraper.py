import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from serp_scraper import SerpScraper


def test_scrape_serp_parses_results():
    scraper = SerpScraper(api_key="test-key")
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "results": [
            {"title": "Example", "url": "https://example.com/page", "snippet": "A snippet"},
        ],
        "paa": [],
        "featured_snippet": "",
    }
    mock_response.raise_for_status = MagicMock()

    with patch("requests.get", return_value=mock_response):
        data = scraper.scrape_serp("test keyword", render_js=False)

    assert data["keyword"] == "test keyword"
    assert len(data["results"]) >= 1
    assert data["results"][0]["url"] == "https://example.com/page"
