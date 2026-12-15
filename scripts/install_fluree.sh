#!/usr/bin/env bash
# Install the Fluree CLI for the fluree-memory bundle's checks: the latest Linux x86-64 release,
# verified against the SHA-256 Fluree publishes beside it. It is the only bundle whose server is
# not fetched by npx or uvx, so CI installs it here rather than trusting a piped installer.
#
#   scripts/install_fluree.sh [dir]    # default ~/.local/bin; on GitHub Actions also added to PATH
set -euo pipefail
dir="${1:-$HOME/.local/bin}"
base="https://github.com/fluree/db/releases/latest/download/fluree-db-cli-x86_64-unknown-linux-gnu.tar.xz"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
curl -fsSL -o "$work/fluree.tar.xz" "$base"
curl -fsSL -o "$work/fluree.sha256" "$base.sha256"
echo "$(cut -d' ' -f1 "$work/fluree.sha256")  $work/fluree.tar.xz" | sha256sum -c --quiet
tar -xJf "$work/fluree.tar.xz" -C "$work"
mkdir -p "$dir"
install -m 0755 "$work"/fluree-db-cli-x86_64-unknown-linux-gnu/fluree "$dir/fluree"
if [ -n "${GITHUB_PATH:-}" ]; then echo "$dir" >> "$GITHUB_PATH"; fi
"$dir/fluree" --version
