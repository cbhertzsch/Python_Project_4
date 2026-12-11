import httpx

GATEWAY_URL = "http://127.0.0.1:10000"


def test_gateway_home():
    response = httpx.get(f"{GATEWAY_URL}/", timeout=15)

    assert response.status_code == 200
    assert response.json()["message"] == "Project 4 API is running"
    assert response.headers["x-backend-instance"] == "instance-1"


def test_gateway_invalid_spark_job():
    response = httpx.get(
        f"{GATEWAY_URL}/api/spark/jobs/not-a-real-job",
        timeout=15,
    )

    assert response.status_code == 404
