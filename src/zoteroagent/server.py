"""ZoteroAgent MCP server.

The service surface (targets, credentials, routes, instructions and any notice)
is declared in adapter.json. The HTTP rules live in the vendored kit under
_kit/; never edit those files here, change the kit and vendor it again.

Add typed tools for this service in register_extra_tools. A typed tool that
reaches the network uses the kit's SafeHttpClient, never httpx or requests
directly, and no tool runs a local command: the Developer shell is the one
command runner in Biorouter.
"""

import logging
import os
from importlib import resources

from fastmcp import FastMCP

from zoteroagent import __version__
from zoteroagent._kit import KIT_VERSION
from zoteroagent._kit.safe_http import RequestRefused, SafeHttpClient
from zoteroagent._kit.spec import AdapterSpec, load_adapter_spec
from zoteroagent._kit.tools import build_server
from zoteroagent.request_policy import request_path, validate_create

LOG_LEVEL_ENV = "ZOTERO_LOG_LEVEL"


def _without_redirect_location(result: dict) -> dict:
    if "redirect_refused" in result:
        # Attachment redirects can hold a signed storage URL in Location.
        result["headers"].pop("location", None)
    return result


class ZoteroHttpClient(SafeHttpClient):
    def read(self, target_name, path, *, query=None, json_body=None, accept=None, timeout_s=None):
        try:
            request_path(path, query)
        except ValueError as exc:
            raise RequestRefused(str(exc)) from None
        result = super().read(
            target_name, path, query=query, json_body=json_body, accept=accept, timeout_s=timeout_s
        )
        return _without_redirect_location(result)

    def write(self, target_name, method, path, *, query=None, json_body=None, accept=None, timeout_s=None):
        try:
            validate_create(path, query, json_body)
        except ValueError as exc:
            raise RequestRefused(str(exc)) from None
        result = super().write(
            target_name, method, path, query=query, json_body=json_body, accept=accept, timeout_s=timeout_s
        )
        return _without_redirect_location(result)


def load_spec() -> AdapterSpec:
    text = resources.files("zoteroagent").joinpath("adapter.json").read_text(encoding="utf-8")
    return load_adapter_spec(text)


def register_extra_tools(mcp: FastMCP, spec: AdapterSpec) -> None:
    """Typed tools for this service. None by default."""


def create_server() -> FastMCP:
    spec = load_spec()
    client = ZoteroHttpClient(
        spec.targets,
        user_agent=f"biorouter-zotero/{__version__} (brxt-adapter-kit {KIT_VERSION})",
        trust_env=False,
    )
    mcp = build_server(spec, version=__version__, client=client)
    register_extra_tools(mcp, spec)
    return mcp


def main() -> None:
    level = os.getenv(LOG_LEVEL_ENV, "INFO").strip().upper()
    logging.basicConfig(level=logging.getLevelNamesMapping().get(level, logging.INFO))
    create_server().run(transport="stdio", show_banner=False)


if __name__ == "__main__":
    main()
