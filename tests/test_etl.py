import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
import pytest
from etl.extract import extract_campaign_data
from etl.transform import transform_campaign_data


def test_extract_returns_dataframe():
    df = extract_campaign_data(days=30, n_records=50)
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 50


def test_extract_has_required_columns():
    df = extract_campaign_data(days=30, n_records=10)
    for col in ["campaign_id", "channel", "market", "spend", "revenue", "impressions", "clicks", "conversions"]:
        assert col in df.columns, f"Missing column: {col}"


def test_extract_no_negative_values():
    df = extract_campaign_data(days=30, n_records=100)
    assert (df["spend"] > 0).all()
    assert (df["impressions"] > 0).all()
    assert (df["clicks"] >= 0).all()


def test_transform_adds_kpi_columns():
    df = transform_campaign_data(extract_campaign_data(days=30, n_records=50))
    for col in ["ctr", "roas", "roi", "cpa", "cpc", "cpm", "profit", "performance_tier"]:
        assert col in df.columns, f"Missing KPI column: {col}"


def test_transform_roas_is_positive():
    df = transform_campaign_data(extract_campaign_data(days=30, n_records=100))
    assert (df["roas"] > 0).all()


def test_transform_ctr_within_bounds():
    df = transform_campaign_data(extract_campaign_data(days=30, n_records=100))
    assert (df["ctr"] >= 0).all()
    assert (df["ctr"] <= 100).all()


def test_transform_performance_tier_values():
    df = transform_campaign_data(extract_campaign_data(days=30, n_records=100))
    valid_tiers = {"Poor", "Average", "Good", "Excellent"}
    actual = set(df["performance_tier"].dropna().unique())
    assert actual.issubset(valid_tiers)
