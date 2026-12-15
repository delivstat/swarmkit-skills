# Fluree Memory

Typed memories (facts, decisions, constraints) that an agent recalls and updates in place.

Where the [`memory`](../memory/README.md) bundle grows a graph of entities and observations, this one
keeps short insights, each with a kind, tags, file references and a rationale. A corrected memory
replaces the old one under the same ID instead of sitting beside it. The store is a plain Turtle
file, `.fluree-memory/repo.ttl`, that you can read and commit.

## Before you add it

- **Install the `fluree` CLI.** Use `brew install fluree/tap/fluree`, or a binary from
  [the releases](https://github.com/fluree/db/releases); `scripts/install_fluree.sh` does the Linux
  x86-64 one with its checksum. It isn't on npm or PyPI.
- **Linux needs glibc 2.39 or newer:** Ubuntu 24.04, Debian 13, or later. Older systems fail at start
  with ``GLIBC_2.39' not found``. There are builds for macOS 14+ and Windows too.
- **The licence is BUSL 1.1.** It's free to use and to embed, but not to offer to third parties as a
  hosted database service. Each version becomes Apache 2.0 four years after its release.
- **The server runs `fluree init` in the directory before serving.** Without it, `memory_add`
  answers "Stored memory" but keeps nothing once the process ends. Running it every time is safe:
  existing memories survive it.

## Add it

```yaml
# workspace.yaml
mcp_servers:
- id: fluree-memory
  transport: stdio
  command:
  - sh
  - -c
  - cd "$0" && fluree init >/dev/null && exec fluree mcp serve
  - ${SWARMKIT_FLUREE_MEMORY_DIR}   # where memories live: the workspace, or a repo to commit them in
  permission: cautious
  effects:
    memory_status: read
    memory_recall: read
    memory_audit: read
    memory_add: write
    memory_update: write
    memory_forget: write
    kg_query: write
```

```yaml
# a topology or archetype
skills:
  - pack:fluree-memory    # every read skill below
```

`pack:fluree-memory` carries the read skills only. Writes are never in a pack, so name
`fluree-memory-add` and `fluree-memory-update` where you want them. Adding a read skill to this
bundle reaches everyone who holds the pack; adding a write reaches nobody until they name it.

Needs swarmkit-runtime **>=1.199.0**. Upstream: [fluree/db](https://github.com/fluree/db).

## Skills

### `fluree-memory-status`

| | |
| --- | --- |
| tool | `memory_status` |
| category | capability |
| effects | **read** |

**What it does.** Counts the memories and previews the newest.

**Why you would want it.** Recall is keyword search: a query in words the store doesn't use finds
nothing. One look at what's there makes the first search a good one.

**When to grant it.** With `fluree-memory-recall`, always.

### `fluree-memory-recall`

| | |
| --- | --- |
| tool | `memory_recall` |
| category | capability |
| effects | **read** |

**What it does.** Ranked keyword (BM25) search over memories, filtered by kind (`fact`, `decision`,
`constraint`) or tag if you like.

**Why you would want it.** An agent that recalls the decisions already made, and why, stops reopening
them each run.

**When to grant it.** To any agent that should know what the team has settled.

### `fluree-memory-add`

| | |
| --- | --- |
| tool | `memory_add` |
| category | capability |
| effects | **write** |

**What it does.** Stores one memory: a kind, one to three sentences (at most 750 characters), at
least one tag, and optionally file references and a rationale.

**Why you would want it.** It's how what one run learned reaches the next.

**When to grant it.** Where something reviews what goes in: a curator agent, or a gate. What an
agent stores, later agents act on.

### `fluree-memory-update`

| | |
| --- | --- |
| tool | `memory_update` |
| category | capability |
| effects | **write** |

**What it does.** Changes the fields you pass on an existing memory and keeps its ID. An update
that changes nothing still stamps the time, which records "checked, still true".

**Why you would want it.** Memory that only grows ends up holding the old answer beside the new one.
Updating in place keeps one current answer per memory.

**When to grant it.** With `fluree-memory-add`, to the same agent.

## Left out on purpose

- **`memory_forget`:** permanent deletion. Leave that to a person; it's one paste away if you want it.
- **`memory_audit`:** reviews memories against a git branch before merging. It's useful to a coding
  agent in a repository, not to a swarm in general.
- **`kg_query`:** raw SPARQL. Agents misuse it more often than `memory_recall`. Fluree refuses
  updates through it today with "not yet supported", so its effect is declared `write` to fail
  closed if that changes.
- **The docs tools** (`docs_search`, `docs_get`, `docs_tree`, `docs_examples`): they search
  Fluree's own documentation and appear only with `--toolsets docs`.

**About the effects map:** Fluree publishes no `readOnlyHint` for any tool, so the effects above rest
on each tool's description and on calling it. They weren't checked against an opinion from upstream.
