# Project 4 - API Gateway and Sidecar Architecture

## 1. Introduction

### Project Background

For Project 4, I built a Python REST API using FastAPI and connected it to the PostgreSQL database and Apache Spark cluster from my earlier Project 2.

The main focus of this project was using Envoy Proxy as an API gateway and sidecar architecture. Instead of sending requests directly to FastAPI, I configured Envoy to manage the traffic between the client and the backend services.

### Problem and Purpose

An API needs more than working endpoints. It also needs ways to handle errors, monitor traffic, and remain available when a service fails.

Without these features, a failed backend could interrupt requests, and it would be harder to identify where problems occurred.

This project demonstrated how an API gateway and sidecars can provide additional control and visibility into application traffic.

### Project Goals

My main goals were to:

- Build a FastAPI application connected to PostgreSQL and Apache Spark.
- Configure an Envoy gateway and two sidecars.
- Run two backend instances using environment variables.
- Demonstrate retries, timeouts, circuit breakers, rate limiting, and load balancing.
- Test how the gateway responds when an instance fails.
- Collect access logs, statistics, and performance results.
- Document the system and explain the results.

### Project Scope

I used two FastAPI backend instances running locally on ports 8000 and 8001.

Envoy Gateway listened on port 10000 and routed requests through sidecars on ports 15001 and 15002.

PostgreSQL and Apache Spark ran in Docker containers.

I tested the system using curl, Python, pytest, Envoy's administrative interfaces, and a small Python load-testing script.

The project was completed in two phases. Week 1 focused on the initial backend, gateway, and sidecar. Week 2 added resilience features, a second backend instance, performance testing, and documentation.

## 2. Architecture

### System Design

I designed the project so requests would pass through Envoy before reaching FastAPI. The system uses one gateway and two sidecars instead of connecting directly to the backend.

### Architecture Diagram

```text
Client (curl)
      |
Envoy Gateway (10000)
      |
      +---------------------+
      |                     |
Sidecar 1 (15001)     Sidecar 2 (15002)
      |                     |
FastAPI 1 (8000)      FastAPI 2 (8001)
      |                     |
      +----------+----------+
                 |
           PostgreSQL
           Apache Spark
```

### Main Components

**Envoy Gateway**

The gateway receives requests on port 10000 and distributes traffic between the two sidecars. I configured retries, timeouts, circuit breakers, rate limiting, health checks, and round-robin load balancing.

**Envoy Sidecars**

Sidecar 1 connects to FastAPI Instance 1 on port 8000. Sidecar 2 connects to FastAPI Instance 2 on port 8001.

Each sidecar provides its own access logs and statistics.

**FastAPI**

Both backend instances run the same Python application. The X-Backend-Instance header identifies which instance handled each request.

**PostgreSQL and Spark**

I reused the PostgreSQL database and Apache Spark cluster from Project 2. PostgreSQL provides database information, while Spark processes data jobs.

### Request Flow

1. A client sends a request to Envoy Gateway.
2. The gateway selects a healthy sidecar.
3. The sidecar forwards the request to FastAPI.
4. FastAPI communicates with PostgreSQL or Spark.
5. The response returns through the sidecar and gateway.

I verified this using the /api/tables endpoint and recorded the actual request in Traffic_Walkthrough.md.

### Why I Used This Design

The gateway helps manage traffic and handle backend failures. The sidecars make it easier to monitor each instance.

The extra proxy layer also adds complexity and can increase response time slightly.

My benchmark measured an average of 1.52 ms with sidecars and 1.41 ms without sidecars.

Overall, this design helped me understand how API gateways and sidecars work together.

## 3. Implementation

### FastAPI Backend

I started by building the API using Python and FastAPI. I organized the application into separate files for the main application, database connection, Spark connection, and API routes.

The application includes endpoints for checking system health, viewing database tables, running SQL queries, and submitting Spark jobs.

