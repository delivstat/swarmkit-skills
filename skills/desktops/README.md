# Disposable desktops

An agent creates a sandboxed Linux desktop, operates it through screenshots, clicks and typing, and
destroys it. Use it for work that needs a GUI: an app with no API, a form, or checking what
something looks like on screen.

The server is `swarmkit desktop-server`, which ships with the runtime. Each desktop is a container
built from a **profile** in your `workspace.yaml`. The agent picks a profile by id; it never chooses
an image, a mount or a network rule. The full guide, with a video of an agent operating a desktop,
is [Disposable desktops](https://github.com/delivstat/swarmkit/blob/main/docs/site/guides/disposable-desktops.md).

## Before you add it

- **Docker or podman is required** on the machine that runs the workspace
  (`SWARMKIT_DESKTOP_RUNTIME` picks one). A profile's first desktop builds its image locally, which
  takes a few minutes. After that a desktop starts in about 3 seconds.
- **Declare at least one profile** under `desktops:` in `workspace.yaml`. Without a workspace file
  the server doesn't start.
- **Desktops are disposable by design.** One ends at its profile's time limit, when its run ends, or
  when it's destroyed, even if no SwarmKit process is left to end it.
- **Network is off by default.** `network: allowlist` opens named hosts through a proxy, and
  `network: host` gives the desktop the host's network, VPN included. Creating either waits for a
  person's approval unless the profile says otherwise.
- **A desktop can come up with the services it needs**, from a compose file the profile references
  (`stack:` / `stacks:`), or one the agent proposes where the profile allows it (`agent_stacks:`).
  Creating a desktop from an agent's stack always waits for a person, who sees every file. Recipes:
  [Desktop stacks](https://github.com/delivstat/swarmkit/blob/main/docs/site/guides/desktop-stacks.md);
  every field and rule:
  [desktops reference](https://github.com/delivstat/swarmkit/blob/main/docs/site/reference/desktops.md).

## Add it

```yaml
# workspace.yaml
desktops:
  profiles:
    - id: editor
      description: The Mousepad text editor. No network.
      image: { packages: [mousepad] }
      start: [[mousepad]]
      approve: [key]          # these actions wait for a person on this profile's desktops

mcp_servers:
- id: desktops
  transport: stdio
  command:
  - swarmkit
  - desktop-server
  - --workspace
  - ${SWARMKIT_DESKTOPS_WORKSPACE}   # the workspace root; "." works when serving from it
  permission: cautious
  effects:
    desktop_profiles: read
    desktop_list: read
    desktop_screenshot: read
    desktop_approval: read
    desktop_stack_show: read
    desktop_create: write
    desktop_click: write
    desktop_type: write
    desktop_key: write
    desktop_scroll: write
    desktop_destroy: write
    desktop_rejected: write
    desktop_end_run: write
    desktop_stack_propose: write
```

```yaml
# a topology or archetype
skills:
  - pack:desktops         # the read skills: profiles, list, screenshot, stack-show
  - desktop-create
  - desktop-click
  - desktop-type
  - desktop-key
  - desktop-destroy
  - desktop-stack-propose # only where the profile has agent_stacks:
```

`pack:desktops` carries the read skills only, so an agent that should only look gets them alone.
Every action that changes a desktop is named where you want it.

`desktop_approval`, `desktop_rejected` and `desktop_end_run` are for the runtime, not agents: it uses
them to ask a profile which actions need a person, to apply `on_reject`, and to end a run's desktops.
They have no skills here, but keep them in `effects`.

Needs swarmkit-runtime **>=1.293.0** (1.276.0 for the core tools, 1.280.0 for the two stack skills, 1.293.0 for `desktop-type-secret`). Upstream:
[swarmkit-runtime](https://pypi.org/project/swarmkit-runtime/) (`swarmkit desktop-server`).

## Skills

### `desktop-profiles`

| | |
| --- | --- |
| tool | `desktop_profiles` |
| category | capability |
| effects | **read** |

**What it does.** Lists the profiles the workspace allows, each with its screen, network and time
limit.

**Why you would want it.** The agent has to pick a profile to create a desktop; this is how it knows
which exist.

**When to grant it.** With `desktop-create`, always.

### `desktop-list`

| | |
| --- | --- |
| tool | `desktop_list` |
| category | capability |
| effects | **read** |

**What it does.** Lists the desktops this server is running, with their profiles and time left.

**Why you would want it.** An agent that lost track of a desktop's id, or is resuming after a person
answered, can find it again.

**When to grant it.** With `desktop-create`.

### `desktop-screenshot`

| | |
| --- | --- |
| tool | `desktop_screenshot` |
| category | capability |
| effects | **read** |

**What it does.** Takes a screenshot of a desktop. Click coordinates are pixels from its top-left
corner.

**Why you would want it.** Every action already returns a screenshot, but an agent waiting for
something to load needs to look again without acting.

**When to grant it.** Always, with any action. On its own, it's how an agent watches a desktop
without being able to change it.

### `desktop-create`

| | |
| --- | --- |
| tool | `desktop_create` |
| category | capability |
| effects | **write** |

**What it does.** Starts a desktop from a profile and returns its id and a first screenshot. Its
optional `stack` names a compose file the profile lists, or an agent stack reference from
`desktop-stack-propose`; with a stack, the result also says what the stack runs.

**Why you would want it.** It's the only way in. The profile decides everything about the desktop;
the agent only names it.

**When to grant it.** When the agent should work in a desktop. The workspace's `max_concurrent`
caps how many run at once.

### `desktop-click`

| | |
| --- | --- |
| tool | `desktop_click` |
| category | capability |
| effects | **write** |

**What it does.** Clicks at a point (left, middle or right, single or double) and returns a
screenshot.

**Why you would want it.** Most GUI work is clicking: menus, fields, buttons.

**When to grant it.** With `desktop-create`. A click can confirm a dialog or submit a form, so it
counts as a write. Put `click` in a profile's `approve:` list where that matters.

### `desktop-type`

| | |
| --- | --- |
| tool | `desktop_type` |
| category | capability |
| effects | **write** |

**What it does.** Types text into whatever has focus. Click a field first.

**Why you would want it.** Filling forms and writing into apps.

**When to grant it.** With `desktop-create`. Typed text is logged like any skill input, so add
`audit: { log_inputs: full, redact: ["$.text"] }` to the skill where it may carry personal data.

### `desktop-key`

| | |
| --- | --- |
| tool | `desktop_key` |
| category | capability |
| effects | **write** |

**What it does.** Presses a key or combination (`Return`, `Tab`, `ctrl+s`, `alt+F4`), or several in
turn.

**Why you would want it.** Shortcuts are often the most reliable way to drive an app.

**When to grant it.** With `desktop-create`. A stray Enter confirms whatever dialog is open, so it
counts as a write; `approve: [key]` on a profile makes each press wait for a person.

### `desktop-scroll`

| | |
| --- | --- |
| tool | `desktop_scroll` |
| category | capability |
| effects | **write** |

**What it does.** Scrolls at a point and returns a screenshot.

**Why you would want it.** Long pages and lists don't fit on one screen.

**When to grant it.** With `desktop-create`, for apps with content longer than the screen.

### `desktop-destroy`

| | |
| --- | --- |
| tool | `desktop_destroy` |
| category | capability |
| effects | **write** |

**What it does.** Destroys a desktop and everything in it.

**Why you would want it.** Freeing a desktop as soon as the work is done keeps the workspace under
its `max_concurrent` limit. Desktops also end at their time limit and with their run.

**When to grant it.** With `desktop-create`, always.

### `desktop-stack-propose`

| | |
| --- | --- |
| tool | `desktop_stack_propose` |
| category | capability |
| effects | **write** |

**What it does.** Takes a compose file and the files it needs, checks them against the profile's
`agent_stacks:` rules, stores them by content and returns a reference like
`agent:orders-lab@f815db98362cb299`. Nothing starts.

**Why you would want it.** For tasks where the agent should build what it needs: a database seeded
for this test, a mock of an API, a small app. Pass the reference to `desktop-create`; a person
approves it after reading every file, and the desktop runs exactly that content.

**When to grant it.** Only where a profile has `agent_stacks:`. A refusal lists every reason
(`privileged`, an unpinned image, a mount outside the stack…), so put the short rules in the agent's
prompt; the [desktop stacks guide](https://github.com/delivstat/swarmkit/blob/main/docs/site/guides/desktop-stacks.md)
has the text.

### `desktop-stack-show`

| | |
| --- | --- |
| tool | `desktop_stack_show` |
| category | capability |
| effects | **read** |

**What it does.** Shows a proposed stack in full: its hash, what it asks for, and every file.

**Why you would want it.** An agent can check what it proposed before creating a desktop from it,
and a reviewing agent can read a stack without being able to start it.

**When to grant it.** With `desktop-stack-propose`. It's a read, so `pack:desktops` carries it.

### `desktop-type-secret`

| | |
| --- | --- |
| tool | `desktop_type_secret` |
| category | capability |
| effects | **write** |

**What it does.** Types a saved credential's value, usually a password, into whatever has focus on a
desktop. Only credentials the profile lists under `secrets:`. The runtime hands the value to the
server at call time; the agent, the chat and the audit log see only the credential's name.

**Why you would want it.** For a site with only a sign-in page and no API. If nobody has stored the
password yet, the chat asks for it once; a person approves every time it's typed, with the page on
screen.

**When to grant it.** Only with a profile that lists the credential in `secrets:`, and only to an
agent that signs in to sites. Leave it out of `pack:desktops` defaults; it's a write. See
[Typing a password](https://github.com/delivstat/swarmkit/blob/main/docs/site/reference/desktops.md#typing-a-password).
