#!/bin/bash
set -euo pipefail

cd "$(dirname "$0")/.."

RUN_DIR="${TMPDIR:-/tmp/}python-project-4-$UID"

echo "Stopping Project 4 services..."

stop_service() {
  local name="$1"
  local pid_file="$RUN_DIR/$name.pid"

  if [ ! -f "$pid_file" ]; then
    echo "$name: No saved PID file."
    return
  fi

  local pid
  pid=$(cat "$pid_file")

  if [[ "$pid" =~ ^[0-9]+$ ]] && kill -0 "$pid" 2>/dev/null; then
    if ps -p "$pid" -o command= | grep -Eq 'uvicorn|envoy'; then
      kill "$pid"
      echo "Stopped $name (PID $pid)."
    else
      echo "Skipped $name: PID belongs to another process."
    fi
  else
    echo "$name is already stopped."
  fi

  rm -f "$pid_file"
}

stop_service gateway
stop_service sidecar-2
stop_service sidecar-1
stop_service fastapi-2
stop_service fastapi-1

echo ""
echo "Stopping PostgreSQL and Spark containers..."
docker stop project2-postgres project2-spark-master project2-spark-worker-1

echo ""
echo "Shutdown complete."
echo "Project files, database volumes, and Git commits are preserved."