I also added endpoints that simulate slow responses and failures so I could test Envoy's resilience features.

### PostgreSQL Connection

I connected FastAPI to the existing PostgreSQL database from Project 2 using asyncpg.

The database connection uses environment variables instead of storing passwords directly in the code.

For example, the /api/tables endpoint queries PostgreSQL for the names of public database tables.

I verified the connection by sending requests through Envoy and confirming the API returned actual table names.

### Apache Spark Connection

I connected the backend to my existing Apache Spark cluster using PySpark.

I added an in-memory job registry with endpoints for submitting Spark jobs and checking their status.

The application records whether a job is pending, running, completed, or failed.

When I added the second backend, I had to limit Spark to one CPU core per application because the cluster only had two available cores.

After changing that setting, both backend instances were able to run Spark operations.

### Second Backend Instance

I configured the same FastAPI application to run on ports 8000 and 8001.

The BACKEND_INSTANCE environment variable identifies each instance without requiring separate application code.

I added the X-Backend-Instance response header so I could see which backend handled a request.

This was especially helpful when testing load balancing and what happened when one instance stopped.

### Envoy Gateway Configuration

I created the gateway configuration in envoy/gateway.yaml.

The gateway listens on port 10000 and uses a backend cluster to communicate with the two sidecars.

I configured round-robin load balancing so traffic could be distributed between both backend instances.

I also added health checks, retries, timeouts, circuit breakers, and local rate limiting.

I validated the configuration using Envoy's validation command before restarting the gateway.

### Sidecar Configuration

I configured Sidecar 1 on port 15001 to forward requests to FastAPI Instance 1 on port 8000.

I then created Sidecar 2 on port 15002 to forward requests to FastAPI Instance 2 on port 8001.

Both sidecars have their own administrative ports and access logs.

This allowed me to compare the information recorded by the gateway with the information recorded at each sidecar.

### Monitoring and Testing Tools

I used Envoy's administrative interfaces to check cluster health, request statistics, and configuration information.

I also captured Prometheus-compatible metrics and JSON access logs.

For automated testing, I used pytest to test API endpoints directly and through the gateway.

For performance testing, I created a Python script that measured successful HTTP requests and their response times.

### Configuration and Security

I used an environment template to document the settings needed to start the application.

I kept real database credentials out of Git and used a .gitignore file to exclude virtual environments and other files that should not be committed.

I also created startup and shutdown helper scripts to make the project easier to manage.

## 4. Results and Validation

### Overview

After building the backend and Envoy configurations, I tested the system to make sure the different features were working correctly.

I used actual HTTP responses, access logs, Envoy statistics, and health checks to verify the results.

### Successful Database Request

I tested the /api/tables endpoint through the gateway on port 10000.

The request returned HTTP 200 and a JSON list of tables from my PostgreSQL database.

The response header showed instance-2, confirming which backend processed the request.

I also followed this request through the gateway and Sidecar 2 using the JSON access logs.

The recorded times were:

- Total client time: 43.238 ms
- Gateway duration: 41 ms
- Sidecar 2 duration: 40 ms

These times overlap because each layer is part of the same request.

The complete example is documented in Traffic_Walkthrough.md.

### Retry Policy Results

I tested Envoy's retry policy using:

/api/fail?code=503

The endpoint intentionally returned HTTP 503.

Envoy's statistics showed two retry attempts, and the retry-limit-exceeded counter increased to one.

This confirmed that Envoy attempted the request again before returning the final failure.

### Circuit Breaker Results

I tested the circuit breakers by sending ten overlapping requests through the gateway.

The results included eight HTTP 503 responses and two HTTP 504 responses.

More importantly, the Envoy statistics showed:

- Active request overflow: 2
- Pending request overflow: 6

These counters confirmed that the circuit breaker limits were reached.

This demonstrated how Envoy can limit traffic when too many requests arrive at once.

### Local Rate Limiting Results

I configured the gateway to allow five requests every ten seconds.

