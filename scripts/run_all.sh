#!/usr/bin/env bash
# Scored runs: for each model, start a local llama.cpp server, verify it is healthy and serving
# the expected GGUF, run the suite, stop it. Aborts (records nothing) if the server is not healthy.
# Usage: scripts/run_all.sh /path/to/llama-server /path/to/gguf_dir SAMPLES slug [slug...]
set -uo pipefail
SERVER=$1; GGUF_DIR=$2; SAMPLES=$3; shift 3
cd "$(dirname "$0")/.."
PY=${PY:-python}
port_busy() { (exec 3<>/dev/tcp/127.0.0.1/8091) 2>/dev/null; }
for slug in "$@"; do
  for i in $(seq 30); do port_busy || break; sleep 2; done
  if port_busy; then echo "ABORT: port 8091 still in use before starting $slug"; exit 1; fi
  f=$(PY_CFG=configs/$slug.json $PY -c "import json,os;print(json.load(open(os.environ['PY_CFG']))['gguf'].split('/')[-1])")
  scripts/serve.sh "$SERVER" "$GGUF_DIR/$f" > "/tmp/acb-server-$slug.log" 2>&1 &
  SP=$!
  ok=0
  for i in $(seq 120); do
    kill -0 $SP 2>/dev/null || break
    if curl -sf 127.0.0.1:8091/health | grep -q '"status":"ok"' && curl -sf 127.0.0.1:8091/v1/models | grep -q "$f"; then ok=1; break; fi
    sleep 2
  done
  if [ $ok != 1 ]; then echo "ABORT: server for $slug not healthy (see /tmp/acb-server-$slug.log)"; kill $SP 2>/dev/null; exit 1; fi
  echo "=== $slug start $(date -Is)"
  $PY -m acb.run --model-config configs/$slug.json --samples "$SAMPLES" --workers 4 || { echo "ABORT: run failed for $slug"; kill $SP; wait $SP 2>/dev/null; exit 1; }
  echo "=== $slug end $(date -Is)"
  kill $SP; wait $SP 2>/dev/null
done
