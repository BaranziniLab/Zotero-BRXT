"""Zotero request rules and their wiring into the HTTP kit."""

import importlib.util
import json
import logging
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from zoteroagent import __version__
from zoteroagent.request_policy import request_path, validate_create

SPEC = json.loads((ROOT / "src/zoteroagent/adapter.json").read_text(encoding="utf-8"))
RUNTIME_AVAILABLE = all(importlib.util.find_spec(name) for name in ("fastmcp", "httpx", "mcp", "pydantic"))


class ZoteroPolicy(unittest.TestCase):
    def test_declared_routes_and_service_version(self):
        target, = SPEC["targets"]
        self.assertEqual(target["base_url"], "https://api.zotero.org")
        self.assertEqual(target["headers"]["Zotero-API-Version"], "3")
        self.assertEqual(target.get("read_post_routes", []), [])
        for library in ("users", "groups"):
            for resource in ("items", "collections"):
                read_path = f"/{library}/*/{resource}"
                self.assertIn(read_path, target["get_routes"])
                self.assertIn({"method": "POST", "path": read_path}, target["write_routes"])
        self.assertEqual(len(target["write_routes"]), 4)

    def test_reads_accept_filters_and_full_urls(self):
        for path in ("/users/123/items?limit=10", "https://api.zotero.org/users/123/items?limit=10"):
            with self.subTest(path=path):
                self.assertEqual(request_path(path, {"tag": "reviewed"}), "/users/123/items")

    def test_keys_belong_in_settings(self):
        for path, query in (
            ("/users/123/items", {"key": "example-value"}),
            ("https://api.zotero.org/users/123/items?key=example-value", None),
            ("/users/123/items?%4bEy=example-value", None),
            ("/users/123/items?Zotero-API-Key=example-value", None),
            ("/users/123/items", {"zotero-api-key": "example-value"}),
            ("/users/123/items", {"Authorization": "example-value"}),
        ):
            with self.subTest(path=path, query=query):
                with self.assertRaisesRegex(ValueError, r"^Set the Zotero API key in the extension settings\.$"):
                    request_path(path, query)

    def test_long_path_is_refused_before_parsing(self):
        with self.assertRaisesRegex(ValueError, "path is too long"):
            request_path("/items?tag=" + "a" * 4096, None)

    def test_create_accepts_all_four_library_routes(self):
        for library in ("users", "groups"):
            for resource, body in (("items", [{"itemType": "book"}]), ("collections", [{"name": "Reading"}])):
                path = f"/{library}/123/{resource}"
                with self.subTest(path=path):
                    validate_create(path, None, body)
                    validate_create(f"https://api.zotero.org{path}", None, body)

    def test_create_requires_numeric_library_and_collection_level_path(self):
        for path in ("/users/ID/items", "/groups/123/items/ABCDEFGH", "/users/123/tags"):
            with self.subTest(path=path):
                with self.assertRaisesRegex(ValueError, "numeric Zotero library ID"):
                    validate_create(path, None, [{"itemType": "book"}])

    def test_create_rejects_missing_invalid_and_existing_objects(self):
        for body in (None, [], {"name": "Reading"}, ["Reading"]):
            with self.subTest(body=body):
                with self.assertRaisesRegex(ValueError, "nonempty JSON array"):
                    validate_create("/groups/123/collections", None, body)
        for existing in ({"key": "ABCDEFGH"}, {"version": 7}):
            with self.subTest(existing=existing):
                with self.assertRaisesRegex(ValueError, "Omit the top-level key and version"):
                    validate_create("/users/123/items", None, [{"itemType": "book"}, existing])


