from mcp.server.fastmcp import FastMCP
from manager import Manager
from typing import Any

mcp = FastMCP("FacebookMCP")
manager = Manager()

@mcp.tool()
def post_to_facebook(message: str) -> dict[str, Any]:
    """Create a new Facebook Page post with a text message.
    Input: message (str)
    Output: dict with post ID and creation status
    """
    return manager.post_to_facebook(message)

@mcp.tool()
def reply_to_comment(post_id: str, comment_id: str, message: str) -> dict[str, Any]:
    """Reply to a specific comment on a Facebook post.
    Input: post_id (str), comment_id (str), message (str)
    Output: dict with reply creation status
    """
    return manager.reply_to_comment(post_id, comment_id, message)

@mcp.tool()
def get_page_posts() -> dict[str, Any]:
    """Fetch the most recent posts on the Page.
    Input: None
    Output: dict with list of post objects and metadata
    """
    return manager.get_page_posts()

@mcp.tool()
def get_post_comments(post_id: str) -> dict[str, Any]:
    """Retrieve all comments for a given post.
    Input: post_id (str)
    Output: dict with comment objects
    """
    return manager.get_post_comments(post_id)

@mcp.tool()
def delete_post(post_id: str) -> dict[str, Any]:
    """Delete a specific post from the Facebook Page.
    Input: post_id (str)
    Output: dict with deletion result
    """
    return manager.delete_post(post_id)

@mcp.tool()
def delete_comment(comment_id: str) -> dict[str, Any]:
    """Delete a specific comment from the Page.
    Input: comment_id (str)
    Output: dict with deletion result
    """
    return manager.delete_comment(comment_id)


@mcp.tool()
def hide_comment(comment_id: str) -> dict[str, Any]:
    """Hide a comment from public view."""
    return manager.hide_comment(comment_id)


@mcp.tool()
def unhide_comment(comment_id: str) -> dict[str, Any]:
    """Unhide a previously hidden comment."""
    return manager.unhide_comment(comment_id)

@mcp.tool()
def delete_comment_from_post(post_id: str, comment_id: str) -> dict[str, Any]:
    """Alias to delete a comment on a post.
    Input: post_id (str), comment_id (str)
    Output: dict with deletion result
    """
    return manager.delete_comment_from_post(post_id, comment_id)

@mcp.tool()
def filter_negative_comments(comments: dict[str, Any]) -> list[dict[str, Any]]:
    """Filter comments for basic negative sentiment.
    Input: comments (dict)
    Output: list of flagged negative comments
    """
    return manager.filter_negative_comments(comments)

@mcp.tool()
def get_number_of_comments(post_id: str) -> int:
    """Count the number of comments on a given post.
    Input: post_id (str)
    Output: integer count of comments
    """
    return manager.get_number_of_comments(post_id)

@mcp.tool()
def get_number_of_likes(post_id: str) -> int:
    """Return the number of likes on a post.
    Input: post_id (str)
    Output: integer count of likes
    """
    return manager.get_number_of_likes(post_id)

@mcp.tool()
def get_post_insights(post_id: str) -> dict[str, Any]:
    """Fetch all insights metrics (impressions, reactions, clicks, etc).
    Input: post_id (str)
    Output: dict with multiple metrics and their values
    """
    return manager.get_post_insights(post_id)

@mcp.tool()
def get_post_impressions(post_id: str) -> dict[str, Any]:
    """Fetch total impressions of a post.
    Input: post_id (str)
    Output: dict with total impression count
    """
    return manager.get_post_impressions(post_id)

@mcp.tool()
def get_post_impressions_unique(post_id: str) -> dict[str, Any]:
    """Fetch unique impressions of a post.
    Input: post_id (str)
    Output: dict with unique impression count
    """
    return manager.get_post_impressions_unique(post_id)

@mcp.tool()
def get_post_impressions_paid(post_id: str) -> dict[str, Any]:
    """Fetch paid impressions of a post.
    Input: post_id (str)
    Output: dict with paid impression count
    """
    return manager.get_post_impressions_paid(post_id)

@mcp.tool()
def get_post_impressions_organic(post_id: str) -> dict[str, Any]:
    """Fetch organic impressions of a post.
    Input: post_id (str)
    Output: dict with organic impression count
    """
    return manager.get_post_impressions_organic(post_id)

@mcp.tool()
def get_post_engaged_users(post_id: str) -> dict[str, Any]:
    """Fetch number of engaged users.
    Input: post_id (str)
    Output: dict with engagement count
    """
    return manager.get_post_engaged_users(post_id)

@mcp.tool()
def get_post_clicks(post_id: str) -> dict[str, Any]:
    """Fetch number of post clicks.
    Input: post_id (str)
    Output: dict with click count
    """
    return manager.get_post_clicks(post_id)

