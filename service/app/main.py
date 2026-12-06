import asyncio
from fastapi import FastAPI, HTTPException

from app.db import create_db_pool
from app.routes.database import router as database_router
from app.spark import create_spark_session

app = FastAPI()
app.include_router(database_router)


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
        raise HTTPException(
            status_code=503,
            detail="PostgreSQL or Spark is unavailable"
        )