I sent ten requests to test the limit.

The first five returned HTTP 200, while the next five returned HTTP 429 Too Many Requests.

The local rate-limit statistics confirmed:

- Requests evaluated: 10
- Requests allowed: 5
- Requests rate-limited: 5

This showed that Envoy successfully enforced the configured request limit.

### Round-Robin Load Balancing

I added a second FastAPI instance and Sidecar 2 to test load balancing.

The gateway uses a ROUND_ROBIN policy for the backend cluster.

During one four-request test, two requests were handled by instance-1 and two by instance-2.

The response headers confirmed that both backend instances were receiving requests.

The order was not perfectly alternating, but the distribution demonstrated that both instances were available through the gateway.

### Backend Failure and Recovery

I stopped FastAPI Instance 2 to test what would happen if one backend became unavailable.

Envoy marked the second sidecar unhealthy using the failed_active_hc health flag.

I then sent four requests through the gateway.

All four returned HTTP 200 from instance-1.

This showed that the gateway continued serving requests through the available backend.

After restarting Instance 2, Envoy eventually marked both sidecars healthy again.

### Gateway and Sidecar Statistics

I compared the request counters from the gateway and both sidecars.

The recorded totals were:

| Component | Requests |
|---|---:|
| Gateway | 12 |
| Sidecar 1 | 593 |
| Sidecar 2 | 209 |
| Combined sidecars | 802 |

The sidecar counts were much higher because they included direct requests and repeated health checks.

The proxies had also been restarted at different times, so their counters covered different periods.

### Performance Results

I tested request latency with and without the sidecars using a Python HTTP/1.1 load tester.

Each configuration received twenty requests with two concurrent workers.

All requests returned HTTP 200.

| Measurement | With Sidecars | Without Sidecars |
|---|---:|---:|
| Successful requests | 20 | 20 |
| Average latency | 1.52 ms | 1.41 ms |
| Median latency | 1.18 ms | 1.05 ms |
| Maximum latency | 4.94 ms | 3.62 ms |

The sidecar configuration averaged 0.11 ms slower.

This was a small benchmark, so I would need additional tests to determine whether that difference is consistent.

### Overall Results

The testing demonstrated that my API, database connection, Spark integration, gateway, and sidecars were working together.

I was also able to demonstrate retries, circuit breakers, rate limiting, load balancing, and backend failure recovery.

The saved evidence files contain the results and statistics used for these conclusions.

## 5. Testing

### Testing Approach

I tested the project throughout development instead of waiting until everything was finished.

I started by checking each service separately. After confirming the individual components worked, I tested requests through the complete gateway and sidecar setup.

This helped me figure out which part of the system was causing a problem when something failed.

### API Endpoint Tests

I used FastAPI's testing tools and pytest to check different API endpoints.

The tests included checking the main endpoint, invalid Spark job IDs, and invalid slow-request parameters.

I also created integration tests that sent requests through Envoy Gateway on port 10000.

The final test run showed five passing tests. There was one library deprecation warning, but no test failures.

### Health Check Testing

I tested the health endpoints for both FastAPI instances and both sidecars.

The health endpoint checked the PostgreSQL connection and Apache Spark integration.

Successful responses returned HTTP 200 and showed that both dependencies were available.

I also used Envoy's /clusters interface to see whether the gateway considered its upstream endpoints healthy.

### Failure Testing

I intentionally generated errors using the /api/fail endpoint.

This allowed me to test Envoy's retry policy and verify the retry counters.

I also stopped one FastAPI instance while leaving the other instance running.

The gateway detected the unhealthy backend and continued routing requests through the healthy instance.

### Load and Performance Testing

I used concurrent Python requests to test the circuit breaker settings.

I also sent a burst of requests to demonstrate the local rate limiter.

For latency testing, I first tried ApacheBench, but the results showed HTTP 426 errors.

Because those were not successful API responses, I switched to a Python HTTP/1.1 load-testing script.