@unittest.skipUnless(RUNTIME_AVAILABLE, "Zotero runtime packages are unavailable")
class ZoteroClientWiring(unittest.TestCase):
    def test_invalid_logging_level_falls_back_to_info(self):
        from zoteroagent import server

        with (
            patch.dict("os.environ", {"ZOTERO_LOG_LEVEL": "BASIC_FORMAT"}),
            patch.object(server.logging, "basicConfig") as configure,
            patch.object(server, "create_server") as create,
        ):
            server.main()
        configure.assert_called_once_with(level=logging.INFO)
        create.return_value.run.assert_called_once_with(transport="stdio", show_banner=False)

    def test_server_passes_its_client_and_canonical_agent_to_the_kit(self):
        from zoteroagent import server

        with patch.object(server, "ZoteroHttpClient") as client, patch.object(server, "build_server") as build:
            self.assertIs(server.create_server(), build.return_value)
        self.assertFalse(client.call_args.kwargs["trust_env"])
        self.assertTrue(client.call_args.kwargs["user_agent"].startswith(f"biorouter-zotero/{__version__} "))
        self.assertIs(build.call_args.kwargs["client"], client.return_value)

    def test_advertised_write_retains_destructive_annotation_and_describes_permission_modes(self):
        import asyncio

        from zoteroagent.server import create_server

        mcp = create_server()
        write = asyncio.run(mcp.get_tool("zotero_write"))
        self.assertIsNotNone(write)
        self.assertTrue(write.annotations.destructiveHint)
        self.assertFalse(write.annotations.readOnlyHint)
        for text in (mcp.instructions, write.description):
            self.assertIn("Completely Autonomous", text)
            self.assertIn("Always allow", text)
            self.assertNotIn("before every", text)

    def test_other_origin_is_refused_before_transport(self):
        from zoteroagent._kit.safe_http import RequestRefused
        from zoteroagent.server import ZoteroHttpClient, load_spec

        client = ZoteroHttpClient(load_spec().targets, user_agent="unit-test", trust_env=False)
        with patch.object(client, "_send") as send:
            with self.assertRaises(RequestRefused):
                client.read("zotero", "https://other.example/users/123/items")
        send.assert_not_called()

    def test_legacy_write_route_refusal_uses_permission_modes(self):
        from zoteroagent._kit.safe_http import RequestRefused, SafeHttpClient
        from zoteroagent.server import ZoteroHttpClient, load_spec

        client = ZoteroHttpClient(load_spec().targets, user_agent="unit-test", trust_env=False)
        refusal = RequestRefused("If this is a change, use the write tool, which asks the person first.")
        with (
            patch.object(SafeHttpClient, "read", side_effect=refusal),
            self.assertRaisesRegex(RequestRefused, "Completely Autonomous runs the tool without asking"),
        ):
            client.read("zotero", "/users/123/items")

    def test_client_validates_before_calling_kit_and_filters_redirect_location(self):
        from httpx import Response, URL

        from zoteroagent._kit.safe_http import RequestRefused, SafeHttpClient
        from zoteroagent.server import ZoteroHttpClient, load_spec

        client = ZoteroHttpClient(load_spec().targets, user_agent="unit-test", trust_env=False)
        result = client._result(
            load_spec().targets[0],
            "GET",
            URL("https://api.zotero.org/users/123/items/ABCDEFGH/file"),
            Response(302, headers={"Location": "https://storage.example/file", "Content-Type": "text/plain"}),
            b"",
            False,
            [],
            redirect_refused={"to_origin": "https://storage.example"},
        )
        self.assertIn("location", result["headers"])
        with patch.object(SafeHttpClient, "read", return_value=result) as read:
            with self.assertRaises(RequestRefused):
                client.read("zotero", "/users/123/items", query={"key": "example-value"})
            read.assert_not_called()
            filtered = client.read("zotero", "/users/123/items/ABCDEFGH/file")
            self.assertEqual(filtered["headers"], {"content-type": "text/plain"})
            self.assertEqual(filtered["status_code"], 302)
        with patch.object(SafeHttpClient, "write", return_value={"status_code": 200}) as write:
            with self.assertRaises(RequestRefused):
                client.write("zotero", "POST", "/users/123/items", json_body=[{"key": "ABCDEFGH"}])
            write.assert_not_called()
            body = [{"itemType": "book", "title": "Example"}]
            self.assertEqual(client.write("zotero", "POST", "/users/123/items", json_body=body)["status_code"], 200)
            self.assertEqual(write.call_args.kwargs["json_body"], body)
