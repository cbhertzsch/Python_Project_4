import os
import asyncpg


async def create_db_pool():
    return await asyncpg.create_pool(
        host=os.getenv("POSTGRES_HOST", "127.0.0.1"),
        port=int(os.getenv("POSTGRES_PORT", "5433")),
        user=os.getenv("POSTGRES_USER", "project2user"),
        password=os.getenv("POSTGRES_PASSWORD"),
        database=os.getenv("POSTGRES_DB", "project2"),
        min_size=1,
        max_size=5
    )
