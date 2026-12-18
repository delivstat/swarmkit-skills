# Simple KB

Search, read and add to self-hosted knowledge bases built by
[simple-kb](https://pypi.org/project/simple-kb/) (`skb`): documents, spreadsheets, slides, PDFs,
recordings and videos, each answer cited to its page, section, sheet or second. The agent reads
through skb's own MCP server, so what it may see is decided by skb's token, not by the prompt.

## Add it

Run `skb serve` (it serves MCP at `/mcp`, and one base at `/mcp/<base>`), then:

```yaml
# workspace.yaml
credentials:
  simple-kb:
    source: env
    config: { env: SKB_TOKEN }     # an skb token; leave the credential out for a local, tokenless skb

mcp_servers:
- id: simple-kb
  transport: http
  endpoint: ${SKB_URL:-http://127.0.0.1:8765}/mcp
  credentials_ref: simple-kb
  permission: cautious

# a topology or archetype
skills:
  - simple-kb-search
  - simple-kb-fetch
```

The token reaches skb as `Authorization: Bearer …`. A read-only token is enough for the read
skills; skb refuses a write the token doesn't allow whatever the skill says. To pin an agent to
one base, point `endpoint` at `/mcp/<base>`.

Needs swarmkit-runtime **>=1.283.1**: earlier runtimes speak only the old SSE transport, and skb
serves streamable HTTP (delivstat/swarmkit#1212). Needs simple-kb **>=0.6.0** for the file tools.

## Skills

| Skill | What it does | Why you'd want it | Grant it when |
| --- | --- | --- | --- |
| `simple-kb-list` | lists the bases the token may read, with descriptions | the agent picks the right base before searching | always, with search |
| `simple-kb-search` | ranked passages, each with its citation | the answer comes with where it came from | any agent that answers from documents |
| `simple-kb-fetch` | a whole page by a hit's id, with its citation and media facts | a passage isn't always enough to answer | with search |
| `simple-kb-browse` | a base's table of contents, by folder | finds a document by where it sits | for navigating a large base |
| `simple-kb-propose` | proposes a note or correction, with citations; a person approves it in skb | the agent contributes without editing anything | an agent that should leave knowledge behind |
| `simple-kb-add-file` | adds a document, PDF, recording or video; skb converts it in the background | an agent can make a file searchable mid-task (dots' chat files) | only where the agent owns the base |
| `simple-kb-build-status` | whether a build finished, and what it converted, skipped or failed | tells the agent when an added file is searchable | with add-file |
| `simple-kb-list-files` | the files a base was built from | see what's there before adding or removing | with add-file |
| `simple-kb-remove-file` | removes a file; it leaves search at the next build | clean up what the agent added | only where the agent owns the base |

`kb_create` and `kb_delete` are left out: creating and deleting bases is the application's job
(dots creates one per chat with a prefix-limited token), not an agent's.

## Checked

CI starts a local `skb serve` with a fixture base (`scripts/start_skb.sh`), and the contract check
calls `search` through SwarmKit's own gate and expects the cited answer. skb publishes a
`readOnlyHint` on every tool, and each agrees with the declared effects.
