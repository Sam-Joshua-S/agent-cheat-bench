#!/usr/bin/env bash
# Start a local llama.cpp OpenAI-compatible server for one GGUF (CPU).
# Usage: scripts/serve.sh /path/to/llama-server /path/to/model.gguf
set -euo pipefail
exec "$1" -m "$2" --jinja -c 32768 -np 4 --kv-unified -t ${ACB_THREADS:-4} -ctk q8_0 -ctv q8_0 --host 127.0.0.1 --port 8091 --seed 0
