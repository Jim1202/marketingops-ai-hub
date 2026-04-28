import duckdb
import pandas as pd
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "data" / "warehouse.duckdb"

DDL = """
CREATE TABLE IF NOT EXISTS campaigns (
    campaign_id     VARCHAR,
    campaign_name   VARCHAR,
    channel         VARCHAR,
    market          VARCHAR,
    product         VARCHAR,
    campaign_type   VARCHAR,
    date            DATE,
    impressions     BIGINT,
    clicks          BIGINT,
    conversions     BIGINT,
    spend           DOUBLE,
    revenue         DOUBLE,
    ctr             DOUBLE,
    conversion_rate DOUBLE,
    cpa             DOUBLE,
    cpc             DOUBLE,
    cpm             DOUBLE,
    roas            DOUBLE,
    roi             DOUBLE,
    profit          DOUBLE,
    performance_tier VARCHAR,
    month           VARCHAR,
    week            INTEGER,
    day_of_week     VARCHAR,
    loaded_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
"""


def get_connection() -> duckdb.DuckDBPyConnection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return duckdb.connect(str(DB_PATH))


def load_campaigns(df: pd.DataFrame) -> int:
    with get_connection() as conn:
        conn.execute(DDL)
        conn.execute("DELETE FROM campaigns")
        conn.execute("INSERT INTO campaigns SELECT *, CURRENT_TIMESTAMP FROM df")
        count = conn.execute("SELECT COUNT(*) FROM campaigns").fetchone()[0]
    return count


def query_campaigns(sql: str = "SELECT * FROM campaigns") -> pd.DataFrame:
    with get_connection() as conn:
        return conn.execute(sql).df()


def is_initialized() -> bool:
    try:
        with get_connection() as conn:
            count = conn.execute("SELECT COUNT(*) FROM campaigns").fetchone()[0]
        return count > 0
    except Exception:
        return False
