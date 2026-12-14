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
        self.root_dir = Path(self.tmp.name)
        self.upload_dir = self.root_dir / "uploads"
        self.upload_dir.mkdir()
        self.outside_dir = self.root_dir / "outside"
        self.outside_dir.mkdir()
        self._env_patch = patch.dict(
            os.environ, {"FACEBOOK_UPLOAD_DIR": str(self.upload_dir)}, clear=False
        )
        self._env_patch.start()

    def tearDown(self) -> None:
        self._env_patch.stop()
        self.tmp.cleanup()

    def _mock_response(self, payload: dict) -> MagicMock:
        resp = MagicMock()
        resp.json.return_value = payload
        return resp

    @patch("facebook_api.requests.request")
    def test_posts_remote_https_url_even_when_upload_dir_unset(self, mock_req: MagicMock) -> None:
        mock_req.return_value = self._mock_response({"id": "photo_1", "post_id": "123_1"})

        with patch.dict(os.environ, {"FACEBOOK_UPLOAD_DIR": ""}, clear=False):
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
        nested = self.upload_dir / "nested"
        nested.mkdir()
        img_path = nested / "poster_vi_16x9.png"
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
    def test_uploads_allowed_image_extensions_with_exact_mime(self, mock_req: MagicMock) -> None:
        cases = [
            ("photo.jpg", "image/jpeg"),
            ("photo.JPEG", "image/jpeg"),
            ("photo.png", "image/png"),
            ("anim.gif", "image/gif"),
            ("bitmap.bmp", "image/bmp"),
            ("scan.tiff", "image/tiff"),
            ("modern.webp", "image/webp"),
        ]
        for filename, expected_mime in cases:
            with self.subTest(filename=filename):
                img_path = self.upload_dir / filename
                img_path.write_bytes(b"img-data")
                captured: dict = {}

                def fake_request(method, url, **kwargs):
                    captured["mime"] = kwargs["files"]["source"][2]
                    return self._mock_response({"id": "ok"})

                mock_req.side_effect = fake_request
                self.api.post_image_to_facebook(str(img_path), "Cap")
                self.assertEqual(captured["mime"], expected_mime)

    @patch("facebook_api.requests.request")
    def test_uploads_local_jpeg_via_file_uri_and_localhost_uri(self, mock_req: MagicMock) -> None:
        jpg_bytes = b"\xff\xd8\xff\xe0fake-jpeg-data"
        img_path = self.upload_dir / "my poster 16x9.jpg"
        img_path.write_bytes(jpg_bytes)

        uris = [
            img_path.as_uri(),
            img_path.as_uri().replace("file:///", "file://localhost/", 1),
        ]
        for uri in uris:
            with self.subTest(uri=uri):
                captured: dict = {}

                def fake_request(method, url, **kwargs):
                    source = kwargs["files"]["source"]
                    captured["filename"] = source[0]
                    captured["content"] = source[1].read()
                    captured["mime"] = source[2]
                    return self._mock_response({"id": "photo_uri_1"})

                mock_req.side_effect = fake_request
                result = self.api.post_image_to_facebook(uri, "From file URI")
                self.assertEqual(result, {"id": "photo_uri_1"})
                self.assertEqual(captured["filename"], "my poster 16x9.jpg")
                self.assertEqual(captured["mime"], "image/jpeg")
                self.assertEqual(captured["content"], jpg_bytes)

    @patch("facebook_api.requests.request")
    def test_rejects_disallowed_file_extensions_without_opening(self, mock_req: MagicMock) -> None:
        for name in ("secret.env", "notes.txt", "raw.unknownext", "vector.svg", "no_extension"):
            with self.subTest(name=name):
                bad_path = self.upload_dir / name
                bad_path.write_bytes(b"sensitive-data")
                with patch.object(Path, "open", side_effect=AssertionError("must not open")):
                    with self.assertRaises(ValueError):
                        self.api.post_image_to_facebook(str(bad_path), "Bad ext")

        mock_req.assert_not_called()

    @patch("facebook_api.requests.request")
    def test_rejects_oversized_and_empty_files_before_opening(self, mock_req: MagicMock) -> None:
        oversized = self.upload_dir / "huge.png"
        oversized.write_bytes(b"x" * 2048)
        empty = self.upload_dir / "empty.png"
        empty.write_bytes(b"")

        with patch.object(facebook_api, "MAX_IMAGE_SIZE_BYTES", 1024):
            with patch.object(Path, "open", side_effect=AssertionError("must not open oversized")):
                with self.assertRaises(ValueError):
                    self.api.post_image_to_facebook(str(oversized), "Too big")

        with patch.object(Path, "open", side_effect=AssertionError("must not open empty")):
            with self.assertRaises(ValueError):
                self.api.post_image_to_facebook(str(empty), "Empty")

        mock_req.assert_not_called()

    @patch("facebook_api.requests.request")
    def test_disables_local_upload_when_env_var_unset_or_invalid(self, mock_req: MagicMock) -> None:
        img_path = self.upload_dir / "poster.png"
        img_path.write_bytes(b"png-bytes")

        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop("FACEBOOK_UPLOAD_DIR", None)
            with self.assertRaises(ValueError):
                self.api.post_image_to_facebook(str(img_path), "Unset env")

        for bad_dir in ("", "   ", str(self.root_dir / "missing_dir"), str(img_path)):
            with self.subTest(bad_dir=bad_dir):
                with patch.dict(os.environ, {"FACEBOOK_UPLOAD_DIR": bad_dir}, clear=False):
                    with self.assertRaises(ValueError):
                        self.api.post_image_to_facebook(str(img_path), "Bad dir")

        mock_req.assert_not_called()

    @patch("facebook_api.requests.request")
    def test_rejects_paths_outside_allowed_upload_dir_and_traversal(self, mock_req: MagicMock) -> None:
        outside_img = self.outside_dir / "secret.png"
        outside_img.write_bytes(b"outside-bytes")

        sibling_prefix_dir = self.root_dir / "uploads_evil"
        sibling_prefix_dir.mkdir()
        sibling_img = sibling_prefix_dir / "trick.png"
        sibling_img.write_bytes(b"sibling-bytes")

        traversal = str(self.upload_dir / ".." / "outside" / "secret.png")
        missing_outside = str(self.outside_dir / "does_not_exist.png")

        for bad_path in (str(outside_img), str(sibling_img), traversal, missing_outside):
            with self.subTest(bad_path=bad_path):
                with self.assertRaises(ValueError):
                    self.api.post_image_to_facebook(bad_path, "Escape")

        mock_req.assert_not_called()

    @patch("facebook_api.requests.request")
    def test_rejects_symlink_escaping_upload_dir_or_disallowed_target(
        self, mock_req: MagicMock
    ) -> None:
        outside_img = self.outside_dir / "secret.png"
        outside_img.write_bytes(b"outside-secret")
        escape_link = self.upload_dir / "escape.png"

        inside_secret = self.upload_dir / "credentials.env"
        inside_secret.write_bytes(b"TOKEN=secret")
        disguised_link = self.upload_dir / "disguised.png"

        try:
            escape_link.symlink_to(outside_img)
            disguised_link.symlink_to(inside_secret)
            symlinks_supported = True
        except (OSError, NotImplementedError):
            symlinks_supported = False

        if symlinks_supported:
            with self.assertRaises(ValueError):
                self.api.post_image_to_facebook(str(escape_link), "Symlink escape")
            with self.assertRaises(ValueError):
                self.api.post_image_to_facebook(str(disguised_link), "Disguised symlink")
        else:
            # Verify symlink resolution enforcement deterministically even on OS configs without symlink privilege.
            fake_link = self.upload_dir / "simulated_link.png"
            fake_link.write_bytes(b"placeholder")
            real_resolve = Path.resolve

            def fake_resolve(path_self: Path, strict: bool = False) -> Path:
                if path_self.name == "simulated_link.png":
                    return real_resolve(outside_img, strict=strict)
                return real_resolve(path_self, strict=strict)

            with patch.object(Path, "resolve", fake_resolve):
                with self.assertRaises(ValueError):
                    self.api.post_image_to_facebook(str(fake_link), "Simulated symlink escape")

        mock_req.assert_not_called()

    @patch("facebook_api.requests.request")
    def test_rejects_non_localhost_file_uris_and_unc_network_paths(
        self, mock_req: MagicMock
    ) -> None:
        bad_targets = [
            "file://fileserver/share/poster.png",
            "file://127.0.0.1/share/poster.png",
            "file:////fileserver/share/poster.png",
            r"\\fileserver\share\poster.png",
            "//fileserver/share/poster.png",
        ]
        for bad in bad_targets:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    self.api.post_image_to_facebook(bad, "Network path")

        mock_req.assert_not_called()

    @patch("facebook_api.requests.request")
    def test_raises_file_not_found_for_missing_path_inside_upload_dir(
        self, mock_req: MagicMock
    ) -> None:
        missing = self.upload_dir / "does_not_exist.png"

        with self.assertRaises(FileNotFoundError):
            self.api.post_image_to_facebook(str(missing), "Missing")

        mock_req.assert_not_called()

    @patch("facebook_api.requests.request")
    def test_raises_value_error_for_directory_path(self, mock_req: MagicMock) -> None:
        with self.assertRaises(ValueError):
            self.api.post_image_to_facebook(str(self.upload_dir), "Directory")

        mock_req.assert_not_called()

    @patch("facebook_api.requests.request")
    def test_raises_value_error_for_empty_or_whitespace_image_url(
        self, mock_req: MagicMock
    ) -> None:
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
        img_path = self.upload_dir / "manager_test.png"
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

        img_path = self.upload_dir / "server_test.png"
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
