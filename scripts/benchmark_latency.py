import concurrent.futures
import http.client
import statistics
import sys
import time

label = sys.argv[1] if len(sys.argv) > 1 else "benchmark"


def send_request(number):
    start = time.perf_counter()

    connection = http.client.HTTPConnection(
        "127.0.0.1", 10000, timeout=15
    )

    try:
        connection.request("GET", "/")
        response = connection.getresponse()
        response.read()

        elapsed = (time.perf_counter() - start) * 1000
        return response.status, elapsed

    finally:
        connection.close()


with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
    results = list(executor.map(send_request, range(20)))

statuses = [status for status, elapsed in results]
latencies = [
    elapsed for status, elapsed in results if status == 200
]

print(f"Configuration: {label}")
print(f"Total requests: {len(results)}")
print(f"Successful requests: {len(latencies)}")
print(f"HTTP statuses: {dict((s, statuses.count(s)) for s in set(statuses))}")

if latencies:
    print(f"Average latency: {statistics.mean(latencies):.2f} ms")
    print(f"Median latency: {statistics.median(latencies):.2f} ms")
    print(f"Minimum latency: {min(latencies):.2f} ms")
    print(f"Maximum latency: {max(latencies):.2f} ms")
