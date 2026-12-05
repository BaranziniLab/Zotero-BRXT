# Zotero Library

A Biorouter extension for Zotero.

Read Zotero libraries, collections, items and tags through the Zotero web API, and create items or collections. Your key goes only to api.zotero.org.

Current version: **0.2.2**

This is a Biorouter extension (a `.brxt` bundle) built on the BRXT adapter kit
1.0.1. Install it from BAAM in Biorouter, or download `zoteroagent.brxt` from
the release and install the file.

```bash
biorouter extension install ./zoteroagent.brxt
```

## Tools

- `zotero_status` shows the target, its routes and whether an API key is configured. It makes no network call.
- `zotero_get` sends `GET` to the Zotero Web API. Biorouter's Smart approval runs it without asking.
- `zotero_write` creates items or collections on the four routes below. Approval depends on your Biorouter permission mode. Manual and Smart approval ask unless you chose Always allow. Completely Autonomous runs the tool without asking.

## Targets

| Target | Base URL | Credential | Reads | Writes |
| --- | --- | --- | --- | --- |
| `zotero` | `https://api.zotero.org` | `ZOTERO_API_KEY` (header, optional) | GET `/**` | POST `/users/*/items`, POST `/users/*/collections`, POST `/groups/*/items`, POST `/groups/*/collections` |

Put the numeric library ID in the path, for example `/users/123/items` or
`/groups/123/collections`. For writes, pass a nonempty JSON array of new
objects. Omit each object's top-level `key` and `version` fields.

## Settings

| Variable | Required | Secret | Purpose |
| --- | --- | --- | --- |
| `ZOTERO_API_KEY` | no | yes | Zotero API key, sent only to api.zotero.org |
| `ZOTERO_USER_ID` | no | no | Legacy setting. Supply your numeric user ID in the tool path. |
| `ZOTERO_GROUP_ID` | no | no | Legacy setting. Supply the numeric group ID in the tool path. |
| `ZOTERO_LOG_LEVEL` | no | no | Logging level |

## Privacy

- API calls send the requested path, query parameters and any write body to `https://api.zotero.org`. The extension identifies itself as `biorouter-zotero` in its User-Agent.
- Configure the key in the extension settings. It is sent in the `Zotero-API-Key` header over HTTPS to the declared origin. The client ignores proxy settings from the environment and refuses redirects to other origins. Tool results omit refused redirect locations, which can contain signed attachment URLs.
- The HTTP kit redacts the configured credential from returned responses and errors and suppresses HTTP request logging. Zotero library data returned by a tool is available to the calling assistant.
- The extension runs no local commands.

## Known gaps

- The vendored kit 1.0.1 follows same-origin redirects without revalidating each hop against the declared routes.
- The kit applies network operation timeouts that can exceed the stated total `timeout_s`.
- How Zotero's automated-access terms apply to this Web API integration remains unresolved.
- Keep secrets out of all tool arguments. The extension protects the configured key and blocks known credential query names.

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
| [Zotero Web API (api.zotero.org)](https://api.zotero.org) | service | Corporation for Digital Scholarship | The Corporation for Digital Scholarship publishes the [Zotero Terms of Service](https://www.zotero.org/support/terms/terms_of_service) (effective 2014-10-07, page updated 2026-06-13). Section 6(h) restricts automated access. Zotero separately documents [Web API v3](https://www.zotero.org/support/dev/web_api/v3/). How section 6(h) applies to this extension’s use of that API remains unresolved. | Reads use zotero_get. Writes to add items or collections use zotero_write under the user's Biorouter permission mode. The extension uses the person’s API key when configured. |  |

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