I used the same request count and concurrency for the with-sidecar and without-sidecar tests.

### Problems Found During Testing

Testing helped me identify several issues, including:

- PostgreSQL environment variables not matching the application code.
- Spark running out of available CPU resources when both backend instances started.
- Envoy returning connection errors when a sidecar was not running.
- Temporary unhealthy status after restarting a backend instance.
- ApacheBench returning HTTP 426 instead of successful API responses.

I investigated each problem before changing the configuration.

### Testing Summary

The testing confirmed that the backend endpoints, database connection, Spark integration, and Envoy routing were functioning.

It also demonstrated the gateway's ability to handle errors, limit requests, distribute traffic, and recover after a backend failure.

The detailed output and measurements are saved in the evidence folder and supporting documentation files.

## 6. Challenges and Resolutions

### PostgreSQL Connection Problems

One of the first problems I encountered was getting FastAPI to connect to PostgreSQL after restarting the project.

The health endpoint returned HTTP 503 even though the database container was running.

After checking the connection code, I found that the application expected the POSTGRES_PASSWORD environment variable.

I updated the environment settings and tested the database connection separately. Once the correct password variable was available, the health endpoint returned HTTP 200.

This taught me to check the actual application configuration instead of assuming a database connection problem was caused by Docker.

### Limited Spark Resources

Another challenge happened when I started the second FastAPI instance.

The Spark Master dashboard showed that the first application was using both available CPU cores. The second application was waiting for resources.

I changed the SparkSession configuration to limit each application to one core.

After restarting the two instances, both could connect to Spark and complete health checks.

This helped me understand how multiple applications share limited computing resources.

### Envoy Configuration and Connectivity

I also ran into issues starting the gateway and sidecars after restarting my computer.

At one point, Envoy returned HTTP 503 because the sidecar listener was not running.

I checked the connection directly and found that port 15001 was not accepting requests.

I also discovered that I had used an incorrect sidecar configuration filename.

Once I started the correct sidecar configuration, requests successfully passed through the gateway.

This showed me why testing each layer separately is useful when diagnosing connection failures.

### Health Check Recovery

When I intentionally stopped FastAPI Instance 2, Envoy correctly marked Sidecar 2 unhealthy.

After restarting Instance 2, the gateway did not immediately report both sidecars as healthy.

I tested the backend and sidecar health endpoints directly and confirmed that they returned HTTP 200.

I continued checking Envoy's cluster health output until both endpoints were marked healthy again.

This helped me understand that health-check recovery can take time and does not always happen immediately after restarting a service.

### Performance Testing Problems

I originally tried using ApacheBench to measure gateway latency.

The results showed completed requests, but every response was non-2xx and the latency was close to one second.

After inspecting the HTTP response, I found that ApacheBench was sending HTTP/1.0 and receiving HTTP 426 Upgrade Required.

I switched to Python's HTTP/1.1 client and created a small benchmark script.

The new benchmark returned HTTP 200 for all 20 requests in both test configurations.

This taught me that a benchmark is not useful unless I first verify the requests are actually succeeding.

### Overall Troubleshooting Approach

The biggest thing that helped was testing one component at a time instead of changing several settings at once.

I used Terminal commands, HTTP status codes, Envoy statistics, access logs, and the Spark dashboard to investigate different problems.

Although troubleshooting took more time than I expected, it helped me understand the system better.

## 7. Lessons Learned

### Understanding API Gateways

One of the biggest things I learned from this project was how an API gateway controls requests before they reach the backend.

Before working on this project, I understood how to build basic API endpoints, but I had less experience with managing traffic between multiple services.

Configuring Envoy helped me understand how routing, retries, timeouts, and rate limiting work together.

### Learning About Sidecars

I also learned why sidecars can be useful.

Having a separate proxy in front of each backend made it easier to see where requests were going and collect information about each instance.

