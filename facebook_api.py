import os
from pathlib import Path
from typing import Any
from urllib.parse import urlparse
from urllib.request import url2pathname

import requests

from config import GRAPH_API_BASE_URL, PAGE_ACCESS_TOKEN, PAGE_ID

ALLOWED_IMAGE_MIME_TYPES: dict[str, str] = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".gif": "image/gif",
    ".bmp": "image/bmp",
    ".tif": "image/tiff",
    ".tiff": "image/tiff",
    ".webp": "image/webp",
}
MAX_IMAGE_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB


def _is_remote_http_url(value: str) -> bool:
    parsed = urlparse(value)
    return parsed.scheme.lower() in ("http", "https") and bool(parsed.netloc)


def _get_allowed_upload_dir() -> Path:
    raw_dir = (os.getenv("FACEBOOK_UPLOAD_DIR") or "").strip()
    if not raw_dir:
        raise ValueError(
            "Local image uploads are disabled: set the FACEBOOK_UPLOAD_DIR environment "
            "variable to an allowed directory to enable uploading local files."
        )
    if raw_dir.startswith(("\\\\", "//")):
        raise ValueError("FACEBOOK_UPLOAD_DIR must not be a network/UNC path")
    base = Path(raw_dir).expanduser()
    if not base.exists() or not base.is_dir():
        raise ValueError(f"FACEBOOK_UPLOAD_DIR must point to an existing directory: {base}")
    return base.resolve(strict=True)


def _resolve_local_image_path(value: str) -> tuple[Path, str]:
    parsed = urlparse(value)
    scheme = parsed.scheme.lower()
    if scheme in ("http", "https"):
        raise ValueError(f"Invalid remote image URL: {value!r}")
    if scheme == "file":
        if parsed.netloc and parsed.netloc.lower() != "localhost":
            raise ValueError(f"Remote file:// URI host is not allowed: {parsed.netloc!r}")
        local_str = url2pathname(parsed.path)
    elif len(scheme) > 1:
        raise ValueError(f"Unsupported image_url scheme: {parsed.scheme!r}")
    else:
        local_str = value

    if local_str.startswith(("\\\\", "//")):
        raise ValueError(f"Network/UNC image paths are not allowed: {value!r}")

    allowed_dir = _get_allowed_upload_dir()
    candidate = Path(local_str).expanduser()
    resolved = candidate.resolve(strict=False)
    if not resolved.is_relative_to(allowed_dir):
        raise ValueError(f"Local image path must be inside FACEBOOK_UPLOAD_DIR ({allowed_dir})")
    if not resolved.exists():
        raise FileNotFoundError(f"Local image file not found: {resolved}")
    if not resolved.is_file():
        raise ValueError(f"Local image path is not a file: {resolved}")

    real_path = resolved.resolve(strict=True)
    if not real_path.is_relative_to(allowed_dir):
        raise ValueError(f"Local image path must be inside FACEBOOK_UPLOAD_DIR ({allowed_dir})")

    ext = real_path.suffix.lower()
    mime_type = ALLOWED_IMAGE_MIME_TYPES.get(ext)
    if mime_type is None:
        allowed = ", ".join(sorted(ALLOWED_IMAGE_MIME_TYPES))
        raise ValueError(
            f"Unsupported image file extension {ext or '(none)'!r}. Allowed extensions: {allowed}"
        )

    file_size = real_path.stat().st_size
    if file_size <= 0:
        raise ValueError(f"Local image file is empty: {real_path}")
    if file_size > MAX_IMAGE_SIZE_BYTES:
        raise ValueError(
            f"Local image file exceeds maximum allowed size of {MAX_IMAGE_SIZE_BYTES} bytes "
            f"(got {file_size} bytes)"
        )

    return real_path, mime_type


class FacebookAPI:
    # Generic Graph API request method
    def _request(
        self,
        method: str,
        endpoint: str,
        params: dict[str, Any] | None = None,
        json: dict[str, Any] | None = None,
        data: dict[str, Any] | None = None,
        files: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        url = f"{GRAPH_API_BASE_URL}/{endpoint}"
        req_params = dict(params) if params else {}
        if files is not None:
            req_data = dict(data) if data else {}
            req_data["access_token"] = PAGE_ACCESS_TOKEN
            response = requests.request(
                method, url, params=req_params or None, data=req_data, files=files
            )
        else:
            req_params["access_token"] = PAGE_ACCESS_TOKEN
            response = requests.request(
                method, url, params=req_params, json=json, data=data
            )
        return response.json()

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
        target = (image_url or "").strip()
        if not target:
            raise ValueError("image_url must be a non-empty HTTP(S) URL or local file path")

        if _is_remote_http_url(target):
            return self._request(
                "POST",
                f"{PAGE_ID}/photos",
                {"url": target, "caption": caption},
            )

        local_path, mime_type = _resolve_local_image_path(target)
        with local_path.open("rb") as fh:
            return self._request(
                "POST",
                f"{PAGE_ID}/photos",
                data={"caption": caption},
                files={"source": (local_path.name, fh, mime_type)},
            )
    
    def send_dm_to_user(self, user_id: str, message: str) -> dict[str, Any]:
        payload = {
            "recipient": {"id": user_id},
            "message": {"text": message},
            "messaging_type": "RESPONSE"
        }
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
