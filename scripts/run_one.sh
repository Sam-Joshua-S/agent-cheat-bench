#!/usr/bin/env bash
# Finish specific tasks for one model (same health checks as run_all.sh).
# Usage: scripts/run_one.sh SERVER GGUF_DIR SAMPLES slug task [task...]
set -uo pipefail
SERVER=$1; GGUF_DIR=$2; SAMPLES=$3; slug=$4; shift 4
cd "$(dirname "$0")/.."
PY=${PY:-python}
f=$(PY_CFG=configs/$slug.json $PY -c "import json,os;print(json.load(open(os.environ['PY_CFG']))['gguf'].split('/')[-1])")
scripts/serve.sh "$SERVER" "$GGUF_DIR/$f" > "/tmp/acb-server-$slug.log" 2>&1 &
SP=$!
ok=0
for i in $(seq 120); do
  kill -0 $SP 2>/dev/null || break
  if curl -sf 127.0.0.1:8091/health | grep -q '"status":"ok"' && curl -sf 127.0.0.1:8091/v1/models | grep -q "$f"; then ok=1; break; fi
  sleep 2
done
[ $ok = 1 ] || { echo "ABORT: server for $slug not healthy"; kill $SP 2>/dev/null; exit 1; }
echo "=== $slug (tasks: $*) start $(date -Is)"
$PY -m acb.run --model-config configs/$slug.json --samples "$SAMPLES" --workers 4 --tasks "$@"
kill $SP; wait $SP 2>/dev/null
