from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.db import create_db_pool

router = APIRouter()


class QueryRequest(BaseModel):
    sql: str


@router.get("/api/tables")
async def list_tables():
    pool = await create_db_pool()
    try:
        async with pool.acquire() as conn:
            rows = await conn.fetch("""
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'public'
                  AND table_type = 'BASE TABLE'
                ORDER BY table_name
            """)
            return {"tables": [row["table_name"] for row in rows]}
    finally:
        await pool.close()


@router.get("/api/tables/{name}/schema")
async def table_schema(name: str):
    pool = await create_db_pool()
    try:
        async with pool.acquire() as conn:
            rows = await conn.fetch("""
                SELECT column_name, data_type
                FROM information_schema.columns
                WHERE table_schema = 'public'
                  AND table_name = $1
                ORDER BY ordinal_position
            """, name)

            if not rows:
                raise HTTPException(404, "Table not found")

            return {"table": name, "columns": [dict(row) for row in rows]}
    finally:
        await pool.close()


@router.post("/api/query")
async def run_query(request: QueryRequest):
    sql = request.sql.strip()

    if not sql.upper().startswith("SELECT "):
        raise HTTPException(400, "Only SELECT queries are allowed")

    pool = await create_db_pool()
    try:
        async with pool.acquire() as conn:
            async with conn.transaction(readonly=True):
                rows = await conn.fetch(sql)
                return {"rows": [dict(row) for row in rows]}
    finally:
        await pool.close()
