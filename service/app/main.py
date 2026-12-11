import asyncio
from fastapi import FastAPI, HTTPException

from app.db import create_db_pool
from app.routes.database import router as database_router
from app.spark import create_spark_session
from app.routes.spark_jobs import router as spark_jobs_router

app = FastAPI()
app.include_router(database_router)
app.include_router(spark_jobs_router)


@app.get("/")
def home():
    return {"message": "Project 4 API is running"}


@app.get("/health")
async def health():
    try:
        pool = await create_db_pool()

        try:
            async with pool.acquire() as connection:
                await connection.fetchval("SELECT 1")
        finally:
            await pool.close()

        def check_spark():
            spark = create_spark_session()
            return spark.range(1).count() == 1

        spark_ok = await asyncio.to_thread(check_spark)

        if not spark_ok:
            raise Exception("Spark check failed")

        return {"status": "healthy", "postgres": "ok", "spark": "ok"}

    except Exception:
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=503,
            detail="PostgreSQL or Spark is unavailable"
        )


@app.middleware("http")
async def add_instance_header(request, call_next):
    import os

    response = await call_next(request)
    response.headers["X-Backend-Instance"] = os.getenv(
        "BACKEND_INSTANCE", "instance-1"
    )
    return response


@app.get("/api/slow")
async def slow_endpoint(seconds: float = 2):
    if seconds < 0 or seconds > 60:
        raise HTTPException(status_code=400, detail="Seconds must be between 0 and 60")

    await asyncio.sleep(seconds)
    return {"message": "Slow request complete", "seconds": seconds}


@app.get("/api/fail")
async def fail_endpoint(code: int = 500):
    if code < 400 or code > 599:
        raise HTTPException(status_code=400, detail="Enter an HTTP error code from 400 to 599")

    raise HTTPException(status_code=code, detail="Simulated failure")
