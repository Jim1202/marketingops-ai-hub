from fastapi import APIRouter, Query
from etl.extract import extract_campaign_data
from etl.transform import transform_campaign_data
from etl.load import load_campaigns, query_campaigns, is_initialized
import time

router = APIRouter()


@router.post("/run", summary="Run the full ETL pipeline")
def run_pipeline(days: int = Query(90, description="Number of historical days to generate")):
    start = time.time()
    raw = extract_campaign_data(days=days)
    transformed = transform_campaign_data(raw)
    count = load_campaigns(transformed)
    elapsed = round(time.time() - start, 2)
    return {
        "status": "success",
        "records_loaded": count,
        "days_covered": days,
        "duration_seconds": elapsed,
    }


@router.get("/status", summary="Check pipeline health and last run metadata")
def pipeline_status():
    if not is_initialized():
        return {"status": "not_initialized", "message": "Run POST /pipeline/run to load data."}

    row = query_campaigns(
        "SELECT COUNT(*) AS records, MAX(loaded_at) AS last_run, MIN(date) AS date_from, MAX(date) AS date_to FROM campaigns"
    ).iloc[0]

    return {
        "status": "healthy",
        "records": int(row["records"]),
        "last_run": str(row["last_run"]),
        "date_from": str(row["date_from"]),
        "date_to": str(row["date_to"]),
    }


@router.get("/preview", summary="Preview the first N rows of the warehouse")
def preview(n: int = Query(20, le=100)):
    if not is_initialized():
        return []
    df = query_campaigns(f"SELECT * FROM campaigns ORDER BY date DESC LIMIT {n}")
    return df.to_dict(orient="records")
