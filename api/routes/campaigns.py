from fastapi import APIRouter, Query, HTTPException
from typing import Optional
from etl.load import query_campaigns, is_initialized

router = APIRouter()


def _require_data():
    if not is_initialized():
        raise HTTPException(status_code=503, detail="Pipeline not initialized. POST /pipeline/run first.")


@router.get("/", summary="List campaigns with optional filters")
def get_campaigns(
    channel: Optional[str] = Query(None, description="Filter by channel"),
    market: Optional[str] = Query(None, description="Filter by market code"),
    product: Optional[str] = Query(None, description="Filter by product name"),
    min_roas: Optional[float] = Query(None, description="Minimum ROAS threshold"),
    limit: int = Query(100, le=1000),
):
    _require_data()
    filters = []
    if channel:
        filters.append(f"channel = '{channel}'")
    if market:
        filters.append(f"market = '{market}'")
    if product:
        filters.append(f"product ILIKE '%{product}%'")
    if min_roas is not None:
        filters.append(f"roas >= {min_roas}")

    where = "WHERE " + " AND ".join(filters) if filters else ""
    df = query_campaigns(f"SELECT * FROM campaigns {where} ORDER BY date DESC LIMIT {limit}")
    return df.to_dict(orient="records")


@router.get("/summary", summary="Aggregated KPIs by channel and market")
def get_summary():
    _require_data()
    sql = """
        SELECT
            channel,
            market,
            COUNT(*)                        AS campaigns,
            SUM(spend)                      AS total_spend,
            SUM(revenue)                    AS total_revenue,
            ROUND(AVG(roas), 2)             AS avg_roas,
            ROUND(AVG(ctr), 2)              AS avg_ctr,
            ROUND(AVG(conversion_rate), 2)  AS avg_cvr,
            SUM(conversions)                AS total_conversions,
            SUM(profit)                     AS total_profit
        FROM campaigns
        GROUP BY channel, market
        ORDER BY total_spend DESC
    """
    return query_campaigns(sql).to_dict(orient="records")


@router.get("/top", summary="Top performing campaigns by ROAS")
def get_top_campaigns(n: int = Query(10, le=50)):
    _require_data()
    df = query_campaigns(
        f"SELECT campaign_id, campaign_name, channel, market, spend, revenue, roas, roi, performance_tier "
        f"FROM campaigns ORDER BY roas DESC LIMIT {n}"
    )
    return df.to_dict(orient="records")


@router.get("/trend", summary="Weekly spend and revenue trend")
def get_trend():
    _require_data()
    sql = """
        SELECT
            month,
            SUM(spend)   AS total_spend,
            SUM(revenue) AS total_revenue,
            ROUND(AVG(roas), 2) AS avg_roas
        FROM campaigns
        GROUP BY month
        ORDER BY month
    """
    return query_campaigns(sql).to_dict(orient="records")
