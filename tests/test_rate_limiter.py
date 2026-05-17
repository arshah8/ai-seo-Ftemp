import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from rate_limiter import RateLimiter, RateLimitExceeded


def test_email_limit_enforced():
    with tempfile.TemporaryDirectory() as tmp:
        db = Path(tmp) / "limits.db"
        limiter = RateLimiter(str(db))
        limiter.max_per_email = 2
        limiter.max_system = 100

        limiter.record_article("test@example.com", "topic 1")
        limiter.record_article("test@example.com", "topic 2")
        assert not limiter.check_email_limit("test@example.com")

        try:
            limiter.assert_allowed("test@example.com", 1)
            assert False, "Should raise"
        except RateLimitExceeded:
            pass
        limiter.close()
