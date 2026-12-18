# Project 4 - System Architecture

## Overview

I built a Python REST API using FastAPI, PostgreSQL,
Apache Spark, and Envoy Proxy. The goal was to place an
API gateway and sidecars between clients and the backend
services.

## Architecture Diagram

```text
Client (curl)
      |
      v
Envoy Gateway (10000)
      |
      +-----------------------+
      |                       |
      v                       v
Sidecar 1 (15001)        Sidecar 2 (15002)
      |                       |
      v                       v
FastAPI Instance 1       FastAPI Instance 2
Port 8000                Port 8001
      |                       |
      +-----------+-----------+
                  |
          +-------+-------+
          |               |
          v               v
     PostgreSQL       Apache Spark
      Port 5433       Master 7077
```

## Component Responsibilities

### Envoy Gateway

The gateway receives requests on port 10000 and routes
them to the two sidecars.

I configured health checks, retries, circuit breakers,
local rate limiting, timeouts, and round-robin load
balancing.

Its administrative interface runs on port 9901.

### Envoy Sidecars

Sidecar 1 listens on port 15001 and forwards requests
to FastAPI Instance 1 on port 8000.

Sidecar 2 listens on port 15002 and forwards requests
to FastAPI Instance 2 on port 8001.

The sidecars provide an additional proxy layer with
their own access logs, health checks, and statistics.

Their admin ports are 9902 and 9903.

### FastAPI

The two FastAPI instances run the same application.
Environment variables identify them as instance-1
and instance-2.

The response header X-Backend-Instance shows which
instance handled each request.

### PostgreSQL

PostgreSQL stores the existing Project 2 data.

FastAPI uses asyncpg to query the database.
The database is available locally on port 5433.

### Apache Spark

The FastAPI application connects to the existing
Spark cluster from Project 2.

Spark handles distributed processing jobs.
The two backend instances share the Spark resources.

## Why Use Sidecars?

Sidecars allow each backend instance to have its own
proxy and monitoring information.

This makes it easier to see traffic between the gateway
and each backend.

The tradeoff is an additional network hop, which can
slightly increase response times.

My benchmark measured an average of 1.52 ms with
sidecars and 1.41 ms without sidecars. This was a
small test, so the difference is not a definitive
performance conclusion.

## Request Flow

1. The client sends a request to port 10000.
2. Envoy Gateway selects a healthy sidecar.
3. The sidecar forwards the request to FastAPI.
4. FastAPI processes the request and uses PostgreSQL
   or Spark when needed.
5. The response returns through the sidecar and gateway.
6. The client receives the response and status code.

A real database request is documented in
Traffic_Walkthrough.md.
