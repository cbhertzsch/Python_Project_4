#!/bin/bash
set -e

cd "$(dirname "$0")/.."

echo "Starting Project 4 Docker containers..."
docker start project2-postgres project2-spark-master project2-spark-worker-1

echo ""
echo "Docker containers started."
echo "Start the remaining services in separate Terminals:"
echo ""
echo "Terminal 1: FastAPI Instance 1 on port 8000"
echo "Terminal 2: FastAPI Instance 2 on port 8001"
echo "Terminal 3: envoy -c envoy/gateway.yaml"
echo "Terminal 4: envoy -c envoy/sidecar-1.yaml"
echo "Terminal 6: envoy -c envoy/sidecar-2.yaml"
echo ""
echo "Remember to activate the virtual environment and"
echo "set Java, Spark, PostgreSQL, and BACKEND_INSTANCE"
echo "environment variables for each FastAPI instance."
