# Facebook and Instagram MCP Server

This project is a **MCP server** for automating and managing interactions on a Facebook Page and its linked Instagram professional account using the Meta Graph API. It exposes tools to create posts, moderate comments, fetch insights, and publish Instagram media — ready to plug into Claude, Codex, OpenClaw, or other LLM-based agents.

[![Trust Score](https://archestra.ai/mcp-catalog/api/badge/quality/HagaiHen/facebook-mcp-server)](https://archestra.ai/mcp-catalog/hagaihen__facebook-mcp-server)
<a href="https://glama.ai/mcp/servers/@HagaiHen/facebook-mcp-server">
  <img width="380" height="200" src="https://glama.ai/mcp/servers/@HagaiHen/facebook-mcp-server/badge" />
</a>

---

## 🤖 What Is This?

This MCP provides a suite of AI-callable tools that connect directly to a Facebook Page and its linked Instagram professional account, abstracting common API operations as LLM-friendly functions.

### ✅ Benefits

- Empowers **social media managers** to automate publishing, moderation, and analytics.
- Seamlessly integrates with **Claude Desktop or any Agent client**.
- Enables fine-grained control over Facebook and Instagram content from natural language.

---

## 📦 Features

### Facebook Page tools

| Tool                             | Description                                              |
|----------------------------------|----------------------------------------------------------|
| `post_to_facebook`               | Create a new Facebook post with a message.                          |
| `reply_to_comment`               | Reply to a specific comment on a post.                              |
| `get_page_posts`                 | Retrieve recent posts from the Page.                                |
| `get_post_comments`              | Fetch comments on a given post.                                     |
| `delete_post`                    | Delete a specific post by ID.                                       |
| `delete_comment`                 | Delete a specific comment by ID.                                    |
| `hide_comment`                   | Hide a comment from public view.                         |
| `unhide_comment`                 | Unhide a previously hidden comment.                      |
| `delete_comment_from_post`       | Alias for deleting a comment from a specific post.                  |
| `filter_negative_comments`       | Filter out comments with negative sentiment keywords.               |
| `get_number_of_comments`         | Count the number of comments on a post.                             |
| `get_number_of_likes`            | Count the number of likes on a post.                                |
| `get_post_impressions`           | Get total impressions on a post.                                    |
| `get_post_impressions_unique`    | Get number of unique users who saw the post.                        |
| `get_post_impressions_paid`      | Get number of paid impressions on the post.                         |
| `get_post_impressions_organic`   | Get number of organic impressions on the post.                      |
| `get_post_engaged_users`         | Get number of users who engaged with the post.                      |
| `get_post_clicks`                | Get number of clicks on the post.                                   |
| `get_post_reactions_like_total`  | Get total number of 'Like' reactions.                               |
| `get_post_top_commenters`        | Get the top commenters on a post.                                   |
| `post_image_to_facebook`         | Post an image with a caption to the Facebook page.                  |
| `send_dm_to_user`                | Send a direct message to a user.                                    |
| `update_post`                    | Updates an existing post's message.                                 |
| `schedule_post`                  | Schedule a post for future publication.                     |
| `get_page_fan_count`             | Retrieve the total number of Page fans.                     |
| `get_post_share_count`           | Get the number of shares on a post.                         |
| `get_post_reactions_breakdown`   | Get all reaction counts for a post in one call.              |
| `bulk_delete_comments`           | Delete multiple comments by ID.                              |
| `bulk_hide_comments`             | Hide multiple comments by ID.                               |
| `bulk_unhide_comments`           | Unhide multiple comments by ID.                             |
| `get_comment_replies`            | Get all replies to a specific comment.                      |
| `get_post_permalink`             | Get the permalink URL of a post.                            |
| `get_scheduled_posts`            | List all scheduled (unpublished) posts on the Page.         |
| `get_page_info`                  | Get extended Page details (name, about, category, website). |

### Instagram professional account tools

| Tool                                  | Description                                                |
|---------------------------------------|------------------------------------------------------------|
| `get_instagram_account`               | Get the Instagram account linked to the configured Page.    |
| `get_instagram_profile`               | Get profile metadata for the linked Instagram account.      |
| `get_instagram_media`                 | List recent Instagram media.                               |
| `get_instagram_media_details`         | Get details for one Instagram media object.                 |
| `create_instagram_image_container`    | Create an unpublished image container from a public URL.    |
| `create_instagram_video_container`    | Create an unpublished video container from a public URL.    |
| `create_instagram_reel_container`     | Create an unpublished Reel container from a public URL.     |
| `create_instagram_carousel_container` | Create an unpublished carousel from child container IDs.    |
| `get_instagram_container_status`      | Check media container processing status.                    |
| `publish_instagram_container`         | Publish a finished Instagram media container.               |
| `post_image_to_instagram`             | Create and publish an image post in one tool call.          |
| `post_video_to_instagram`             | Create and publish a video post in one tool call.           |
| `post_reel_to_instagram`              | Create and publish a Reel in one tool call.                 |
| `get_instagram_media_comments`        | List comments on Instagram media.                           |
| `comment_on_instagram_media`          | Comment on Instagram media.                                 |
| `reply_to_instagram_comment`          | Reply to an Instagram comment.                              |
| `get_instagram_comment_replies`       | List replies to an Instagram comment.                       |
| `hide_instagram_comment`              | Hide an Instagram comment.                                  |
| `unhide_instagram_comment`            | Unhide an Instagram comment.                                |
| `delete_instagram_comment`            | Delete an Instagram comment.                                |
| `get_instagram_media_insights`        | Get insights for Instagram media.                           |
| `get_instagram_account_insights`      | Get insights for the Instagram professional account.        |

---

## 🚀 Setup & Installation

### 1. Clone the Repository

```bash
git clone https://github.com/your-org/facebook-mcp-server.git
cd facebook-mcp-server
```

### 2. 🛠️ Installation

Install dependencies using uv, a fast Python package manager:
If uv is not already installed, run:
```bash
curl -Ls https://astral.sh/uv/install.sh | bash
```

Once uv is installed, install the project dependencies:
```bash
uv pip install -r requirements.txt
```

### 3. Set Up Environment

Create a .env file in the root directory and add your Facebook Page credentials.
You can obtain these from  https://developers.facebook.com/tools/explorer

```bash
FACEBOOK_ACCESS_TOKEN=your_facebook_page_access_token
FACEBOOK_PAGE_ID=your_page_id
# Optional. If omitted, the server resolves it from the Page's linked Instagram account.
INSTAGRAM_ACCOUNT_ID=your_instagram_professional_account_id
# Optional. Defaults to v22.0.
GRAPH_API_VERSION=v22.0
```

For Facebook Page publishing and moderation, the Page token needs scopes such as:

- `pages_show_list`
- `pages_read_engagement`
- `pages_manage_posts`
- `pages_manage_engagement`
- `pages_read_user_content`
- `pages_manage_metadata`
- `pages_messaging` (for Messenger tools)

For Instagram publishing, comments, and insights, the Page token also needs scopes such as:

- `instagram_basic`
- `instagram_content_publish`
- `instagram_manage_comments`
- `instagram_manage_insights`

Instagram publishing uses Meta's two-step container flow: create a media container, wait until it is `FINISHED`, then publish it. Media URLs must be publicly reachable by Meta's servers.

## 🧩 Using with Claude Desktop
To set up the FacebookMCP in Clade:

1.	Open Clade.
2.	Go to Settings → Developer → Edit Config.
3.	In the config file that opens, add the following entry:

```bash
"FacebookMCP": {
  "command": "uv",
  "args": [
    "run",
    "--with",
    "mcp[cli]",
    "--with",
    "requests",
    "--with",
    "python-dotenv",
    "mcp",
    "run",
    "/path/to/facebook-mcp-server/server.py"
  ]
}
```

---

## ✅ You’re Ready to Go!

That’s it — your Facebook MCP server is now fully configured and ready to power Claude Desktop. You can now post, moderate, and measure engagement all through natural language prompts!

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome!  
Feel free to fork the repo and submit a pull request.

- Create a branch: `git checkout -b feature/YourFeature`
- Commit your changes: `git commit -m 'feat: add new feature'`
- Push to the branch: `git push origin feature/YourFeature`
- Open a pull request 🎉
