# Project 4 - Envoy Gateway

## Overview

I configured Envoy Proxy as the edge gateway for my
FastAPI application. It listens on port 10000 and
distributes incoming requests between two backend
instances through their sidecars.

The gateway configuration is saved in envoy/gateway.yaml.
Its admin interface is available on port 9901.

## Routing and Load Balancing

The gateway uses a backend cluster with a ROUND_ROBIN
load-balancing policy.

Sidecar 1 listens on port 15001 and connects to
FastAPI Instance 1 on port 8000.

Sidecar 2 listens on port 15002 and connects to
FastAPI Instance 2 on port 8001.

I tested four requests and received two responses
from instance-1 and two from instance-2.

## Retry Policy

I configured Envoy to retry HTTP 5xx failures
up to two times.

Testing /api/fail?code=503 produced an HTTP 503
response, and Envoy recorded two retries.

The retry-limit-exceeded counter increased,
confirming that the policy was enforced.

## Circuit Breakers

I configured low circuit breaker limits to
demonstrate how Envoy handles too many requests.

During a test with 10 overlapping requests,
Envoy recorded:

- Active request overflow: 2
- Pending request overflow: 6

These counters confirmed that the circuit breakers
rejected excess traffic.

## Local Rate Limiting

I configured a token bucket that allows five
requests every ten seconds.

During testing, the first five requests returned
HTTP 200, and the next five returned HTTP 429.

The matching rate-limited counter increased to five.

## Health Checks and Failure Recovery

Envoy uses /health to monitor its backend endpoints.

I stopped FastAPI Instance 2 to test failure handling.
Envoy marked Sidecar 2 unhealthy and continued
serving requests through Instance 1.

All four requests during the failover demonstration
returned HTTP 200 from instance-1.

After restarting Instance 2, both sidecars
eventually returned to healthy status.

## Timeouts

The gateway uses a 15-second timeout for normal
requests and a 120-second timeout for Spark job
requests.

These settings allow longer-running Spark requests
without giving all API requests the same timeout.

## Monitoring

The gateway provides statistics and administrative
information through port 9901.

Useful endpoints include:

- /stats
- /clusters
- /config_dump
- /stats/prometheus

The gateway also writes JSON access logs showing
the request path, response code, duration,
upstream host, and backend instance.

## Conclusion

Envoy Gateway provided routing, retries, circuit
breakers, rate limiting, health checks, and load
balancing for my FastAPI application.

Testing demonstrated that these features worked
and that the application remained available when
one backend instance failed.
