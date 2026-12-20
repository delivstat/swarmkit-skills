# Adding a bundle

A bundle is one MCP server plus the skills that use it. The value is not the list — it is that
somebody already worked out the config, the tier, the effects and the scopes, and that a machine
re-checks it nightly.

## Shape

```
skills/<id>/
├── bundle.yaml        the mcp_servers block, the skill ids, the runtime floor
├── README.md          what each skill does, why you would want it, when to grant it
└── skills/*.yaml      one SwarmKit skill per tool you are exposing
```

## The rules, and why each exists

**Declare `effects` for every tool.** Nothing about a binary reveals whether it writes — `curl`
POSTs, `jq` and `sed` both take `-i`. Undeclared means `write`, so an unclassified tool fails closed
and `permission: readonly` is enforceable against a fact rather than a guess about the tool's name.

**Carry a `requires_runtime` floor.** A skill is portable data that outlives the runtime that
installed it. Without a floor it resolves cleanly into an older workspace and fails much later with
an error naming nothing.

**Give every skill `iam.required_scopes`.** Scopes are what authorize; the permission tier only
decides whether governance is consulted at all.

**Write the README for someone who has not decided yet.** Three questions per skill: what it does,
why you would want it, when to grant it. "Wraps the X API" answers none of them.

**Do not expose every tool a server has.** GitHub's exposes fifty-one. A bundle with fifty-one
skills is not useful to an agent — picking the six that matter is the work.

**When your `effects` disagree with the server's own `readOnlyHint`, say why.** The contract check
compares the two, and a disagreement fails. That's the only check that can catch a declaration
that is simply wrong. When the disagreement is considered, record it with its reason:

```yaml
check:
  hint_overrides:
    sequentialthinking: >-
      Upstream marks it not read-only because each call appends to the server's own
      in-memory history. Nothing outside the server changes.
```

`effects: write` means the tool changes something outside the call. A tool that only changes the
server's own scratch state, or that can also save a file to the OS temp folder, is still `read`.
An override with no reason, or naming a tool that isn't in `effects`, fails the structure check.

## Before opening a PR

```bash
python3 scripts/check_bundles.py       # structure, effects, scopes, floors
python3 scripts/check_liveness.py <id> # does the server actually answer?
python3 scripts/build_readme.py        # regenerate the index; never hand-edit README.md
```

If your server needs a credential, say so — add `credentials_ref` and it will report as
`unverifiable` rather than passing silently. If a person should be able to add it from a chat
(SwarmKit's `connections.addable`), also give the bundle a `credential:` block: the workspace
`credentials:` entry it needs (`source`, `identity`, `label`, `category`, `config`), for the
server's `credentials_ref`. That is an honest state, not a lesser one. A green tick
meaning *we did not look* is worth less than no tick.

If it needs a fixture to answer at all, declare it:

```yaml
check:
  env: { SWARMKIT_GIT_REPO: "." }
  note: needs a path to a real git repository
```

## When a bundle breaks

The nightly check marks it `broken`, records why, and files an issue — it does not quietly remove
the entry. Someone who already copied a broken bundle learns nothing from its disappearance.

The issue is the interface to whoever fixes it, and "whoever" can be a swarm: a broken bundle is a
well-specified task with a machine-checkable acceptance test, which is `scripts/check_liveness.py`
passing.

## What gets turned down, and why

Two questions look like one and are not: **does the server answer** and **should you adopt it**. The
liveness check only answers the first, so the second stays a curation judgement.

| turned down | it answered | why not, anyway |
| --- | --- | --- |
| `@modelcontextprotocol/server-puppeteer` | yes — 7 tools | deprecated on npm: *"Package no longer supported."* It would have earned a ✅ on day one and rotted with nobody watching. Playwright and Chrome DevTools cover the same ground and are both maintained. |
| `mcp-server-sqlite` | no | `AttributeError: 'Server' object has no attribute 'list_resources'` — written against an MCP SDK API that no longer exists. Use the DuckDB bundle, which reads SQLite files too. |
| `@modelcontextprotocol/server-everything` | yes — 13 tools | it is the protocol's *test* server: `echo`, `get-sum`, `get-tiny-image`. Useful as a fixture for our own checks, not as a capability to grant an agent. |

So: **a deprecation notice is grounds for refusal even when the server works**, and a catalogue entry
has to be something you would actually grant an agent. If you are proposing a server that overlaps
one already here, say what it does that the existing one cannot — that is the test Chrome DevTools
had to pass next to Playwright, and it is why its skills are traces and console messages rather than
another way to click a button.

## Proving a bundle, not just listing it

`scripts/check_contract.py` runs per push and asks SwarmKit itself, in three steps. Run it before
opening a PR:

```bash
pip install "swarmkit-runtime>=1.205.0" pyyaml jsonschema
python3 scripts/check_contract.py [bundle]
```

**Declare how your bundle proves itself.** One read call, in `bundle.yaml`:

```yaml
check:
  env: { SWARMKIT_GIT_REPO: "." }        # "." resolves to the checkout
  invoke:
    tool: git_status
    args: { repo_path: "." }             # ${ROOT} also expands to the checkout
    expect: "branch"                     # optional substring the response must contain
```

Pick something read-only, deterministic, and free of credentials. A bundle with no `check.invoke`
is honestly weaker-tested — the summary counts it separately rather than implying otherwise — and
that is the right answer for a browser or a language server, which liveness already proves starts.

**Why bother, when liveness passes?** Because *exists* and *works* are different claims. The first
run of this check found `execute_query` had been renamed to take `sql` rather than `query`: the tool
was present, the bundle was wrong, and every check in the repo was green.

**The `readOnlyHint` cross-check is the one that catches a lie.** Every other check compares a
bundle against itself, so declaring `write_file: read` passes all of them — the governance gate's
job is to believe the declaration. Most servers publish a `readOnlyHint` per tool, and that is the
only independent opinion available, so a disagreement fails. If your server publishes no hints, say
so in the PR: that bundle's effects map rests on your reading of the docs and nothing else.
