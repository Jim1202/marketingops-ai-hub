import pandas as pd
import numpy as np
from faker import Faker
from datetime import datetime, timedelta
import random

fake = Faker()
random.seed(42)
np.random.seed(42)

CHANNELS = ["email", "social_media", "display_ad", "search", "content_marketing"]
MARKETS = ["us", "uk", "de", "es", "sg", "ae"]
PRODUCTS = [
    "Smart Building Suite",
    "Energy Management Pro",
    "Infrastructure Monitor",
    "IoT Connect Platform",
]
CAMPAIGN_TYPES = ["awareness", "consideration", "conversion", "retention"]


def extract_campaign_data(days: int = 90, n_records: int = 300) -> pd.DataFrame:
    """Generate realistic mock campaign performance data."""
    records = []
    start_date = datetime.now() - timedelta(days=days)

    channel_weights = {"search": 0.30, "email": 0.25, "social_media": 0.20, "display_ad": 0.15, "content_marketing": 0.10}
    market_weights = {"us": 0.35, "uk": 0.20, "de": 0.15, "sg": 0.15, "es": 0.10, "ae": 0.05}

    for i in range(n_records):
        channel = random.choices(list(channel_weights), weights=list(channel_weights.values()))[0]
        market = random.choices(list(market_weights), weights=list(market_weights.values()))[0]
        product = random.choice(PRODUCTS)
        campaign_type = random.choice(CAMPAIGN_TYPES)
        date = start_date + timedelta(days=random.randint(0, days - 1))

        base_impressions = {"search": 50000, "email": 20000, "social_media": 150000, "display_ad": 300000, "content_marketing": 25000}
        impressions = int(np.random.lognormal(np.log(base_impressions[channel]), 0.6))

        ctr_ranges = {"search": (0.03, 0.09), "email": (0.15, 0.35), "social_media": (0.01, 0.04), "display_ad": (0.005, 0.015), "content_marketing": (0.02, 0.06)}
        ctr = random.uniform(*ctr_ranges[channel])
        clicks = max(1, int(impressions * ctr))

        cvr = random.uniform(0.01, 0.12)
        conversions = max(0, int(clicks * cvr))

        cpm_ranges = {"search": (15, 45), "email": (5, 20), "social_media": (8, 30), "display_ad": (3, 12), "content_marketing": (10, 25)}
        cpm = random.uniform(*cpm_ranges[channel])
        spend = round((impressions / 1000) * cpm, 2)
        revenue = round(spend * random.uniform(1.2, 7.0), 2)

        records.append({
            "campaign_id": f"CAMP-{str(i + 1).zfill(4)}",
            "campaign_name": f"{product} — {channel.replace('_', ' ').title()} {market.upper()} {campaign_type.title()}",
            "channel": channel,
            "market": market,
            "product": product,
            "campaign_type": campaign_type,
            "date": date.strftime("%Y-%m-%d"),
            "impressions": impressions,
            "clicks": clicks,
            "conversions": conversions,
            "spend": spend,
            "revenue": revenue,
        })

    return pd.DataFrame(records)
