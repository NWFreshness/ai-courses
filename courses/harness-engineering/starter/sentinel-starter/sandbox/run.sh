#!/usr/bin/env bash
# Run Sentinel with no network at all. Only the stub works this way, which is the point:
# nothing the model reads can make it send data anywhere.
#   sandbox/run.sh inc-001                 # replays demo/inc-001.json
set -euo pipefail
cd "$(dirname "$0")/.."
INC="${1:-inc-001}"
mkdir -p out
docker build -q -f sandbox/Dockerfile -t sentinel . >/dev/null
docker run --rm \
  --network none \
  --read-only --tmpfs /tmp:rw,noexec,nosuid,size=64m \
  --cap-drop ALL --security-opt no-new-privileges \
  --pids-limit 128 --memory 512m --cpus 1 \
  --user 10001:10001 \
  -v "$PWD/fixtures:/data/fixtures:ro" \
  -v "$PWD/runbooks:/data/runbooks:ro" \
  -v "$PWD/demo:/data/demo:ro" \
  -v "$PWD/out:/out" \
  sentinel "/data/fixtures/$INC" --stub "/data/demo/$INC.json" --out "/out/$INC.json"
