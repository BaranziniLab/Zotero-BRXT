# Zotero Library

A Biorouter extension for Zotero.

Read Zotero libraries, collections, items and tags through the Zotero web API, and add items or collections with approval. Your key goes only to api.zotero.org.

Current version: **0.2.1**

This is a Biorouter extension (a `.brxt` bundle) built on the BRXT adapter kit
1.0.1. Install it from BAAM in Biorouter, or from a file:

```bash
biorouter extension install dist/zoteroagent.brxt
```

## Tools

- `zotero_status`: shows which targets are configured, their routes and which settings are present. It never shows a value and makes no network call.
- `zotero_get`: reads from a target. It sends `GET`, or `POST` on routes declared as reads, and is marked read only, so Biorouter's Smart approval runs it without asking.
- `zotero_write`: changes data on a declared write route. It is marked destructive, so Biorouter asks you before every call.

## Targets

| Target | Base URL | Credential | Reads | Writes |
| --- | --- | --- | --- | --- |
| `zotero` | `https://api.zotero.org` | `ZOTERO_API_KEY` (header, optional) | GET `/**` | POST `/users/*/items`, POST `/users/*/collections`, POST `/groups/*/items`, POST `/groups/*/collections` |

## Settings

| Variable | Required | Secret | Purpose |
| --- | --- | --- | --- |
| `ZOTERO_API_KEY` | no | yes | Zotero API key, sent only to api.zotero.org |
| `ZOTERO_USER_ID` | no | no | Your numeric Zotero user id, used in paths like /users/<id>/items |
| `ZOTERO_GROUP_ID` | no | no | A numeric Zotero group id, used in paths like /groups/<id>/items |
| `ZOTERO_LOG_LEVEL` | no | no | Logging level |

## How it protects your credentials

- Each credential is attached only to requests for its own target's host. A full URL
  that names another host, a path starting with `//`, plain `http` and a redirect to
  another host are all refused, so a prompt that names a URL cannot move a key off
  the service it belongs to.
- Reads use `GET`, or `POST` on the routes declared as reads. Writes go through a
  separate tool that Biorouter asks you to approve every time, and only to declared
  routes.
- The extension never runs a local command. Use Biorouter's Developer shell for that.
- Credential values never appear in tool results, error messages or logs.

## Develop and release

```bash
uv sync
uv run python -m unittest discover -s tests -v   # contract tests and leak suite
uv run python scripts/build_brxt.py               # writes dist/zoteroagent.brxt and SHA256SUMS
uv run python scripts/version.py X.Y.Z            # moves every version string together
```

Push a tag `vX.Y.Z` equal to the manifest version to publish a release. The release
workflow refuses any other tag. Do not edit `src/zoteroagent/_kit/` or `tests/kit_testing/`:
they are vendored from the kit in the Biorouter repository
(`scripts/brxt-adapter-kit/`, documented in `docs/extensions/brxt-adapter-kit.md`).

## Provenance and credits

Made by the Baranzini Lab (Wanjun Gu, UCSF).

Original work of the Baranzini Lab.

### Sources

| Source | Version or commit | Licence | Credit and people | Use and what |
| --- | --- | --- | --- | --- |
| [FastMCP](https://github.com/PrefectHQ/fastmcp) | version 4.2.3 | Apache-2.0 | Prefect | installed as a dependency: Python dependency (fastmcp\>=4.0,\<5, locked at 4.2.3): the MCP server framework the vendored adapter kit runs on |
| [HTTPX](https://github.com/encode/httpx) | version 0.28.1 | BSD-3-Clause | Encode OSS Ltd | installed as a dependency: Python dependency (httpx\>=0.28.1,\<1, locked at 0.28.1): the HTTP client the vendored adapter kit sends every request with |
| [Pydantic](https://github.com/pydantic/pydantic) | version 2.13.4 | MIT | Pydantic Services Inc. and individual contributors | installed as a dependency: Python dependency (pydantic\>=2.11.7,\<3, locked at 2.13.4): the vendored adapter kit declares its tool arguments with pydantic fields |
| [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) | version 2.3.0 | MIT | Anthropic, PBC | installed as a dependency: Python dependency: the MCP types (mcp.types) the kit's tools return and annotate; FastMCP installs it |

### Data and services

| Data or service | Kind | Provider | Terms | How it is used | Citation |
| --- | --- | --- | --- | --- | --- |
| [Zotero Web API (api.zotero.org)](https://api.zotero.org) | service | Corporation for Digital Scholarship | The Corporation for Digital Scholarship publishes the [Zotero Terms of Service](https://www.zotero.org/support/terms/terms_of_service) (effective 2014-10-07, page updated 2026-06-13). Section 6(h) restricts automated access. Zotero separately documents [Web API v3](https://www.zotero.org/support/dev/web_api/v3/). How section 6(h) applies to this extension’s use of that API remains unresolved. | Reads use zotero_get. Writes to add items or collections use zotero_write and require approval in Biorouter for each call. The extension uses the person’s API key when configured. |  |

### Earlier versions

| Idea | Credit and people | What it shaped | Citation |
| --- | --- | --- | --- |
| [Scientific Agent Skills](https://github.com/K-Dense-AI/scientific-agent-skills) | K-Dense Inc. | the choice of service for version 0.1.0 followed K-Dense's skill list one for one (its pyzotero skill) | Timothy Kassis, Vinayak Agarwal, Yuhuan He, Darshil Patel and Aubrey M. Brueckner. Scientific Agent Skills: A Library of Procedural Knowledge for Research Agents. arXiv:2609.00065 (2026). doi:10.48550/arXiv.2609.00065 |

### Contributors

- Wanjun Gu, Baranzini Lab, UCSF: author

The copyright lines and licences of the components above are in `NOTICE`.

Curated and organized by Wanjun Gu, Baranzini Lab, UCSF.

## License

Apache-2.0. See `LICENSE` and `NOTICE`.
