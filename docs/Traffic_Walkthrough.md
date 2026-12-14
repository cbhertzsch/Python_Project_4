# Project 4 - Traffic Walkthrough

## Section 9.3 - Following a Database Request

I tested a GET request to `/api/tables` through the Envoy
Gateway to demonstrate how traffic travels through the
system and returns data from PostgreSQL.

## 1. Client Sends the Request

Command:

`curl -i -w "\nTotal request time: %{time_total} seconds\n" "http://127.0.0.1:10000/api/tables"`

The request returned HTTP 200 and a JSON list of database
tables. The response header identified the backend as
`instance-2`.

Total client time: 43.238 ms.

## 2. Envoy Gateway

The gateway received the request on port 10000 and routed
it to Sidecar 2 at 127.0.0.1:15002.

Actual gateway access log:

`{"backend_instance":"instance-2","duration_ms":41,"method":"GET","path":"/api/tables","request_id":"667d3287-d75b-4b62-b452-e3922e3dd51f","response_code":200,"response_flags":"-","upstream_cluster":"backend_cluster","upstream_host":"127.0.0.1:15002"}`

Gateway duration: 41 ms.

The gateway's downstream request counter increased from
1 to 2, and its successful upstream response counter
increased from 1 to 2 during a subsequent database request.

## 3. Sidecar 2

Sidecar 2 received the request on port 15002 and forwarded
it to FastAPI Instance 2 on port 8001.

Actual sidecar access log:

`{"duration_ms":40,"method":"GET","path":"/api/tables","response_code":200,"response_flags":"-","sidecar":"instance-1","upstream_host":"127.0.0.1:8001"}`

Sidecar duration: 40 ms.

The sidecar label still says instance-1 because it was copied
from the first sidecar configuration. The upstream port 8001
and the response header confirm that Instance 2 handled
the request.

During a separate counter test, Sidecar 2's successful
upstream requests increased from 484 to 485, while
Sidecar 1 remained at 786.

## 4. FastAPI and PostgreSQL

FastAPI Instance 2 handled GET /api/tables.

The endpoint used an asyncpg database pool to query
PostgreSQL's information_schema.tables for public base
tables, ordered by name.

PostgreSQL returned table names, and FastAPI converted
the results into a JSON response.

## 5. Response Returns to the Client

The response traveled back through Sidecar 2 and Envoy
Gateway to curl.

The client received HTTP 200 and the table list.

Measured times:
- Client total: 43.238 ms
- Gateway duration: 41 ms
- Sidecar 2 duration: 40 ms

These are overlapping measurements, not separate times
to add together. PostgreSQL execution time was not
measured separately.

## Conclusion

This test demonstrates that a database request can travel
from curl through Envoy Gateway, Sidecar 2, FastAPI
Instance 2, and PostgreSQL, then return successfully.

The proxy logs and statistics provide evidence of the
request path and successful response.