@mcp.tool()
def get_post_reactions_like_total(post_id: str) -> dict[str, Any]:
    """Fetch number of 'Like' reactions.
    Input: post_id (str)
    Output: dict with like count
    """
    return manager.get_post_reactions_like_total(post_id)

@mcp.tool()
def get_post_reactions_love_total(post_id: str) -> dict[str, Any]:
    """Fetch number of 'Love' reactions.
    Input: post_id (str)
    Output: dict with love count
    """
    return manager.get_post_reactions_love_total(post_id)

@mcp.tool()
def get_post_reactions_wow_total(post_id: str) -> dict[str, Any]:
    """Fetch number of 'Wow' reactions.
    Input: post_id (str)
    Output: dict with wow count
    """
    return manager.get_post_reactions_wow_total(post_id)

@mcp.tool()
def get_post_reactions_haha_total(post_id: str) -> dict[str, Any]:
    """Fetch number of 'Haha' reactions.
    Input: post_id (str)
    Output: dict with haha count
    """
    return manager.get_post_reactions_haha_total(post_id)

@mcp.tool()
def get_post_reactions_sorry_total(post_id: str) -> dict[str, Any]:
    """Fetch number of 'Sorry' reactions.
    Input: post_id (str)
    Output: dict with sorry count
    """
    return manager.get_post_reactions_sorry_total(post_id)

@mcp.tool()
def get_post_reactions_anger_total(post_id: str) -> dict[str, Any]:
    """Fetch number of 'Anger' reactions.
    Input: post_id (str)
    Output: dict with anger count
    """
    return manager.get_post_reactions_anger_total(post_id)

@mcp.tool()
def get_post_top_commenters(post_id: str) -> list[dict[str, Any]]:
    """Get the top commenters on a post.
    Input: post_id (str)
    Output: list of user IDs with comment counts
    """
    return manager.get_post_top_commenters(post_id)

@mcp.tool()
def post_image_to_facebook(image_url: str, caption: str) -> dict[str, Any]:
    """Post an image with a caption to the Facebook page.
    Input: image_url (str), caption (str)
    Output: dict of post result
    """
    return manager.post_image_to_facebook(image_url, caption)

@mcp.tool()
def send_dm_to_user(user_id: str, message: str) -> dict[str, Any]:
    """Send a direct message to a user.
    Input: user_id (str), message (str)
    Output: dict of result from Messenger API
    """
    return manager.send_dm_to_user(user_id, message)

@mcp.tool()
def update_post(post_id: str, new_message: str) -> dict[str, Any]:
    """Updates an existing post's message.
    Input: post_id (str), new_message (str)
    Output: dict of update result
    """
    return manager.update_post(post_id, new_message)
@mcp.tool()
def schedule_post(message: str, publish_time: int) -> dict[str, Any]:
    """Schedule a new post for future publishing.
    Input: message (str), publish_time (Unix timestamp)
    Output: dict with scheduled post info
    """
    return manager.schedule_post(message, publish_time)

@mcp.tool()
def get_page_fan_count() -> int:
    """Get the Page's total fan/like count.
    Input: None
    Output: integer fan count
    """
    return manager.get_page_fan_count()

@mcp.tool()
def get_post_share_count(post_id: str) -> int:
    """Get the number of shares for a post.
    Input: post_id (str)
    Output: integer share count
    """
    return manager.get_post_share_count(post_id)


@mcp.tool()
def get_post_reactions_breakdown(post_id: str) -> dict[str, Any]:
    """Get counts for all reaction types on a post."""
    return manager.get_post_reactions_breakdown(post_id)


@mcp.tool()
def bulk_delete_comments(comment_ids: list[str]) -> list[dict[str, Any]]:
    """Delete multiple comments by ID."""
    return manager.bulk_delete_comments(comment_ids)


@mcp.tool()
def bulk_hide_comments(comment_ids: list[str]) -> list[dict[str, Any]]:
    """Hide multiple comments by ID."""
    return manager.bulk_hide_comments(comment_ids)


@mcp.tool()
def bulk_unhide_comments(comment_ids: list[str]) -> list[dict[str, Any]]:
    """Unhide multiple comments by ID."""
    return manager.bulk_unhide_comments(comment_ids)


@mcp.tool()
def get_comment_replies(comment_id: str) -> dict[str, Any]:
    """Get all replies to a specific comment."""
    return manager.get_comment_replies(comment_id)


@mcp.tool()
def get_post_permalink(post_id: str) -> dict[str, Any]:
    """Get the permalink URL of a post."""
    return manager.get_post_permalink(post_id)


@mcp.tool()
def get_scheduled_posts() -> dict[str, Any]:
    """List all scheduled (unpublished) posts on the Page."""
    return manager.get_scheduled_posts()


@mcp.tool()
def get_page_info() -> dict[str, Any]:
    """Get extended information about the Facebook Page."""
    return manager.get_page_info()


@mcp.tool()
def get_instagram_account() -> dict[str, Any]:
    """Get the Instagram professional account linked to the configured Facebook Page."""
    return manager.get_instagram_account()


