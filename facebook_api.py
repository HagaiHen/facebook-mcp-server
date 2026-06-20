import requests
from typing import Any
from config import GRAPH_API_BASE_URL, PAGE_ID, PAGE_ACCESS_TOKEN, INSTAGRAM_ACCOUNT_ID


class FacebookAPI:
    # Generic Graph API request method
    def _request(self, method: str, endpoint: str, params: dict[str, Any] = None, json: dict[str, Any] = None) -> dict[str, Any]:
        url = f"{GRAPH_API_BASE_URL}/{endpoint}"
        params = dict(params or {})
        params["access_token"] = PAGE_ACCESS_TOKEN
        response = requests.request(method, url, params=params, json=json)
        return response.json()

    def _missing_instagram_account(self) -> dict[str, Any]:
        return {
            "error": {
                "type": "ConfigurationError",
                "message": "No Instagram professional account is linked to the configured Facebook Page.",
            }
        }

    def _get_instagram_account_id(self) -> str | None:
        if INSTAGRAM_ACCOUNT_ID:
            return INSTAGRAM_ACCOUNT_ID
        account = self.get_instagram_account()
        return account.get("id")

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

    def get_instagram_account(self) -> dict[str, Any]:
        if INSTAGRAM_ACCOUNT_ID:
            return self._request(
                "GET",
                INSTAGRAM_ACCOUNT_ID,
                {"fields": "id,username,name,profile_picture_url"},
            )
        page = self._request(
            "GET",
            f"{PAGE_ID}",
            {"fields": "instagram_business_account{id,username,name,profile_picture_url}"},
        )
        return page.get("instagram_business_account") or self._missing_instagram_account()

    def get_instagram_profile(self, fields: str = None) -> dict[str, Any]:
        ig_id = self._get_instagram_account_id()
        if not ig_id:
            return self._missing_instagram_account()
        fields = fields or "id,username,name,biography,followers_count,follows_count,media_count,profile_picture_url,website"
        return self._request("GET", ig_id, {"fields": fields})

    def get_instagram_media(self, limit: int = 25) -> dict[str, Any]:
        ig_id = self._get_instagram_account_id()
        if not ig_id:
            return self._missing_instagram_account()
        fields = "id,caption,media_type,media_url,permalink,timestamp,username,thumbnail_url,like_count,comments_count"
        return self._request("GET", f"{ig_id}/media", {"fields": fields, "limit": limit})

    def get_instagram_media_details(self, media_id: str) -> dict[str, Any]:
        fields = (
            "id,caption,media_type,media_url,permalink,timestamp,username,"
            "thumbnail_url,like_count,comments_count,children{id,media_type,media_url,thumbnail_url,permalink}"
        )
        return self._request("GET", media_id, {"fields": fields})

    def create_instagram_image_container(self, image_url: str, caption: str = "", is_carousel_item: bool = False) -> dict[str, Any]:
        ig_id = self._get_instagram_account_id()
        if not ig_id:
            return self._missing_instagram_account()
        params: dict[str, Any] = {"image_url": image_url}
        if caption:
            params["caption"] = caption
        if is_carousel_item:
            params["is_carousel_item"] = True
        return self._request("POST", f"{ig_id}/media", params)

    def create_instagram_video_container(self, video_url: str, caption: str = "", is_carousel_item: bool = False) -> dict[str, Any]:
        ig_id = self._get_instagram_account_id()
        if not ig_id:
            return self._missing_instagram_account()
        params: dict[str, Any] = {"video_url": video_url, "media_type": "VIDEO"}
        if caption:
            params["caption"] = caption
        if is_carousel_item:
            params["is_carousel_item"] = True
        return self._request("POST", f"{ig_id}/media", params)

    def create_instagram_reel_container(self, video_url: str, caption: str = "") -> dict[str, Any]:
        ig_id = self._get_instagram_account_id()
        if not ig_id:
            return self._missing_instagram_account()
        params: dict[str, Any] = {"video_url": video_url, "media_type": "REELS"}
        if caption:
            params["caption"] = caption
        return self._request("POST", f"{ig_id}/media", params)

    def create_instagram_carousel_container(self, children: list[str], caption: str = "") -> dict[str, Any]:
        ig_id = self._get_instagram_account_id()
        if not ig_id:
            return self._missing_instagram_account()
        params: dict[str, Any] = {"media_type": "CAROUSEL", "children": ",".join(children)}
        if caption:
            params["caption"] = caption
        return self._request("POST", f"{ig_id}/media", params)

    def get_instagram_container_status(self, creation_id: str) -> dict[str, Any]:
        return self._request("GET", creation_id, {"fields": "id,status_code,status"})

    def publish_instagram_container(self, creation_id: str) -> dict[str, Any]:
        ig_id = self._get_instagram_account_id()
        if not ig_id:
            return self._missing_instagram_account()
        return self._request("POST", f"{ig_id}/media_publish", {"creation_id": creation_id})

    def get_instagram_media_comments(self, media_id: str, limit: int = 25) -> dict[str, Any]:
        fields = "id,text,username,timestamp,like_count,hidden,replies{id,text,username,timestamp,like_count,hidden}"
        return self._request("GET", f"{media_id}/comments", {"fields": fields, "limit": limit})

    def comment_on_instagram_media(self, media_id: str, message: str) -> dict[str, Any]:
        return self._request("POST", f"{media_id}/comments", {"message": message})

    def reply_to_instagram_comment(self, comment_id: str, message: str) -> dict[str, Any]:
        return self._request("POST", f"{comment_id}/replies", {"message": message})

    def get_instagram_comment_replies(self, comment_id: str, limit: int = 25) -> dict[str, Any]:
        return self._request(
            "GET",
            f"{comment_id}/replies",
            {"fields": "id,text,username,timestamp,like_count,hidden", "limit": limit},
        )

    def hide_instagram_comment(self, comment_id: str) -> dict[str, Any]:
        return self._request("POST", comment_id, {"hide": True})

    def unhide_instagram_comment(self, comment_id: str) -> dict[str, Any]:
        return self._request("POST", comment_id, {"hide": False})

    def delete_instagram_comment(self, comment_id: str) -> dict[str, Any]:
        return self._request("DELETE", comment_id, {})

    def get_instagram_media_insights(self, media_id: str, metrics: list[str]) -> dict[str, Any]:
        return self._request("GET", f"{media_id}/insights", {"metric": ",".join(metrics)})

    def get_instagram_account_insights(
        self,
        metrics: list[str],
        period: str = "day",
        since: int | None = None,
        until: int | None = None,
    ) -> dict[str, Any]:
        ig_id = self._get_instagram_account_id()
        if not ig_id:
            return self._missing_instagram_account()
        params: dict[str, Any] = {"metric": ",".join(metrics), "period": period}
        if since is not None:
            params["since"] = since
        if until is not None:
            params["until"] = until
        return self._request("GET", f"{ig_id}/insights", params)
