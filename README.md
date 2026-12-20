# SwarmKit skills

Pre-wired MCP servers and the skills that use them, for [SwarmKit](https://github.com/delivstat/swarmkit).

**The point is not the list — it is that each entry has been started and asked.** A curated list
nobody re-checks becomes an awesome-list, and those rot in months: a server renames a tool, changes
an argument, or disappears, and the entry keeps claiming it works. A nightly job starts every server
here and asks whether the tool each skill names still exists, so *verified* carries a date rather
than a promise.

**19 bundles · 77 skills.**

## How an entry is checked

Four questions, because *the tool exists* is the weakest of them and the easiest to mistake for
the others.

| | question | when |
| --- | --- | --- |
| **liveness** | does the tool this skill names still exist? | nightly |
| **schema** | is every skill a valid SwarmKit Skill, and does the example workspace load? | per push |
| **governance** | under `permission: readonly`, does the runtime's own gate allow the reads and deny the writes? | per push |
| **invocation** | called for real, does the tool answer — and does the server's own `readOnlyHint` agree with the effects we declared? | per push |

The last one matters most. Everything else compares a bundle against itself, so an effects map
that simply lies — `write_file: read` — passes them all; the gate's job is to believe the
declaration. The server's own hint is the one independent opinion available, and it is checked
against every declared effect on every server that publishes one.

[`examples/repo-report/`](examples/repo-report/) is a runnable workspace assembled only from
bundle blocks, pasted unchanged. It is the showcase and the fixture: CI loads it with the real
runtime, so a block SwarmKit cannot parse fails here rather than in your terminal.

## What you get for the paste

The hard part of adopting an MCP server is never the server. It is the `mcp_servers` block with the
right command and env, a `permission` tier, an `effects` map so `readonly` means something, an
`iam.required_scopes` that is neither too broad nor missing, and the argument shape the tool actually
wants. Every entry here has that already written down and checked.

## Index

| | bundle | skills | needs | verified |
| --- | --- | --- | --- | --- |
| ✅ | [Chrome DevTools](skills/chrome-devtools/) | 5 | `npm chrome-devtools-mcp` | 2026-12-19 |
| ✅ | [Context7](skills/context7/) | 2 | `npm @upstash/context7-mcp` | 2026-12-19 |
| ✅ | [Disposable desktops](skills/desktops/) | 12 | `pypi swarmkit-runtime (`swarmkit desktop-server`, bundled with the runtime)` | 2026-12-20 |
| ✅ | [DuckDB](skills/duckdb/) | 3 | `pypi mcp-server-motherduck` | 2026-12-19 |
| ❌ | [Excel](skills/excel/) | 6 | `pypi excel-mcp-server` | 2026-12-19 |
| ✅ | [Fetch](skills/fetch/) | 1 | `pypi mcp-server-fetch` | 2026-12-19 |
| ✅ | [Filesystem](skills/filesystem/) | 4 | `npm @modelcontextprotocol/server-filesystem` | 2026-12-19 |
| ✅ | [Fluree Memory](skills/fluree-memory/) | 4 | `github fluree/db (fluree CLI, `fluree mcp serve`)` | 2026-12-19 |
| ✅ | [Git](skills/git/) | 3 | `pypi mcp-server-git` | 2026-12-19 |
| 🔑 | [Gmail](skills/gmail/) | 3 | `Google Workspace remote MCP — https://developers.google.com/workspace/guides/configure-mcp-servers` | 2026-12-19 |
| 🔑 | [Google Calendar](skills/google-calendar/) | 4 | `Google Workspace remote MCP — https://developers.google.com/workspace/calendar/api/guides/configure-mcp-server` | 2026-12-19 |
| 🔑 | [Cloudflare Kitesurf](skills/kitesurf/) | 6 | `npm chrome-devtools-mcp, connected to Cloudflare Browser Run (browser=kitesurf) — https://developers.cloudflare.com/browser-run/cdp/mcp-clients/` | 2026-12-19 |
| ✅ | [MarkItDown](skills/markitdown/) | 1 | `pypi markitdown-mcp` | 2026-12-19 |
| ✅ | [Memory](skills/memory/) | 2 | `npm @modelcontextprotocol/server-memory` | 2026-12-19 |
| ✅ | [Playwright](skills/playwright/) | 3 | `npm @playwright/mcp` | 2026-12-19 |
| ✅ | [Sequential Thinking](skills/sequential-thinking/) | 1 | `npm @modelcontextprotocol/server-sequential-thinking` | 2026-12-19 |
| ❌ | [Serena](skills/serena/) | 6 | `git github.com/oraios/serena` | 2026-12-19 |
| ✅ | [Simple KB](skills/simple-kb/) | 9 | `pypi simple-kb (skb serve, MCP at /mcp)` | 2026-12-19 |
| ✅ | [Time](skills/time/) | 2 | `pypi mcp-server-time` | 2026-12-19 |

| mark | meaning |
| --- | --- |
| ✅ | the server started and every tool below was present, on the date shown |
| 🔑 | needs a credential public CI does not have — nobody has checked it for you |
| ❌ | a tool it names is gone; see the linked issue |
| ⬜ | not yet checked |

`🔑` is not a lesser badge for a worse entry — it is an honest one. Roughly three in five of the
most-wanted MCP servers need somebody's account, and a green tick that meant *we did not look*
would be worth less than no tick at all.

## Using one

Copy the `mcp_servers` entry from a bundle's page into your `workspace.yaml`, copy its skill files
into `skills/`, and grant them:

```yaml
skills:
  - pack:git          # every READ skill in the bundle, now and later
  - fs-write-file     # a write, named — bulk grants never carry one
```

A `pack:` grant carries reads only. Adding a read skill to a bundle reaches everyone holding it;
adding a write reaches nobody, so a bundle can never silently widen an agent that already has it.

## The bundles

### ✅ [Chrome DevTools](skills/chrome-devtools/)

Diagnose a page: performance traces, console errors, network requests and a Lighthouse audit.

Needs swarmkit-runtime `>=1.199.0` · upstream `npm chrome-devtools-mcp`

| skill | tool | effects |
| --- | --- | --- |
| [`cdt-analyze-insight`](skills/chrome-devtools/README.md) | `performance_analyze_insight` | read |
| [`cdt-console-messages`](skills/chrome-devtools/README.md) | `list_console_messages` | read |
| [`cdt-lighthouse-audit`](skills/chrome-devtools/README.md) | `lighthouse_audit` | read |
| [`cdt-network-requests`](skills/chrome-devtools/README.md) | `list_network_requests` | read |
| [`cdt-performance-trace`](skills/chrome-devtools/README.md) | `performance_start_trace` | write |

### ✅ [Context7](skills/context7/)

Up-to-date documentation for a library, fetched on demand.

Needs swarmkit-runtime `>=1.199.0` · upstream `npm @upstash/context7-mcp`

| skill | tool | effects |
| --- | --- | --- |
| [`library-docs`](skills/context7/README.md) | `query-docs` | read |
| [`resolve-library-id`](skills/context7/README.md) | `resolve-library-id` | read |

### ✅ [Disposable desktops](skills/desktops/)

Create a sandboxed Linux desktop, operate it through screenshots, clicks and typing, and destroy it. For apps with no API.

Needs swarmkit-runtime `>=1.293.0` · upstream `pypi swarmkit-runtime (`swarmkit desktop-server`, bundled with the runtime)`

| skill | tool | effects |
| --- | --- | --- |
| [`desktop-click`](skills/desktops/README.md) | `desktop_click` | write |
| [`desktop-create`](skills/desktops/README.md) | `desktop_create` | write |
| [`desktop-destroy`](skills/desktops/README.md) | `desktop_destroy` | write |
| [`desktop-key`](skills/desktops/README.md) | `desktop_key` | write |
| [`desktop-list`](skills/desktops/README.md) | `desktop_list` | read |
| [`desktop-profiles`](skills/desktops/README.md) | `desktop_profiles` | read |
| [`desktop-screenshot`](skills/desktops/README.md) | `desktop_screenshot` | read |
| [`desktop-scroll`](skills/desktops/README.md) | `desktop_scroll` | write |
| [`desktop-stack-propose`](skills/desktops/README.md) | `desktop_stack_propose` | write |
| [`desktop-stack-show`](skills/desktops/README.md) | `desktop_stack_show` | read |
| [`desktop-type-secret`](skills/desktops/README.md) | `desktop_type_secret` | write |
| [`desktop-type`](skills/desktops/README.md) | `desktop_type` | write |

### ✅ [DuckDB](skills/duckdb/)

Run SQL over local files — CSV, Parquet, JSON — with no database to operate.

Needs swarmkit-runtime `>=1.199.0` · upstream `pypi mcp-server-motherduck`

| skill | tool | effects |
| --- | --- | --- |
| [`duckdb-list-columns`](skills/duckdb/README.md) | `list_columns` | read |
| [`duckdb-list-tables`](skills/duckdb/README.md) | `list_tables` | read |
| [`duckdb-query`](skills/duckdb/README.md) | `execute_query` | write |

### ❌ [Excel](skills/excel/)

Read and write .xlsx workbooks — data, formulas, formatting — with no Excel installed.

Needs swarmkit-runtime `>=1.199.0` · upstream `pypi excel-mcp-server`

| skill | tool | effects |
| --- | --- | --- |
| [`excel-apply-formula`](skills/excel/README.md) | `apply_formula` | write |
| [`excel-read-data`](skills/excel/README.md) | `read_data_from_excel` | read |
| [`excel-validate-formula`](skills/excel/README.md) | `validate_formula_syntax` | read |
| [`excel-validate-range`](skills/excel/README.md) | `validate_excel_range` | read |
| [`excel-workbook-metadata`](skills/excel/README.md) | `get_workbook_metadata` | read |
| [`excel-write-data`](skills/excel/README.md) | `write_data_to_excel` | write |

### ✅ [Fetch](skills/fetch/)

Retrieve a URL and convert it to markdown an agent can read.

Needs swarmkit-runtime `>=1.199.0` · upstream `pypi mcp-server-fetch`

| skill | tool | effects |
| --- | --- | --- |
| [`fetch-url`](skills/fetch/README.md) | `fetch` | read |

### ✅ [Filesystem](skills/filesystem/)

Read, write and search files under a directory you nominate.

Needs swarmkit-runtime `>=1.199.0` · upstream `npm @modelcontextprotocol/server-filesystem`

| skill | tool | effects |
| --- | --- | --- |
| [`fs-list-directory`](skills/filesystem/README.md) | `list_directory` | read |
| [`fs-read-file`](skills/filesystem/README.md) | `read_file` | read |
| [`fs-search-files`](skills/filesystem/README.md) | `search_files` | read |
| [`fs-write-file`](skills/filesystem/README.md) | `write_file` | write |

### ✅ [Fluree Memory](skills/fluree-memory/)

Typed memories — facts, decisions, constraints — that an agent recalls and updates in place.

Needs swarmkit-runtime `>=1.199.0` · upstream `github fluree/db (fluree CLI, `fluree mcp serve`)`

| skill | tool | effects |
| --- | --- | --- |
| [`fluree-memory-add`](skills/fluree-memory/README.md) | `memory_add` | write |
| [`fluree-memory-recall`](skills/fluree-memory/README.md) | `memory_recall` | read |
| [`fluree-memory-status`](skills/fluree-memory/README.md) | `memory_status` | read |
| [`fluree-memory-update`](skills/fluree-memory/README.md) | `memory_update` | write |

### ✅ [Git](skills/git/)

Read history, diffs and blame from a local repository.

Needs swarmkit-runtime `>=1.199.0` · upstream `pypi mcp-server-git`

| skill | tool | effects |
| --- | --- | --- |
| [`git-diff`](skills/git/README.md) | `git_diff` | read |
| [`git-log`](skills/git/README.md) | `git_log` | read |
| [`git-status`](skills/git/README.md) | `git_status` | read |

### 🔑 [Gmail](skills/gmail/)

Read Gmail threads and messages through Google's official remote MCP server, over per-user OAuth.

Needs swarmkit-runtime `>=1.261.0` · upstream `Google Workspace remote MCP — https://developers.google.com/workspace/guides/configure-mcp-servers`

| skill | tool | effects |
| --- | --- | --- |
| [`get-message`](skills/gmail/README.md) | `get_message` | read |
| [`get-thread`](skills/gmail/README.md) | `get_thread` | read |
| [`search-threads`](skills/gmail/README.md) | `search_threads` | read |

### 🔑 [Google Calendar](skills/google-calendar/)

Read Google Calendar events, list calendars, and check free/busy through Google's official remote MCP server, over per-user OAuth.

Needs swarmkit-runtime `>=1.261.0` · upstream `Google Workspace remote MCP — https://developers.google.com/workspace/calendar/api/guides/configure-mcp-server`

| skill | tool | effects |
| --- | --- | --- |
| [`get-event`](skills/google-calendar/README.md) | `get_event` | read |
| [`list-calendars`](skills/google-calendar/README.md) | `list_calendars` | read |
| [`list-events`](skills/google-calendar/README.md) | `list_events` | read |
| [`suggest-time`](skills/google-calendar/README.md) | `suggest_time` | read |

### 🔑 [Cloudflare Kitesurf](skills/kitesurf/)

Browse the web on Cloudflare's agent-first browser: open a page, read it, and act on it, with reading and acting granted separately.

Needs swarmkit-runtime `>=1.199.0` · upstream `npm chrome-devtools-mcp, connected to Cloudflare Browser Run (browser=kitesurf) — https://developers.cloudflare.com/browser-run/cdp/mcp-clients/`

| skill | tool | effects |
| --- | --- | --- |
| [`kitesurf-click`](skills/kitesurf/README.md) | `click` | write |
| [`kitesurf-fill-form`](skills/kitesurf/README.md) | `fill_form` | write |
| [`kitesurf-open`](skills/kitesurf/README.md) | `navigate_page` | write |
| [`kitesurf-read-page`](skills/kitesurf/README.md) | `take_snapshot` | read |
| [`kitesurf-screenshot`](skills/kitesurf/README.md) | `take_screenshot` | read |
| [`kitesurf-wait-for`](skills/kitesurf/README.md) | `wait_for` | read |

### ✅ [MarkItDown](skills/markitdown/)

Convert a PDF, Office document, image or web page to markdown.

Needs swarmkit-runtime `>=1.199.0` · upstream `pypi markitdown-mcp`

| skill | tool | effects |
| --- | --- | --- |
| [`convert-to-markdown`](skills/markitdown/README.md) | `convert_to_markdown` | read |

### ✅ [Memory](skills/memory/)

A knowledge graph the agent can write to and read back.

Needs swarmkit-runtime `>=1.199.0` · upstream `npm @modelcontextprotocol/server-memory`

| skill | tool | effects |
| --- | --- | --- |
| [`memory-search`](skills/memory/README.md) | `search_nodes` | read |
| [`memory-write`](skills/memory/README.md) | `create_entities` | write |

### ✅ [Playwright](skills/playwright/)

Drive a real browser: navigate, click, fill, and read the page.

Needs swarmkit-runtime `>=1.199.0` · upstream `npm @playwright/mcp`

| skill | tool | effects |
| --- | --- | --- |
| [`browser-click`](skills/playwright/README.md) | `browser_click` | write |
| [`browser-navigate`](skills/playwright/README.md) | `browser_navigate` | write |
| [`browser-snapshot`](skills/playwright/README.md) | `browser_snapshot` | read |

### ✅ [Sequential Thinking](skills/sequential-thinking/)

A structured scratchpad for multi-step reasoning.

Needs swarmkit-runtime `>=1.199.0` · upstream `npm @modelcontextprotocol/server-sequential-thinking`

| skill | tool | effects |
| --- | --- | --- |
| [`sequential-thinking`](skills/sequential-thinking/README.md) | `sequentialthinking` | read |

### ❌ [Serena](skills/serena/)

Symbol-level code operations from a language server — find definitions, references and implementations.

Needs swarmkit-runtime `>=1.199.0` · upstream `git github.com/oraios/serena`

| skill | tool | effects |
| --- | --- | --- |
| [`serena-diagnostics`](skills/serena/README.md) | `get_diagnostics_for_file` | read |
| [`serena-find-implementations`](skills/serena/README.md) | `find_implementations` | read |
| [`serena-find-references`](skills/serena/README.md) | `find_referencing_symbols` | read |
| [`serena-find-symbol`](skills/serena/README.md) | `find_symbol` | read |
| [`serena-replace-symbol-body`](skills/serena/README.md) | `replace_symbol_body` | write |
| [`serena-symbols-overview`](skills/serena/README.md) | `get_symbols_overview` | read |

### ✅ [Simple KB](skills/simple-kb/)

Search, read and add to self-hosted knowledge bases — documents, PDFs, recordings and videos — with cited answers.

Needs swarmkit-runtime `>=1.283.1` · upstream `pypi simple-kb (skb serve, MCP at /mcp)`

| skill | tool | effects |
| --- | --- | --- |
| [`simple-kb-add-file`](skills/simple-kb/README.md) | `add_file` | write |
| [`simple-kb-browse`](skills/simple-kb/README.md) | `kb_index` | read |
| [`simple-kb-build-status`](skills/simple-kb/README.md) | `build_status` | read |
| [`simple-kb-fetch`](skills/simple-kb/README.md) | `fetch` | read |
| [`simple-kb-list-files`](skills/simple-kb/README.md) | `list_files` | read |
| [`simple-kb-list`](skills/simple-kb/README.md) | `kb_list` | read |
| [`simple-kb-propose`](skills/simple-kb/README.md) | `propose` | write |
| [`simple-kb-remove-file`](skills/simple-kb/README.md) | `remove_file` | write |
| [`simple-kb-search`](skills/simple-kb/README.md) | `search` | read |

### ✅ [Time](skills/time/)

Current time and timezone conversion.

Needs swarmkit-runtime `>=1.199.0` · upstream `pypi mcp-server-time`

| skill | tool | effects |
| --- | --- | --- |
| [`convert-time`](skills/time/README.md) | `convert_time` | read |
| [`current-time`](skills/time/README.md) | `get_current_time` | read |

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). The short version: a bundle must declare `effects` for every
tool, carry a `requires_runtime` floor, and pass the liveness check — or say honestly why it cannot.

<sub>This file is generated by `scripts/build_readme.py`. Edit the bundles, not this.</sub>
