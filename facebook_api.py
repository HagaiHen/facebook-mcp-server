import json as _json
import random
import time
import requests
from typing import Any
from config import GRAPH_API_BASE_URL, PAGE_ID, PAGE_ACCESS_TOKEN

# Rate-limit handling. Page access tokens are subject to Facebook's Business Use
# Case (BUC) rate limits. We both react to throttling errors and proactively slow
# down as reported usage approaches the limit, so the Page is not flagged for abuse.
MAX_RETRIES = 5            # retry attempts after the initial throttled request
BASE_DELAY = 1.0          # seconds; base for exponential backoff
MAX_SLEEP = 60.0          # cap any single sleep so an MCP call can't hang forever
USAGE_THRESHOLD = 90      # percent; proactively slow once usage crosses this
PROACTIVE_COOLDOWN = 60.0  # seconds to wait before the next call when near the limit
# Graph API throttling error codes: 4 (app), 17 (user), 32 (Pages API), 613 (custom).
THROTTLE_CODES = {4, 17, 32, 613}

# Messenger Send API policy allowlists (deny-by-default). Keep in sync with Meta's
# policy: as of 2026-04-27 only HUMAN_AGENT remains a valid message tag; the others
# (CONFIRMED_EVENT_UPDATE, ACCOUNT_UPDATE, POST_PURCHASE_UPDATE) now return error 100.
ALLOWED_MESSAGING_TYPES = {"RESPONSE", "UPDATE", "MESSAGE_TAG"}
ALLOWED_MESSAGE_TAGS = {"HUMAN_AGENT"}


