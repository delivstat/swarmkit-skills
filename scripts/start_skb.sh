#!/usr/bin/env bash
# Start a local simple-kb for the simple-kb bundle's checks: a base built from fixtures/simple-kb,
# served on loopback with no token (skb serve's local default). Prints the URL; on GitHub Actions
# it also sets SKB_URL for later steps.
#
#   scripts/start_skb.sh [port]     # default 8765; stop it with: kill "$(cat "$SKB_HOME/serve.pid")"
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
port="${1:-8765}"
export SKB_HOME="${SKB_HOME:-$(mktemp -d)}"
skb() { uvx --quiet --from "simple-kb[serve]>=0.6.0" skb "$@"; }
skb create fixtures "$root/fixtures/simple-kb" >/dev/null
nohup uvx --quiet --from "simple-kb[serve]>=0.6.0" skb serve --port "$port" >"$SKB_HOME/serve.log" 2>&1 &
echo $! >"$SKB_HOME/serve.pid"
url="http://127.0.0.1:$port"
for _ in $(seq 1 60); do
  if curl -fs -o /dev/null "$url/v1/bases"; then
    [ -n "${GITHUB_ENV:-}" ] && echo "SKB_URL=$url" >>"$GITHUB_ENV"
    echo "$url"
    exit 0
  fi
  sleep 1
done
echo "skb serve did not start on $url" >&2
cat "$SKB_HOME/serve.log" >&2
exit 1
