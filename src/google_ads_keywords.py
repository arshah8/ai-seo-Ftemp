"""
Google Ads Keyword Planner client.

Wraps `KeywordPlanIdeaService.GenerateKeywordIdeas` to surface real keyword
volume, competition and CPC ranges for SEO content briefs.

Auth: service account (preferred) OR installed-app OAuth refresh token.
All credentials come from environment variables, so the rest of the
pipeline does not need to know about google-ads internals.

The module is intentionally tolerant: if creds are missing or any call
fails, it returns an empty result and the pipeline falls back to free
keyword sources (Google Suggest) automatically.
"""

from __future__ import annotations

import logging
import os
import pkgutil
import re
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


COMPETITION_LABEL = {
    0: "unspecified",
    1: "unknown",
    2: "low",
    3: "medium",
    4: "high",
}


class GoogleAdsKeywordsClient:
    """Thin wrapper around the google-ads SDK for keyword ideas.

    Required env vars (any auth mode):
      GOOGLE_ADS_DEVELOPER_TOKEN
      GOOGLE_ADS_CUSTOMER_ID         (target Ads account, no dashes)
      GOOGLE_ADS_LOGIN_CUSTOMER_ID   (MCC/manager account, optional)

    Service-account mode:
      GOOGLE_ADS_JSON_KEY_FILE_PATH  (path to service-account JSON)
      GOOGLE_ADS_IMPERSONATED_EMAIL  (user to impersonate, optional)

    OAuth installed-app mode:
      GOOGLE_ADS_CLIENT_ID
      GOOGLE_ADS_CLIENT_SECRET
      GOOGLE_ADS_REFRESH_TOKEN
    """

    def __init__(self) -> None:
        self._client = None
        self._configured = False
        self._init_error: Optional[str] = None
        self.last_error: Optional[str] = None
        self._api_versions = self._resolve_api_versions()
        self._build_client()

    def is_configured(self) -> bool:
        return self._configured

    def _resolve_api_versions(self) -> List[str]:
        """Use installed SDK versions (newest first), optionally filtered by env."""
        installed = self._installed_google_ads_versions()
        preferred_env = os.getenv("GOOGLE_ADS_API_VERSIONS", "").strip()
        if preferred_env:
            preferred = [v.strip() for v in preferred_env.split(",") if v.strip()]
            filtered = [v for v in preferred if v in installed]
            if filtered:
                return filtered
        return installed or ["v18", "v17", "v16"]

    @staticmethod
    def _installed_google_ads_versions() -> List[str]:
        try:
            import google.ads.googleads as gads  # type: ignore

            mods = [m.name for m in pkgutil.iter_modules(gads.__path__) if re.match(r"v\d+$", m.name)]
            return sorted(mods, key=lambda v: int(v[1:]), reverse=True)
        except Exception:
            return []

    def _build_client(self) -> None:
        developer_token = os.getenv("GOOGLE_ADS_DEVELOPER_TOKEN", "").strip()
        customer_id = self._normalize_customer_id(os.getenv("GOOGLE_ADS_CUSTOMER_ID", ""))
        if not developer_token or not customer_id:
            self._init_error = "missing_developer_token_or_customer_id"
            return

        try:
            from google.ads.googleads.client import GoogleAdsClient  # type: ignore
        except ImportError:
            self._init_error = "google-ads SDK not installed"
            logger.warning("google-ads SDK not installed; keyword planner disabled")
            return

        config: Dict[str, Any] = {
            "developer_token": developer_token,
            "use_proto_plus": True,
        }
        login_customer_id = self._normalize_customer_id(
            os.getenv("GOOGLE_ADS_LOGIN_CUSTOMER_ID", "")
        )
        if login_customer_id and len(login_customer_id) == 10:
            config["login_customer_id"] = login_customer_id

        sa_path = os.getenv("GOOGLE_ADS_JSON_KEY_FILE_PATH", "").strip()
        if sa_path and os.path.exists(sa_path):
            config["json_key_file_path"] = sa_path
            impersonated = os.getenv("GOOGLE_ADS_IMPERSONATED_EMAIL", "").strip()
            if impersonated:
                config["impersonated_email"] = impersonated
        else:
            client_id = os.getenv("GOOGLE_ADS_CLIENT_ID", "").strip()
            client_secret = os.getenv("GOOGLE_ADS_CLIENT_SECRET", "").strip()
            refresh_token = os.getenv("GOOGLE_ADS_REFRESH_TOKEN", "").strip()
            if not (client_id and client_secret and refresh_token):
                self._init_error = "missing_auth_credentials"
                return
            config["client_id"] = client_id
            config["client_secret"] = client_secret
            config["refresh_token"] = refresh_token

        try:
            self._client = GoogleAdsClient.load_from_dict(config)
            self._customer_id = customer_id
            self._configured = True
            logger.info("Google Ads Keyword Planner client initialized (versions=%s)", ",".join(self._api_versions))
        except Exception as e:
            self._init_error = f"client_init_failed: {e}"
            logger.warning("Google Ads client init failed: %s", e)

    def generate_keyword_ideas(
        self,
        seed_keywords: List[str],
        country_code: str = "us",
        language_code: str = "en",
        max_ideas: int = 60,
    ) -> List[Dict[str, Any]]:
        """Return list of {keyword, avg_monthly_searches, competition, low_cpc_micros, high_cpc_micros}.

        Returns [] when client is not configured or the call fails — caller
        should fall back to free keyword sources.
        """
        if not self._configured or not self._client:
            logger.debug("Keyword planner unavailable (%s)", self._init_error)
            self.last_error = self._init_error
            return []

        seeds = [s.strip() for s in seed_keywords if s and s.strip()]
        if not seeds:
            return []

        last_error: Optional[Exception] = None
        self.last_error = None
        for version in self._api_versions:
            try:
                ideas = self._generate_keyword_ideas_for_version(
                    version=version,
                    seeds=seeds,
                    country_code=country_code,
                    language_code=language_code,
                    max_ideas=max_ideas,
                )
                if ideas:
                    logger.info(
                        "Google Ads returned %d keyword ideas for %s (API %s)",
                        len(ideas),
                        seeds[0],
                        version,
                    )
                    return ideas
            except Exception as e:
                last_error = e
                msg = str(e).lower()
                if "can't be resolved" in msg or "unimplemented" in msg or "method not found" in msg:
                    logger.warning(
                        "Google Ads method unavailable on %s, trying next version: %s",
                        version,
                        e,
                    )
                    continue
                if "permission" in msg or "user_permission_denied" in msg:
                    if "developer_token_not_approved" in msg or "explorer access" in msg:
                        self.last_error = "developer_token_not_approved: upgrade Google Ads API token from Explorer to Basic/Standard"
                    else:
                        self.last_error = "permission_denied: verify login customer ID and service-account access to Ads account"
                    logger.warning("Google Ads permission denied on %s: %s", version, e)
                    break
                logger.warning("Google Ads keyword ideas failed on %s: %s", version, e)

        if last_error:
            if not self.last_error:
                self.last_error = str(last_error)
            logger.warning("Google Ads keyword ideas failed after version fallback: %s", last_error)
        return []

    def _generate_keyword_ideas_for_version(
        self,
        version: str,
        seeds: List[str],
        country_code: str,
        language_code: str,
        max_ideas: int,
    ) -> List[Dict[str, Any]]:
        service = self._client.get_service("KeywordPlanIdeaService", version=version)
        request = self._client.get_type("GenerateKeywordIdeasRequest", version=version)
        request.customer_id = self._customer_id
        request.geo_target_constants.append(self._geo_constant_for(country_code))
        request.language = self._language_constant(language_code)
        request.keyword_plan_network = (
            self._client.enums.KeywordPlanNetworkEnum.GOOGLE_SEARCH_AND_PARTNERS
        )
        request.include_adult_keywords = False
        request.keyword_seed.keywords.extend(seeds[:20])

        response = service.generate_keyword_ideas(request=request)
        ideas: List[Dict[str, Any]] = []
        for idea in response:
            metrics = idea.keyword_idea_metrics
            if not idea.text:
                continue
            ideas.append(
                {
                    "keyword": str(idea.text),
                    "avg_monthly_searches": int(getattr(metrics, "avg_monthly_searches", 0) or 0),
                    "competition": COMPETITION_LABEL.get(
                        int(getattr(metrics, "competition", 0) or 0), "unknown"
                    ),
                    "competition_index": int(
                        getattr(metrics, "competition_index", 0) or 0
                    ),
                    "low_top_of_page_bid_micros": int(
                        getattr(metrics, "low_top_of_page_bid_micros", 0) or 0
                    ),
                    "high_top_of_page_bid_micros": int(
                        getattr(metrics, "high_top_of_page_bid_micros", 0) or 0
                    ),
                }
            )
            if len(ideas) >= max_ideas:
                break

        ideas.sort(key=lambda x: x["avg_monthly_searches"], reverse=True)
        return ideas

    def _geo_constant_for(self, country_code: str) -> str:
        """Map ISO-2 country code to Google Ads geoTargetConstant resource name."""
        country = (country_code or "us").lower()
        geo_id = COUNTRY_GEO_TARGETS.get(country, "2840")
        return f"geoTargetConstants/{geo_id}"

    def _language_constant(self, language_code: str) -> str:
        lang = (language_code or "en").lower()
        lang_id = LANGUAGE_CONSTANTS.get(lang, "1000")
        return f"languageConstants/{lang_id}"

    @staticmethod
    def _normalize_customer_id(value: str) -> str:
        return re.sub(r"\D", "", (value or "").strip())


COUNTRY_GEO_TARGETS = {
    "us": "2840",
    "uk": "2826",
    "gb": "2826",
    "ca": "2124",
    "au": "2036",
    "in": "2356",
    "de": "2276",
    "fr": "2250",
    "es": "2724",
    "it": "2380",
    "br": "2076",
    "mx": "2484",
    "pk": "2586",
    "ae": "2784",
    "sg": "2702",
    "ph": "2608",
    "id": "2360",
}

LANGUAGE_CONSTANTS = {
    "en": "1000",
    "es": "1003",
    "fr": "1002",
    "de": "1001",
    "it": "1004",
    "pt": "1014",
    "nl": "1010",
    "ja": "1005",
    "zh": "1017",
    "ar": "1019",
    "hi": "1023",
    "ur": "1041",
}


def micros_to_dollars(micros: int) -> float:
    if not micros:
        return 0.0
    return round(micros / 1_000_000, 2)
