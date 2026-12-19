#!/bin/bash
set -euo pipefail

cd "$(dirname "$0")/.."
ROOT="$PWD"
RUN_DIR="${TMPDIR:-/tmp/}python-project-4-$UID"
mkdir -p "$RUN_DIR"

if [ ! -f .env ]; then
  echo "ERROR: Local .env file is missing."
  exit 1
fi

if [ ! -x venv/bin/python ]; then
  echo "ERROR: Python virtual environment is missing."
  exit 1
fi

set -a
source .env
set +a

if [ -z "${POSTGRES_PASSWORD:-}" ]; then
  echo "ERROR: POSTGRES_PASSWORD is not configured."
  exit 1
fi

echo "Starting PostgreSQL and Spark containers..."
docker start project2-postgres project2-spark-master project2-spark-worker-1
sleep 10

start_service() {
  local name="$1"
  shift

  if [ -f "$RUN_DIR/$name.pid" ] &&
     kill -0 "$(cat "$RUN_DIR/$name.pid")" 2>/dev/null; then
    echo "$name is already running."
    return
  fi

  nohup "$@" > "$RUN_DIR/$name.log" 2>&1 < /dev/null &
  echo $! > "$RUN_DIR/$name.pid"
  echo "Started $name (PID $!)."
}

echo "Starting FastAPI instances..."
cd "$ROOT/service"

start_service fastapi-1 env BACKEND_INSTANCE=instance-1 \
  "$ROOT/venv/bin/python" -m uvicorn app.main:app \
  --host 127.0.0.1 --port 8000

start_service fastapi-2 env BACKEND_INSTANCE=instance-2 \
  "$ROOT/venv/bin/python" -m uvicorn app.main:app \
  --host 127.0.0.1 --port 8001

cd "$ROOT"

echo "Starting Envoy sidecars and gateway..."
start_service sidecar-1 envoy -c envoy/sidecar-1.yaml
start_service sidecar-2 envoy -c envoy/sidecar-2.yaml
start_service gateway envoy -c envoy/gateway.yaml

echo ""
echo "Startup commands issued for all services."
echo "Logs and PID files: $RUN_DIR"
echo "Check gateway health with:"
echo "curl -i http://127.0.0.1:10000/health"
echo ""
echo "Allow time for Spark and health checks to initialize."
