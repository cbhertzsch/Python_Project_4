# Envoy Admin Interface Documentation

## Project Overview

This project uses two Envoy proxies: an API gateway and a sidecar.
The gateway receives client requests on port 10000 and forwards them
to the sidecar on port 15001. The sidecar then forwards requests
to the FastAPI backend on port 8000.

The gateway admin interface uses port 9901, and the sidecar admin
interface uses port 9902.

## Admin Endpoints

### 1. /server_info
Shows the Envoy version, server state, and uptime.
I used this endpoint to verify that Envoy was running and reported LIVE.

### 2. /listeners
Shows the ports where Envoy accepts connections.
The gateway listens on port 10000, and the sidecar listens on port 15001.

### 3. /clusters
Shows upstream connections and health-check results.
I used this endpoint to verify healthy and unhealthy backend states.

### 4. /stats?filter=upstream_rq
Shows upstream request statistics, including successful requests,
failed requests, and completed requests.

The results demonstrated that Envoy recorded HTTP 200 responses
and HTTP 503 errors during testing.

### 5. /config_dump
Displays the configuration currently loaded into Envoy.
I used this endpoint to verify the gateway and sidecar configurations.

## Testing Summary

I tested the gateway and sidecar separately and together.
Both proxies successfully forwarded requests to the FastAPI service.

I also stopped FastAPI and confirmed that Envoy reported an
unhealthy backend and returned HTTP 503 Service Unavailable.

After restarting FastAPI, the health checks recovered.

## Evidence

The actual gateway and sidecar admin outputs are saved in:

evidence/admin-output/

The successful and failed request evidence is saved in:

evidence/