I could compare the gateway logs with the sidecar logs and follow the same request through the system.

The tradeoff was having more configurations and services to manage.

### Resilience and Failure Recovery

Testing failures was another important part of the project.

I intentionally stopped one backend instance and watched how Envoy responded.

Seeing the gateway continue sending requests to the healthy instance helped me understand why health checks and load balancing are important.

I also learned that recovering a backend can take time because the health checks need to recognize that the service is available again.

### Troubleshooting

Troubleshooting was probably the most challenging part of this project.

Some errors came from the application, while others involved PostgreSQL, Spark, or Envoy.

I learned to check each service separately and use logs, counters, and HTTP status codes to identify the actual problem.

This was more useful than changing several settings at once and hoping something worked.

### Performance Testing

I learned that performance results need to be checked carefully before drawing conclusions.

My first ApacheBench results looked like completed requests, but the responses were actually HTTP 426.

After switching to a Python HTTP/1.1 test, I was able to compare successful requests.

The sidecar configuration was slightly slower in my small benchmark, but the difference was too small to make a strong conclusion.

### What I Would Do Differently

If I completed this project again, I would prepare the startup process earlier.

Restarting several services and remembering environment variables took more time than I expected.

I would also keep more organized screenshots and test results throughout development rather than collecting some of the evidence at the end.

Finally, I would repeat the latency benchmarks several times to get more reliable results.

### Final Reflection

Overall, this project helped me understand how different services communicate in an API system.

I gained more experience with FastAPI, PostgreSQL, Apache Spark, Envoy, automated testing, and troubleshooting.

The project was challenging, but seeing the gateway, sidecars, and backend instances work together helped connect the concepts I learned throughout the course.

## 8. References and Appendices

### References

The following resources were used as references for the project:

1. Course Project 4 Specification. Assignment requirements, architecture, testing, and submission instructions.

2. FastAPI Documentation.
   https://fastapi.tiangolo.com/

3. Envoy Proxy Documentation.
   https://www.envoyproxy.io/docs/envoy/latest/

4. PostgreSQL Documentation.
   https://www.postgresql.org/docs/

5. Apache Spark Documentation.
   https://spark.apache.org/docs/latest/

6. pytest Documentation.
   https://docs.pytest.org/

### Appendix A - Project Documentation

The following files provide more detailed information about the implementation:

- ARCHITECTURE.md
- ENVOY_GATEWAY.md
- SIDECAR_AND_OBSERVABILITY.md
- TROUBLESHOOTING.md
- Traffic_Walkthrough.md
- Admin_Interfaces.md

### Appendix B - Testing Evidence

The evidence folder contains the saved results and monitoring information collected during development.

Important evidence includes:

- week2_stats_comparison.txt
- week2_latency_comparison.txt
- Gateway and sidecar access logs
- Healthy and unhealthy cluster captures
- Prometheus-compatible metrics
- Configuration and testing screenshots

### Appendix C - Automated Testing

The automated tests are located in:

- service/tests/test_api.py
- service/tests/test_gateway.py

The tests cover direct FastAPI endpoints and integration requests through Envoy Gateway.

The final test run showed five passing tests.

### Appendix D - Benchmark Script

The Python load-testing script is located at:

scripts/benchmark_latency.py

It was used to compare response times with and without sidecars.

The recorded results are saved in:

evidence/week2_latency_comparison.txt

### Appendix E - Configuration Files

The main Envoy configuration files are:

- envoy/gateway.yaml
- envoy/sidecar-1.yaml
- envoy/sidecar-2.yaml

These files define the gateway, sidecar listeners, upstream clusters, health checks, and other traffic management features.

### Final Summary

This project demonstrated how FastAPI, PostgreSQL, Apache Spark, and Envoy Proxy can work together.

The application successfully handled requests through the gateway and sidecars, and testing showed how the system responds to errors, excess traffic, and backend failures.

The supporting documentation and evidence files provide additional details about the results.

