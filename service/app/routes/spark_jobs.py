import uuid
from fastapi import APIRouter, BackgroundTasks, HTTPException
from app.spark import create_spark_session

router = APIRouter()
jobs = {}


def run_spark_job(job_id):
    jobs[job_id]["status"] = "running"

    try:
        spark = create_spark_session()
        result = spark.range(10).count()

        jobs[job_id]["status"] = "completed"
        jobs[job_id]["result"] = result

    except Exception:
        jobs[job_id]["status"] = "failed"


@router.post("/api/spark/jobs", status_code=202)
async def submit_spark_job(background_tasks: BackgroundTasks):
    job_id = str(uuid.uuid4())

    jobs[job_id] = {"status": "pending"}
    background_tasks.add_task(run_spark_job, job_id)

    return {"job_id": job_id, "status": "pending"}


@router.get("/api/spark/jobs/{job_id}")
async def get_spark_job(job_id: str):
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")

    return {"job_id": job_id, **jobs[job_id]}
