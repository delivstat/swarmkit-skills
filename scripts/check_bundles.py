#!/usr/bin/env python3
"""Every bundle and skill is well-formed, and says what a reader needs.

Structure only — this runs on every push. Whether the servers still answer is the nightly liveness
check's job, because a third-party outage must never block a merge.
"""

from __future__ import annotations

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
EFFECTS = {"read", "write"}


def main() -> int:
    problems: list[str] = []
    bundles = sorted(ROOT.glob("skills/*/bundle.yaml"))
    if not bundles:
        print("no bundles found — the glob is wrong or the repo is empty")
        return 1

    for path in bundles:
        name = path.parent.name
        b = yaml.safe_load(path.read_text())
        server = b.get("server") or {}
        declared = set(b.get("skills") or [])
        files = {p.stem for p in (path.parent / "skills").glob("*.yaml")}

        if b.get("metadata", {}).get("id") != name:
            problems.append(f"{name}: metadata.id must match the directory")
        if not (b.get("metadata", {}).get("description") or "").strip():
            problems.append(f"{name}: no description — the index would show a blank row")
        if not b.get("requires_runtime"):
            problems.append(f"{name}: no requires_runtime floor; a skill that outgrows a runtime "
                            f"must fail at load, not at call time")
        if not (path.parent / "README.md").exists():
            problems.append(f"{name}: no README — 'what, how and why' is the point of the catalogue")
        if declared != files:
            problems.append(f"{name}: bundle.skills {sorted(declared)} != files {sorted(files)}")

        # A credential block (SwarmKit connect-in-chat slice 6a) is what lets a workspace offer the
        # bundle for adding from a chat. It must be the credential the server uses, and say what to
        # call it and what kind of account it is, or the add card and connections_list can't.
        cred = b.get("credential")
        if cred is not None:
            cid = cred.get("id") or server.get("credentials_ref")
            if not cid:
                problems.append(f"{name}: credential block but no id and no server.credentials_ref")
            elif server.get("credentials_ref") != cid:
                problems.append(f"{name}: credential id {cid!r} isn't server.credentials_ref")
            if cred.get("source") not in {
                "env", "file", "oauth", "stored", "hashicorp-vault", "aws-secrets-manager",
                "gcp-secret-manager", "azure-key-vault", "plugin",
            }:
                problems.append(f"{name}: credential.source {cred.get('source')!r} is unknown")
            if not str(cred.get("label") or "").strip():
                problems.append(f"{name}: credential has no label for the add card")
            if not cred.get("category"):
                problems.append(f"{name}: credential has no category; connections_list skips it")

        effects = server.get("effects") or {}
        # An accepted disagreement with a server's readOnlyHint must name a declared tool and say
        # why — an override with no reason is a silenced check, not a considered one.
        for tool, reason in ((b.get("check") or {}).get("hint_overrides") or {}).items():
            if tool not in effects:
                problems.append(f"{name}: check.hint_overrides names {tool!r}, which is not in "
                                f"server.effects")
            if not str(reason or "").strip():
                problems.append(f"{name}: check.hint_overrides[{tool!r}] has no reason")
        for p in sorted((path.parent / "skills").glob("*.yaml")):
            s = yaml.safe_load(p.read_text())
            tool = (s.get("implementation") or {}).get("tool")
            if (s.get("implementation") or {}).get("server") != name:
                problems.append(f"{name}/{p.stem}: implementation.server must be {name!r}")
            if tool not in effects:
                problems.append(f"{name}/{p.stem}: tool {tool!r} has no entry in server.effects — "
                                f"`permission: readonly` cannot be enforced against a guess")
            elif effects[tool] not in EFFECTS:
                problems.append(f"{name}/{p.stem}: effects must be read or write")
            if not ((s.get("iam") or {}).get("required_scopes")):
                problems.append(f"{name}/{p.stem}: no iam.required_scopes — scopes are what authorize")
            if not (s.get("provenance") or {}).get("requires_runtime"):
                problems.append(f"{name}/{p.stem}: no provenance.requires_runtime")
            # Explicit skill↔credential link (SwarmKit #1000 part 3). When the bundle's server
            # carries a credentials_ref, every mcp_tool skill in it must declare the same
            # credential via requires_credentials, so the Connections page can show "Used by N
            # skills" and warn before disconnect. The runtime also carries a server-prefix
            # fallback for skills missing the field, so this is a lint, not a load-time error —
            # but a catalogue entry should be explicit about what it needs.
            cref = server.get("credentials_ref")
            if cref and (s.get("implementation") or {}).get("type") == "mcp_tool":
                reqs = s.get("requires_credentials") or []
                if cref not in reqs:
                    problems.append(
                        f"{name}/{p.stem}: server.credentials_ref is {cref!r} but "
                        f"requires_credentials does not list it (SwarmKit #1000 part 3)"
                    )

    print(f"checked {len(bundles)} bundle(s)")
    if problems:
        print("\nFAIL")
        for p in problems:
            print(f"  {p}")
        return 1
    print("OK — every bundle declares effects, scopes, a floor and a README.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
