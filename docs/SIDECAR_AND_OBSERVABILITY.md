# Project 4 - Sidecar and Observability

## Overview

I configured two Envoy sidecars to sit between the
gateway and the FastAPI backend instances.

Each sidecar has its own listener, upstream backend,
access logs, health checks, and administrative interface.

## Sidecar Configuration

Sidecar 1:
- Listener: 15001
- FastAPI backend: 8000
- Admin interface: 9902

Sidecar 2:
- Listener: 15002
- FastAPI backend: 8001
- Admin interface: 9903

Both sidecars use a local_app cluster to forward requests.

## How I Verified the Sidecars

I tested both sidecars directly through their /health
endpoints and received HTTP 200 responses.

Sidecar 1 forwarded traffic to instance-1, while
Sidecar 2 forwarded traffic to instance-2.

I also verified that the gateway marked both sidecars
healthy after their backends were available.

## Access Logs

The sidecars write JSON access logs containing the
request method, path, HTTP response code, duration,
response flags, and upstream destination.

During my traffic walkthrough, Sidecar 2 recorded
a GET request to /api/tables with:

- HTTP response: 200
- Duration: 40 ms
- Upstream destination: 127.0.0.1:8001

The complete actual log entry is recorded in
Traffic_Walkthrough.md.

## Gateway and Sidecar Statistics

I compared the following request counters:

- Gateway: 12
- Sidecar 1: 593
- Sidecar 2: 209
- Combined sidecars: 802

The sidecar totals were higher because they included
automatic health checks and direct test requests.
The proxies had also been running for different
periods due to restarts.

These were snapshots from the testing session,
not counts measured over an identical time interval.

## Counter Verification

During a separate database request test,
Sidecar 1's successful-request counter stayed
at 786, while Sidecar 2's counter increased
from 484 to 485.

The response identified instance-2, confirming
that the request passed through Sidecar 2.

## Prometheus Monitoring

I captured Prometheus-compatible metrics from
the gateway and Sidecar 1 during Week 1.

The saved files are located in:

- evidence/prometheus/gateway-metrics.txt
- evidence/prometheus/sidecar-metrics.txt

These files provide additional evidence of
Envoy's monitoring capabilities.

## Latency Comparison

I ran a Python HTTP/1.1 benchmark with
20 requests and 2 concurrent workers for
each configuration.

With sidecars:
- 20 successful requests
- Average latency: 1.52 ms
- Median latency: 1.18 ms

Without sidecars:
- 20 successful requests
- Average latency: 1.41 ms
- Median latency: 1.05 ms

The sidecar configuration averaged 0.11 ms
slower in this small test.

Because the benchmark was limited, more testing
would be needed to establish a reliable
performance difference.

## Tradeoffs and Lessons Learned

Using sidecars makes it easier to observe traffic
for individual backend instances.

However, adding another proxy also increases
configuration complexity and introduces an
additional network hop.

For this project, the sidecars helped demonstrate
routing, monitoring, and failure recovery.

## Conclusion

The sidecars successfully forwarded requests to
both FastAPI instances and provided separate
monitoring information.

The access logs, health checks, statistics,
and latency tests helped demonstrate how traffic
moves through the system.
