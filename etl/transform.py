import pandas as pd
import numpy as np


def transform_campaign_data(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate KPIs and enrich raw campaign data."""
    df = df.copy()

    df["ctr"] = (df["clicks"] / df["impressions"].clip(lower=1) * 100).round(2)
    df["conversion_rate"] = (df["conversions"] / df["clicks"].clip(lower=1) * 100).round(2)
    df["cpa"] = (df["spend"] / df["conversions"].clip(lower=1)).round(2)
    df["cpc"] = (df["spend"] / df["clicks"].clip(lower=1)).round(2)
    df["cpm"] = (df["spend"] / df["impressions"].clip(lower=1) * 1000).round(2)
    df["roas"] = (df["revenue"] / df["spend"].clip(lower=0.01)).round(2)
    df["roi"] = ((df["revenue"] - df["spend"]) / df["spend"].clip(lower=0.01) * 100).round(1)
    df["profit"] = (df["revenue"] - df["spend"]).round(2)

    df["performance_tier"] = pd.cut(
        df["roas"],
        bins=[0, 1.5, 2.5, 4.0, float("inf")],
        labels=["Poor", "Average", "Good", "Excellent"],
    )

    df["date"] = pd.to_datetime(df["date"])
    df["month"] = df["date"].dt.to_period("M").astype(str)
    df["week"] = df["date"].dt.isocalendar().week.astype(int)
    df["day_of_week"] = df["date"].dt.day_name()

    return df
