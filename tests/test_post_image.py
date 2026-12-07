import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

os.environ.setdefault("FACEBOOK_ACCESS_TOKEN", "test-page-token")
os.environ.setdefault("FACEBOOK_PAGE_ID", "1234567890")

import facebook_api
from facebook_api import FacebookAPI
from manager import Manager


class TestPostImageToFacebook(unittest.TestCase):
    def setUp(self) -> None:
        self.api = FacebookAPI()
        self.tmp = tempfile.TemporaryDirectory()
        self.tmp_dir = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _mock_response(self, payload: dict) -> MagicMock:
        resp = MagicMock()
        resp.json.return_value = payload
        return resp

    @patch("facebook_api.requests.request")
    def test_posts_remote_https_url_via_url_param(self, mock_req: MagicMock) -> None:
        mock_req.return_value = self._mock_response({"id": "photo_1", "post_id": "123_1"})

        result = self.api.post_image_to_facebook(
            "https://example.com/poster.png", "Remote caption"
        )

        self.assertEqual(result, {"id": "photo_1", "post_id": "123_1"})
        mock_req.assert_called_once()
        method, url = mock_req.call_args.args[:2]
        kwargs = mock_req.call_args.kwargs
        self.assertEqual(method, "POST")
        self.assertTrue(url.endswith(f"/{facebook_api.PAGE_ID}/photos"))
        self.assertEqual(kwargs["params"]["url"], "https://example.com/poster.png")
        self.assertEqual(kwargs["params"]["caption"], "Remote caption")
        self.assertEqual(kwargs["params"]["access_token"], facebook_api.PAGE_ACCESS_TOKEN)
        self.assertIsNone(kwargs.get("files"))

    @patch("facebook_api.requests.request")
    def test_posts_remote_http_url_strips_whitespace(self, mock_req: MagicMock) -> None:
        mock_req.return_value = self._mock_response({"id": "photo_2"})

        self.api.post_image_to_facebook("  http://example.com/a.jpg  ", "Cap")

        kwargs = mock_req.call_args.kwargs
        self.assertEqual(kwargs["params"]["url"], "http://example.com/a.jpg")
        self.assertIsNone(kwargs.get("files"))

    @patch("facebook_api.requests.request")
    def test_uploads_local_png_file_via_multipart_source(self, mock_req: MagicMock) -> None:
        png_bytes = b"\x89PNG\r\n\x1a\nfake-png-content"
        img_path = self.tmp_dir / "poster_vi_16x9.png"
        img_path.write_bytes(png_bytes)

        captured: dict = {}

        def fake_request(method, url, **kwargs):
            captured["method"] = method
            captured["url"] = url
            captured["params"] = kwargs.get("params")
            captured["data"] = kwargs.get("data")
            source = kwargs["files"]["source"]
            captured["filename"] = source[0]
            captured["fh"] = source[1]
            captured["content"] = source[1].read()
            captured["mime"] = source[2]
            return self._mock_response({"id": "photo_local_1", "post_id": "123_99"})

        mock_req.side_effect = fake_request

        result = self.api.post_image_to_facebook(str(img_path), "Poster tiếng Việt ✨")

        self.assertEqual(result, {"id": "photo_local_1", "post_id": "123_99"})
        self.assertEqual(captured["method"], "POST")
        self.assertTrue(captured["url"].endswith(f"/{facebook_api.PAGE_ID}/photos"))
        self.assertEqual(captured["filename"], "poster_vi_16x9.png")
        self.assertEqual(captured["mime"], "image/png")
        self.assertEqual(captured["content"], png_bytes)
        self.assertTrue(captured["fh"].closed, "Uploaded file handle must be closed after request")
        self.assertEqual(captured["data"]["caption"], "Poster tiếng Việt ✨")
        self.assertEqual(captured["data"]["access_token"], facebook_api.PAGE_ACCESS_TOKEN)
        self.assertNotIn("url", captured["data"])
        self.assertFalse(captured["params"] and "access_token" in captured["params"])
        self.assertFalse(captured["params"] and "url" in captured["params"])

    @patch("facebook_api.requests.request")
    def test_uploads_local_jpeg_with_spaces_via_file_uri(self, mock_req: MagicMock) -> None:
        jpg_bytes = b"\xff\xd8\xff\xe0fake-jpeg-data"
        img_path = self.tmp_dir / "my poster 16x9.jpg"
        img_path.write_bytes(jpg_bytes)

        captured: dict = {}

        def fake_request(method, url, **kwargs):
            source = kwargs["files"]["source"]
            captured["filename"] = source[0]
            captured["content"] = source[1].read()
            captured["mime"] = source[2]
            return self._mock_response({"id": "photo_uri_1"})

        mock_req.side_effect = fake_request

        result = self.api.post_image_to_facebook(img_path.as_uri(), "From file URI")

        self.assertEqual(result, {"id": "photo_uri_1"})
        self.assertEqual(captured["filename"], "my poster 16x9.jpg")
        self.assertEqual(captured["mime"], "image/jpeg")
        self.assertEqual(captured["content"], jpg_bytes)

    @patch("facebook_api.requests.request")
    def test_uploads_unknown_extension_with_octet_stream_mime(self, mock_req: MagicMock) -> None:
        img_path = self.tmp_dir / "raw_image.unknownext"
        img_path.write_bytes(b"raw-bytes")

        captured: dict = {}

        def fake_request(method, url, **kwargs):
            captured["mime"] = kwargs["files"]["source"][2]
            return self._mock_response({"id": "photo_raw_1"})

        mock_req.side_effect = fake_request

        self.api.post_image_to_facebook(str(img_path), "Raw")
        self.assertEqual(captured["mime"], "application/octet-stream")

    @patch("facebook_api.requests.request")
    def test_raises_file_not_found_for_missing_local_path(self, mock_req: MagicMock) -> None:
        missing = self.tmp_dir / "does_not_exist.png"

        with self.assertRaises(FileNotFoundError):
            self.api.post_image_to_facebook(str(missing), "Missing")

        mock_req.assert_not_called()

    @patch("facebook_api.requests.request")
    def test_raises_value_error_for_directory_path(self, mock_req: MagicMock) -> None:
        with self.assertRaises(ValueError):
            self.api.post_image_to_facebook(str(self.tmp_dir), "Directory")

        mock_req.assert_not_called()

    @patch("facebook_api.requests.request")
    def test_raises_value_error_for_empty_or_whitespace_image_url(self, mock_req: MagicMock) -> None:
        for bad in ("", "   "):
            with self.assertRaises(ValueError):
                self.api.post_image_to_facebook(bad, "Empty")

        mock_req.assert_not_called()

    @patch("facebook_api.requests.request")
    def test_raises_value_error_for_unsupported_url_scheme(self, mock_req: MagicMock) -> None:
        with self.assertRaises(ValueError):
            self.api.post_image_to_facebook("ftp://example.com/poster.png", "FTP")

        mock_req.assert_not_called()

    @patch("facebook_api.requests.request")
    def test_raises_value_error_for_malformed_http_url(self, mock_req: MagicMock) -> None:
        for bad in ("http://", "https://"):
            with self.assertRaises(ValueError):
                self.api.post_image_to_facebook(bad, "Bad URL")

        mock_req.assert_not_called()

    @patch("facebook_api.requests.request")
    def test_request_does_not_mutate_caller_params_dict(self, mock_req: MagicMock) -> None:
        mock_req.return_value = self._mock_response({"ok": True})
        caller_params = {"fields": "id,name"}

        self.api._request("GET", "me", caller_params)

        self.assertEqual(caller_params, {"fields": "id,name"})

    @patch("facebook_api.requests.request")
    def test_manager_delegates_local_image_upload(self, mock_req: MagicMock) -> None:
        img_path = self.tmp_dir / "manager_test.png"
        img_path.write_bytes(b"\x89PNG\r\n\x1a\nok")

        def fake_request(method, url, **kwargs):
            self.assertIn("source", kwargs["files"])
            return self._mock_response({"id": "photo_mgr_1"})

        mock_req.side_effect = fake_request

        mgr = Manager()
        self.assertEqual(mgr.post_image_to_facebook(str(img_path), "Mgr"), {"id": "photo_mgr_1"})

    @patch("facebook_api.requests.request")
    def test_server_tool_delegates_local_image_upload(self, mock_req: MagicMock) -> None:
        import server

        img_path = self.tmp_dir / "server_test.png"
        img_path.write_bytes(b"\x89PNG\r\n\x1a\nok")

        def fake_request(method, url, **kwargs):
            self.assertIn("source", kwargs["files"])
            self.assertEqual(kwargs["data"]["caption"], "Server cap")
            return self._mock_response({"id": "photo_srv_1"})

        mock_req.side_effect = fake_request

        self.assertEqual(
            server.post_image_to_facebook(str(img_path), "Server cap"),
            {"id": "photo_srv_1"},
        )


if __name__ == "__main__":
    unittest.main()