@mcp.tool()
def get_instagram_profile(fields: str = "") -> dict[str, Any]:
    """Get profile metadata for the linked Instagram professional account."""
    return manager.get_instagram_profile(fields)


@mcp.tool()
def get_instagram_media(limit: int = 25) -> dict[str, Any]:
    """List recent Instagram media for the linked professional account."""
    return manager.get_instagram_media(limit)


@mcp.tool()
def get_instagram_media_details(media_id: str) -> dict[str, Any]:
    """Get details for one Instagram media object."""
    return manager.get_instagram_media_details(media_id)


@mcp.tool()
def create_instagram_image_container(image_url: str, caption: str = "", is_carousel_item: bool = False) -> dict[str, Any]:
    """Create an unpublished Instagram image media container from a public image URL."""
    return manager.create_instagram_image_container(image_url, caption, is_carousel_item)


@mcp.tool()
def create_instagram_video_container(video_url: str, caption: str = "", is_carousel_item: bool = False) -> dict[str, Any]:
    """Create an unpublished Instagram video media container from a public video URL."""
    return manager.create_instagram_video_container(video_url, caption, is_carousel_item)


@mcp.tool()
def create_instagram_reel_container(video_url: str, caption: str = "") -> dict[str, Any]:
    """Create an unpublished Instagram Reel container from a public video URL."""
    return manager.create_instagram_reel_container(video_url, caption)


@mcp.tool()
def create_instagram_carousel_container(children: list[str], caption: str = "") -> dict[str, Any]:
    """Create an unpublished Instagram carousel container from child container IDs."""
    return manager.create_instagram_carousel_container(children, caption)


@mcp.tool()
def get_instagram_container_status(creation_id: str) -> dict[str, Any]:
    """Get the processing status for an Instagram media container."""
    return manager.get_instagram_container_status(creation_id)


@mcp.tool()
def publish_instagram_container(creation_id: str) -> dict[str, Any]:
    """Publish a finished Instagram media container."""
    return manager.publish_instagram_container(creation_id)


@mcp.tool()
def post_image_to_instagram(image_url: str, caption: str = "", max_wait_seconds: int = 60) -> dict[str, Any]:
    """Create and publish an Instagram image post from a public image URL."""
    return manager.post_image_to_instagram(image_url, caption, max_wait_seconds)


@mcp.tool()
def post_video_to_instagram(video_url: str, caption: str = "", max_wait_seconds: int = 120) -> dict[str, Any]:
    """Create and publish an Instagram video post from a public video URL."""
    return manager.post_video_to_instagram(video_url, caption, max_wait_seconds)


@mcp.tool()
def post_reel_to_instagram(video_url: str, caption: str = "", max_wait_seconds: int = 120) -> dict[str, Any]:
    """Create and publish an Instagram Reel from a public video URL."""
    return manager.post_reel_to_instagram(video_url, caption, max_wait_seconds)


@mcp.tool()
def get_instagram_media_comments(media_id: str, limit: int = 25) -> dict[str, Any]:
    """List comments on an Instagram media object."""
    return manager.get_instagram_media_comments(media_id, limit)


@mcp.tool()
def comment_on_instagram_media(media_id: str, message: str) -> dict[str, Any]:
    """Create a comment on an Instagram media object."""
    return manager.comment_on_instagram_media(media_id, message)


@mcp.tool()
def reply_to_instagram_comment(comment_id: str, message: str) -> dict[str, Any]:
    """Reply to an Instagram comment."""
    return manager.reply_to_instagram_comment(comment_id, message)


@mcp.tool()
def get_instagram_comment_replies(comment_id: str, limit: int = 25) -> dict[str, Any]:
    """List replies to an Instagram comment."""
    return manager.get_instagram_comment_replies(comment_id, limit)


@mcp.tool()
def hide_instagram_comment(comment_id: str) -> dict[str, Any]:
    """Hide an Instagram comment."""
    return manager.hide_instagram_comment(comment_id)


@mcp.tool()
def unhide_instagram_comment(comment_id: str) -> dict[str, Any]:
    """Unhide an Instagram comment."""
    return manager.unhide_instagram_comment(comment_id)


@mcp.tool()
def delete_instagram_comment(comment_id: str) -> dict[str, Any]:
    """Delete an Instagram comment."""
    return manager.delete_instagram_comment(comment_id)


@mcp.tool()
def get_instagram_media_insights(media_id: str, metrics: list[str]) -> dict[str, Any]:
    """Get insights for an Instagram media object."""
    return manager.get_instagram_media_insights(media_id, metrics)


@mcp.tool()
def get_instagram_account_insights(
    metrics: list[str],
    period: str = "day",
    since: int | None = None,
    until: int | None = None,
) -> dict[str, Any]:
    """Get insights for the linked Instagram professional account."""
    return manager.get_instagram_account_insights(metrics, period, since, until)
