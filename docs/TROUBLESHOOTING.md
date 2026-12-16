# Project 4 - Troubleshooting

## Overview

During this project, I encountered several problems
while connecting FastAPI, PostgreSQL, Spark, and Envoy.
I used Terminal output, API responses, and Envoy's
administrative tools to identify and resolve them.

## 1. PostgreSQL Connection Failure

Problem:
The FastAPI health endpoint returned HTTP 503 because
the application could not connect to PostgreSQL.

Diagnosis:
I checked the database connection settings and tested
PostgreSQL separately.

The application expected the POSTGRES_PASSWORD
environment variable rather than POSTGRES_DSN.

Solution:
I configured the correct environment variable and
verified that the database connection worked.

Lesson:
Environment variable names must match the actual
application code.

## 2. Spark Resource Limit

Problem:
The second FastAPI instance could not complete
Spark operations because the Spark worker had
only two CPU cores available.

Diagnosis:
The Spark Master dashboard showed one application
using both available cores while the other waited.

Solution:
I added a spark.cores.max limit of 1 to the
SparkSession configuration.

After restarting both instances, each application
used one core and both health checks returned 200.

Lesson:
Multiple backend instances must share limited
computing resources.

## 3. Envoy 503 Connection Failure

Problem:
The gateway returned HTTP 503 with an upstream
connection failure message.

Diagnosis:
I tested the sidecar listener directly and found
that port 15001 was not accepting connections.

Solution:
I started Envoy Sidecar 1 using the correct
configuration file, envoy/sidecar-1.yaml.

Lesson:
Each proxy layer must be running for traffic
to reach the backend.

## 4. Incorrect Sidecar File Path

Problem:
Envoy failed to start because it could not find
envoy/sidecar.yaml.

Diagnosis:
I listed the envoy directory and found that
the actual file was named sidecar-1.yaml.

Solution:
I used the correct configuration filename.

Lesson:
File names and relative paths matter when
starting services from Terminal.

## 5. Backend Failure and Recovery

Problem:
After I stopped FastAPI Instance 2, the gateway
marked Sidecar 2 unhealthy.

Diagnosis:
I checked Envoy's /clusters endpoint and saw
the failed_active_hc health flag.

Solution:
I restarted Instance 2 and verified both
sidecars directly through their /health endpoints.

After the health checks recovered, Envoy marked
both sidecars healthy again.

Lesson:
Health checks help Envoy avoid unhealthy backends
and automatically restore them when they recover.

## 6. ApacheBench HTTP 426

Problem:
ApacheBench completed requests but reported
non-2xx responses and approximately 1000 ms
of latency.

Diagnosis:
Verbose output showed that ApacheBench sent
HTTP/1.0 requests, which Envoy rejected with
HTTP 426 Upgrade Required.

Solution:
I used a Python HTTP/1.1 benchmark instead.
All 20 requests succeeded in both configurations.

Lesson:
Benchmark results must be checked for successful
HTTP status codes before interpreting latency.

## 7. Rate Limiting During Performance Tests

Problem:
The original gateway rate limit allowed only
five requests every ten seconds, which could
interfere with load testing.

Solution:
I created separate benchmark configurations
with a larger token bucket and compared
requests with and without sidecars.

After testing, I restored the original
gateway configuration.

Lesson:
Performance comparisons require consistent
testing conditions.

## Conclusion

The biggest lesson from these issues was to
check each component separately before
changing the entire system.

Using health endpoints, access logs, Envoy
statistics, and the Spark dashboard made
troubleshooting more manageable.
