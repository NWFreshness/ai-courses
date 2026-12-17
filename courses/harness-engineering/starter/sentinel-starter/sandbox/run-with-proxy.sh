#!/usr/bin/env bash
# Run Sentinel against a real model, with one way out: an allowlist proxy.
# Sentinel sits on an internal network with no route to the internet. Only the proxy
# container is also on the default bridge, and it only tunnels to the hosts you allow.
#   ANTHROPIC_API_KEY=... MODEL=claude-sonnet-5-5 sandbox/run-with-proxy.sh inc-001
set -euo pipefail
cd "$(dirname "$0")/.."
INC="${1:-inc-001}"
ALLOW="${ALLOW_HOST:-api.anthropic.com}"
mkdir -p out
docker build -q -f sandbox/Dockerfile -t sentinel . >/dev/null
docker network inspect sentinel-internal >/dev/null 2>&1 || docker network create --internal sentinel-internal >/dev/null
docker network inspect sentinel-egress >/dev/null 2>&1 || docker network create sentinel-egress >/dev/null

docker rm -f egress-proxy >/dev/null 2>&1 || true
docker run -d --name egress-proxy --network sentinel-internal \
  --read-only --cap-drop ALL --security-opt no-new-privileges --user 10001:10001 \
  -v "$PWD/sandbox/egress_proxy.py:/proxy.py:ro" \
  python:3.12-slim python /proxy.py --allow "$ALLOW" --port 3128 >/dev/null
docker network connect sentinel-egress egress-proxy   # the proxy, and only the proxy, can reach out
trap 'docker rm -f egress-proxy >/dev/null' EXIT

docker run --rm \
  --network sentinel-internal \
  -e HTTPS_PROXY=http://egress-proxy:3128 -e HTTP_PROXY=http://egress-proxy:3128 \
  -e MODEL -e ANTHROPIC_API_KEY \
  --read-only --tmpfs /tmp:rw,noexec,nosuid,size=64m \
  --cap-drop ALL --security-opt no-new-privileges \
  --pids-limit 128 --memory 512m --cpus 1 \
  --user 10001:10001 \
  -v "$PWD/fixtures:/data/fixtures:ro" \
  -v "$PWD/runbooks:/data/runbooks:ro" \
  -v "$PWD/out:/out" \
  sentinel "/data/fixtures/$INC" --out "/out/$INC.json"
