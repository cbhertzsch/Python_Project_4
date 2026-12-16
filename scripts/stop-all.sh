#!/bin/bash
set -e

cd "$(dirname "$0")/.."

echo "Project 4 shutdown"
echo ""
echo "First, press Control+C in these Terminal windows:"
echo "Terminal 1: FastAPI Instance 1 (8000)"
echo "Terminal 2: FastAPI Instance 2 (8001)"
echo "Terminal 3: Envoy Gateway (10000)"
echo "Terminal 4: Sidecar 1 (15001)"
echo "Terminal 6: Sidecar 2 (15002)"
echo ""
read -r -p "Have you stopped those five services? (y/N): " answer

if [[ "$answer" != "y" && "$answer" != "Y" ]]; then
    echo "Shutdown cancelled. Docker containers were left running."
    exit 0
fi

echo "Stopping Docker containers..."
docker stop project2-postgres project2-spark-master project2-spark-worker-1

echo ""
echo "Docker containers stopped. Your project files and Git commits are safe."