class FacebookAPI:
    def __init__(self) -> None:
        # Monotonic timestamp before which we must not issue the next request.
        self._next_allowed_call = 0.0

    # Generic Graph API request method
    def _request(self, method: str, endpoint: str, params: dict[str, Any], json: dict[str, Any] = None) -> dict[str, Any]:
        url = f"{GRAPH_API_BASE_URL}/{endpoint}"
        headers = {"Authorization": f"Bearer {PAGE_ACCESS_TOKEN}"}

        body: dict[str, Any] = {}
        for attempt in range(MAX_RETRIES + 1):
            # Proactive gate: honor any cooldown set from previous usage headers.
            wait = self._next_allowed_call - time.monotonic()
            if wait > 0:
                time.sleep(min(wait, MAX_SLEEP))

            response = requests.request(method, url, params=params, json=json, headers=headers)
            self._update_throttle_state(response)
            body = response.json() if response.content else {}

            if self._is_throttled(response, body) and attempt < MAX_RETRIES:
                time.sleep(self._retry_delay(response, attempt))
                continue
            return body
        return body

    @staticmethod
    def _is_throttled(response: requests.Response, body: dict[str, Any]) -> bool:
        if response.status_code == 429 or 500 <= response.status_code < 600:
            return True
        code = (body.get("error") or {}).get("code") if isinstance(body, dict) else None
        return code in THROTTLE_CODES

    def _retry_delay(self, response: requests.Response, attempt: int) -> float:
        """Prefer the exact wait Facebook reports; otherwise exponential backoff."""
        regain = self._estimated_time_to_regain_access(response)
        if regain is not None:
            return min(regain, MAX_SLEEP)
        delay = BASE_DELAY * (2 ** attempt) + random.uniform(0, BASE_DELAY)
        return min(delay, MAX_SLEEP)

    def _update_throttle_state(self, response: requests.Response) -> None:
        """Read usage headers and set a proactive cooldown as we near the limit."""
        regain = self._estimated_time_to_regain_access(response)
        if regain is not None:
            self._next_allowed_call = time.monotonic() + min(regain, MAX_SLEEP)
            return
        if self._max_usage_percent(response) >= USAGE_THRESHOLD:
            self._next_allowed_call = time.monotonic() + PROACTIVE_COOLDOWN

    @staticmethod
    def _parse_usage_headers(response: requests.Response) -> list[dict[str, Any]]:
        """Flatten the usage objects from BUC and app-level rate-limit headers."""
        entries: list[dict[str, Any]] = []
        for header in ("x-business-use-case-usage", "x-app-usage"):
            raw = response.headers.get(header)
            if not raw:
                continue
            try:
                parsed = _json.loads(raw)
            except (ValueError, TypeError):
                continue
            if isinstance(parsed, dict) and "call_count" in parsed:
                entries.append(parsed)  # x-app-usage is a flat object
            elif isinstance(parsed, dict):
                for value in parsed.values():  # BUC is keyed by business id
                    if isinstance(value, list):
                        entries.extend(v for v in value if isinstance(v, dict))
        return entries

    @classmethod
    def _max_usage_percent(cls, response: requests.Response) -> float:
        usages = [
            entry.get(metric, 0) or 0
            for entry in cls._parse_usage_headers(response)
            for metric in ("call_count", "total_cputime", "total_time")
        ]
        return max(usages) if usages else 0.0

    @classmethod
    def _estimated_time_to_regain_access(cls, response: requests.Response) -> float | None:
        """Seconds until access is regained, per usage headers (reported in minutes)."""
        minutes = [
            entry["estimated_time_to_regain_access"]
            for entry in cls._parse_usage_headers(response)
            if entry.get("estimated_time_to_regain_access")
        ]
        return max(minutes) * 60.0 if minutes else None

    def post_message(self, message: str) -> dict[str, Any]:
        return self._request("POST", f"{PAGE_ID}/feed", {"message": message})

    def reply_to_comment(self, comment_id: str, message: str) -> dict[str, Any]:
        return self._request("POST", f"{comment_id}/comments", {"message": message})

    def get_posts(self) -> dict[str, Any]:
        return self._request("GET", f"{PAGE_ID}/posts", {"fields": "id,message,created_time"})

    def get_comments(self, post_id: str) -> dict[str, Any]:
        return self._request("GET", f"{post_id}/comments", {"fields": "id,message,from,created_time"})

    def delete_post(self, post_id: str) -> dict[str, Any]:
        return self._request("DELETE", f"{post_id}", {})

    def delete_comment(self, comment_id: str) -> dict[str, Any]:
        return self._request("DELETE", f"{comment_id}", {})

    def hide_comment(self, comment_id: str) -> dict[str, Any]:
        """Hide a comment from the Page."""
        return self._request("POST", f"{comment_id}", {"is_hidden": True})

    def unhide_comment(self, comment_id: str) -> dict[str, Any]:
        """Unhide a previously hidden comment."""
        return self._request("POST", f"{comment_id}", {"is_hidden": False})

    def get_insights(self, post_id: str, metric: str, period: str = "lifetime") -> dict[str, Any]:
        return self._request("GET", f"{post_id}/insights", {"metric": metric, "period": period})

    def get_bulk_insights(self, post_id: str, metrics: list[str], period: str = "lifetime") -> dict[str, Any]:
        metric_str = ",".join(metrics)
        return self.get_insights(post_id, metric_str, period)

    def post_image_to_facebook(self, image_url: str, caption: str) -> dict[str, Any]:
        params = {
            "url": image_url,
            "caption": caption
        }
        return self._request("POST", f"{PAGE_ID}/photos", params)
    
    def send_dm_to_user(self, user_id: str, message: str, messaging_type: str = "RESPONSE", message_tag: str | None = None) -> dict[str, Any]:
        # Deny-by-default policy gate: never let a caller message a user outside the
        # consent window with a type/tag Meta's policy doesn't allow.
        if messaging_type not in ALLOWED_MESSAGING_TYPES:
            raise ValueError(f"messaging_type {messaging_type!r} not allowed; use one of {sorted(ALLOWED_MESSAGING_TYPES)}")
        if messaging_type == "MESSAGE_TAG":
            if message_tag not in ALLOWED_MESSAGE_TAGS:
                raise ValueError(f"message_tag {message_tag!r} not allowed; use one of {sorted(ALLOWED_MESSAGE_TAGS)}")
        elif message_tag is not None:
            raise ValueError("message_tag is only valid with messaging_type='MESSAGE_TAG'")

        payload: dict[str, Any] = {
            "recipient": {"id": user_id},
            "message": {"text": message},
            "messaging_type": messaging_type,
        }
        if message_tag:
            payload["tag"] = message_tag
        return self._request("POST", "me/messages", {}, json=payload)
    
    def update_post(self, post_id: str, new_message: str) -> dict[str, Any]:
        return self._request("POST", f"{post_id}", {"message": new_message})

    def schedule_post(self, message: str, publish_time: int) -> dict[str, Any]:
        params = {
            "message": message,
            "published": False,
            "scheduled_publish_time": publish_time,
        }
        return self._request("POST", f"{PAGE_ID}/feed", params)

    def get_page_fan_count(self) -> int:
        data = self._request("GET", f"{PAGE_ID}", {"fields": "fan_count"})
        return data.get("fan_count", 0)

    def get_post_share_count(self, post_id: str) -> int:
        data = self._request("GET", f"{post_id}", {"fields": "shares"})
        return data.get("shares", {}).get("count", 0)

    def get_comment_replies(self, comment_id: str) -> dict[str, Any]:
        return self._request("GET", f"{comment_id}/comments", {"fields": "id,message,from,created_time"})

    def get_post_permalink(self, post_id: str) -> dict[str, Any]:
        return self._request("GET", f"{post_id}", {"fields": "permalink_url"})

    def get_scheduled_posts(self) -> dict[str, Any]:
        return self._request("GET", f"{PAGE_ID}/scheduled_posts", {"fields": "id,message,scheduled_publish_time"})

    def get_page_info(self) -> dict[str, Any]:
        fields = "name,about,category,website,emails,phone,description,location"
        return self._request("GET", f"{PAGE_ID}", {"fields": fields})
