"""Validate Zotero-specific arguments before passing them to the HTTP kit."""

import re
from collections.abc import Mapping
from urllib.parse import parse_qsl, urlsplit

_CREATE_PATH = re.compile(r"/?(?:users|groups)/[1-9][0-9]*/(?:items|collections)/?")
_MAX_PATH_LENGTH = 4096
_CREDENTIAL_QUERY_NAMES = {"authorization", "key", "zotero-api-key"}


def request_path(path: str, query: Mapping[str, object] | None) -> str:
    if not isinstance(path, str):
        raise ValueError("path must be text.")
    if len(path) > _MAX_PATH_LENGTH:
        raise ValueError("path is too long.")
    try:
        parts = urlsplit(path)
    except ValueError:
        raise ValueError("path must be a valid Zotero path or URL.") from None
    if any(key.lower() in _CREDENTIAL_QUERY_NAMES for key, _ in parse_qsl(parts.query, keep_blank_values=True)) or (
        isinstance(query, Mapping)
        and any(isinstance(key, str) and key.lower() in _CREDENTIAL_QUERY_NAMES for key in query)
    ):
        raise ValueError("Set the Zotero API key in the extension settings.")
    return parts.path


def validate_create(path: str, query: Mapping[str, object] | None, body: object) -> None:
    if not _CREATE_PATH.fullmatch(request_path(path, query)):
        raise ValueError("Use an items or collections path with a numeric Zotero library ID.")
    if not isinstance(body, list) or not body or any(not isinstance(item, dict) for item in body):
        raise ValueError("Supply a nonempty JSON array of objects to create.")
    if any("key" in item or "version" in item for item in body):
        raise ValueError("Omit the top-level key and version fields when creating items or collections.")
