# Python Project 4: Envoy API Gateway and Sidecar

## Project Overview

For Project 4, I am building a Python REST API that connects to my existing PostgreSQL database and Apache Spark cluster from Project 2.

The main goal is to use Envoy Proxy as an API gateway and sidecar to manage requests between the client and backend application.

## Tools Used

- Python and FastAPI
- PostgreSQL 16
- Apache Spark 3.5
- Envoy Proxy
- Docker
- Git and GitHub

## Project Structure

- `service/` — Python API code
- `envoy/` — API gateway and sidecar configurations
- `scripts/` — Startup and shutdown scripts
- `tests/` — API testing
- `load/` — Performance testing results
- `evidence/` — Logs and testing evidence
- `docs/` — Project report and documentation

## Project Status

The FastAPI backend, PostgreSQL connection, Spark integration,
Envoy gateway, and two sidecars have been implemented and tested.

The project includes retries, circuit breakers, local rate limiting,
load balancing, health checks, and automated API tests.

## Prerequisites

- Python 3.10 or later
- Java 17
- Docker Desktop
- Envoy Proxy
- PostgreSQL and Apache Spark containers
- Git

## Starting the Project

From the project root, run:

`./scripts/start-all.sh`

This helper starts the Docker containers. The remaining services
must be launched in separate Terminal windows.

For each FastAPI instance:

1. Navigate to the `service` directory.
2. Activate the project's Python virtual environment.
3. Configure Java, Spark, and PostgreSQL environment variables.
4. Start Uvicorn on port 8000 or 8001.

The backend requires `POSTGRES_PASSWORD`. Never commit real
database passwords.

Start the Envoy services using:

- `envoy -c envoy/gateway.yaml`
- `envoy -c envoy/sidecar-1.yaml`
- `envoy -c envoy/sidecar-2.yaml`

## Verifying the Project

Check the API through Envoy Gateway:

`curl http://127.0.0.1:10000/health`

Check backend health in the gateway:

`curl -s http://127.0.0.1:9901/clusters | grep health_flags`

Run automated tests from the project root:

```bash
cd service
../venv/bin/python -m pytest tests/ -v
```

Both FastAPI instances should return HTTP 200 when healthy.

## Performance Testing

The project includes a Python load-testing script:

`python3 scripts/benchmark_latency.py with-sidecars`

The benchmark results are documented in
`evidence/week2_latency_comparison.txt`.

## Stopping the Project

Run:

`./scripts/stop-all.sh`

Follow its instructions to stop the FastAPI and Envoy processes.
The script then stops the Docker containers after confirmation.

## Documentation

Detailed architecture, configuration, testing, troubleshooting,
and project results are maintained in the `docs/` directory.
