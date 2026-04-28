import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from etl.extract import extract_campaign_data
from etl.transform import transform_campaign_data
from etl.load import load_campaigns, query_campaigns, is_initialized
from ai.content_generator import generate_campaign_content
from ai.localizer import localize_content
from ai.prompts import CHANNEL_SPECS, MARKET_CONTEXT

st.set_page_config(
    page_title="MarketingOps AI Hub",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
[data-testid="stSidebar"] { background: #0d1b2a; }
[data-testid="stSidebar"] * { color: #e0e0e0 !important; }
.metric-card {
    background: #1a2744;
    border-radius: 12px;
    padding: 1.2rem 1.5rem;
    border-left: 4px solid #00d4aa;
    margin-bottom: 0.5rem;
}
.metric-label { font-size: 0.75rem; color: #8a9bba; text-transform: uppercase; letter-spacing: 0.08em; }
.metric-value { font-size: 2rem; font-weight: 700; color: #ffffff; }
.metric-delta { font-size: 0.8rem; color: #00d4aa; }
</style>
""", unsafe_allow_html=True)

PAGES = ["📊 Campaign Analytics", "✍️ AI Content Studio", "⚙️ Pipeline Manager"]
CHANNELS = list(CHANNEL_SPECS.keys())
MARKETS = list(MARKET_CONTEXT.keys())
PRODUCTS = ["Smart Building Suite", "Energy Management Pro", "Infrastructure Monitor", "IoT Connect Platform"]

with st.sidebar:
    st.markdown("## 🚀 MarketingOps AI Hub")
    st.markdown("---")
    page = st.radio("Navigate", PAGES, label_visibility="collapsed")
    st.markdown("---")
    st.markdown("**Stack**")
    st.markdown("- 🤖 Claude AI (Anthropic)\n- 🦆 DuckDB Warehouse\n- ⚡ FastAPI REST\n- 🔀 n8n Workflows")
    st.markdown("---")
    if st.button("🔄 Refresh Data"):
        st.cache_data.clear()
        st.rerun()


@st.cache_data(ttl=300)
def load_data() -> pd.DataFrame | None:
    if not is_initialized():
        return None
    return query_campaigns("SELECT * FROM campaigns")


# ─────────────────────────────────────────
# PAGE 1: CAMPAIGN ANALYTICS
# ─────────────────────────────────────────
if page == PAGES[0]:
    st.title("Campaign Analytics Dashboard")
    st.caption("Real-time view of global marketing performance across all channels and markets.")

    df = load_data()
    if df is None:
        st.warning("⚠️ No data loaded. Go to **Pipeline Manager** and click **Run Pipeline** first.")
        st.stop()

    df["date"] = pd.to_datetime(df["date"])

    # ── Filters ──────────────────────────
    with st.expander("🔍 Filters", expanded=False):
        col1, col2, col3 = st.columns(3)
        sel_channels = col1.multiselect("Channel", CHANNELS, default=CHANNELS)
        sel_markets = col2.multiselect("Market", MARKETS, default=MARKETS)
        date_range = col3.date_input(
            "Date Range",
            value=(df["date"].min().date(), df["date"].max().date()),
            min_value=df["date"].min().date(),
            max_value=df["date"].max().date(),
        )

    mask = (
        df["channel"].isin(sel_channels)
        & df["market"].isin(sel_markets)
        & (df["date"].dt.date >= date_range[0])
        & (df["date"].dt.date <= date_range[1])
    )
    fdf = df[mask]

    if fdf.empty:
        st.info("No campaigns match the selected filters.")
        st.stop()

    # ── KPI Cards ────────────────────────
    st.markdown("### Key Metrics")
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Spend", f"${fdf['spend'].sum():,.0f}")
    k2.metric("Total Revenue", f"${fdf['revenue'].sum():,.0f}")
    k3.metric("Avg ROAS", f"{fdf['roas'].mean():.2f}x")
    k4.metric("Total Conversions", f"{fdf['conversions'].sum():,}")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Campaigns", f"{len(fdf):,}")
    c2.metric("Avg CTR", f"{fdf['ctr'].mean():.2f}%")
    c3.metric("Avg CPA", f"${fdf['cpa'].mean():,.2f}")
    c4.metric("Total Profit", f"${fdf['profit'].sum():,.0f}")

    st.divider()

    # ── Charts Row 1 ─────────────────────
    left, right = st.columns(2)

    with left:
        st.subheader("Spend & Revenue by Channel")
        ch_agg = fdf.groupby("channel")[["spend", "revenue"]].sum().reset_index().sort_values("spend", ascending=True)
        fig = go.Figure()
        fig.add_bar(x=ch_agg["spend"], y=ch_agg["channel"], name="Spend", orientation="h", marker_color="#4e79a7")
        fig.add_bar(x=ch_agg["revenue"], y=ch_agg["channel"], name="Revenue", orientation="h", marker_color="#00d4aa")
        fig.update_layout(barmode="group", height=320, margin=dict(l=0, r=0, t=10, b=0), plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#e0e0e0", legend=dict(orientation="h"))
        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("ROAS by Market")
        mkt_agg = fdf.groupby("market")["roas"].mean().reset_index().sort_values("roas", ascending=False)
        fig2 = px.bar(mkt_agg, x="market", y="roas", color="roas", color_continuous_scale="teal", labels={"roas": "Avg ROAS", "market": "Market"}, height=320)
        fig2.update_layout(margin=dict(l=0, r=0, t=10, b=0), plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#e0e0e0", showlegend=False, coloraxis_showscale=False)
        fig2.add_hline(y=2.5, line_dash="dash", line_color="#ff6b6b", annotation_text="Target ROAS (2.5x)")
        st.plotly_chart(fig2, use_container_width=True)

    # ── Charts Row 2 ─────────────────────
    left2, right2 = st.columns(2)

    with left2:
        st.subheader("Monthly Revenue Trend")
        trend = fdf.groupby("month")[["spend", "revenue"]].sum().reset_index().sort_values("month")
        fig3 = go.Figure()
        fig3.add_scatter(x=trend["month"], y=trend["revenue"], mode="lines+markers", name="Revenue", line=dict(color="#00d4aa", width=2))
        fig3.add_scatter(x=trend["month"], y=trend["spend"], mode="lines+markers", name="Spend", line=dict(color="#4e79a7", width=2, dash="dot"))
        fig3.update_layout(height=300, margin=dict(l=0, r=0, t=10, b=0), plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="#e0e0e0", legend=dict(orientation="h"))
        st.plotly_chart(fig3, use_container_width=True)

    with right2:
        st.subheader("Performance Tier Distribution")
        tier_counts = fdf["performance_tier"].value_counts().reset_index()
        tier_counts.columns = ["tier", "count"]
        colors = {"Excellent": "#00d4aa", "Good": "#4e79a7", "Average": "#f4a261", "Poor": "#ff6b6b"}
        tier_counts["color"] = tier_counts["tier"].map(colors)
        fig4 = px.pie(tier_counts, names="tier", values="count", color="tier", color_discrete_map=colors, height=300, hole=0.45)
        fig4.update_layout(margin=dict(l=0, r=0, t=10, b=0), paper_bgcolor="rgba(0,0,0,0)", font_color="#e0e0e0", legend=dict(orientation="h"))
        st.plotly_chart(fig4, use_container_width=True)

    # ── Market × Channel Heatmap ──────────
    st.subheader("ROAS Heatmap — Market × Channel")
    pivot = fdf.pivot_table(values="roas", index="market", columns="channel", aggfunc="mean").round(2)
    fig5 = px.imshow(pivot, color_continuous_scale="teal", aspect="auto", text_auto=True, labels=dict(color="Avg ROAS"))
    fig5.update_layout(height=280, margin=dict(l=0, r=0, t=10, b=0), paper_bgcolor="rgba(0,0,0,0)", font_color="#e0e0e0")
    st.plotly_chart(fig5, use_container_width=True)

    # ── Top Campaigns Table ───────────────
    st.subheader("Top 15 Campaigns by ROAS")
    top = fdf.nlargest(15, "roas")[["campaign_name", "channel", "market", "spend", "revenue", "roas", "roi", "performance_tier"]]
    top["spend"] = top["spend"].map("${:,.0f}".format)
    top["revenue"] = top["revenue"].map("${:,.0f}".format)
    top["roas"] = top["roas"].map("{:.2f}x".format)
    top["roi"] = top["roi"].map("{:.1f}%".format)
    st.dataframe(top.reset_index(drop=True), use_container_width=True)


# ─────────────────────────────────────────
# PAGE 2: AI CONTENT STUDIO
# ─────────────────────────────────────────
elif page == PAGES[1]:
    st.title("AI Content Studio")
    st.caption("Generate and localize enterprise marketing copy across channels and global markets using Claude AI.")

    tab1, tab2 = st.tabs(["✨ Generate Content", "🌍 Localize Existing Copy"])

    with tab1:
        st.markdown("#### Campaign Brief")
        col1, col2 = st.columns([1, 1])
        with col1:
            product = st.selectbox("Product", PRODUCTS)
            channel = st.selectbox("Channel", CHANNELS)
        with col2:
            market = st.selectbox("Target Market", MARKETS, format_func=lambda m: f"{m.upper()} — {MARKET_CONTEXT[m][:40]}...")
            campaign_goal = st.text_input("Campaign Goal", placeholder="e.g. Generate Q2 pipeline for EMEA enterprise")

        key_benefit = st.text_area("Key Benefit / Differentiator", placeholder="e.g. Reduces energy costs by up to 30% within the first 12 months of deployment", height=80)

        if st.button("⚡ Generate Content", type="primary", disabled=not (campaign_goal and key_benefit)):
            with st.spinner("Claude is writing your copy..."):
                try:
                    result = generate_campaign_content(product, channel, market, campaign_goal, key_benefit)
                    meta = result.pop("_meta", {})

                    st.success("Content generated!")
                    st.markdown("#### Generated Copy")
                    for key, value in result.items():
                        if key != "optimization_tip":
                            st.markdown(f"**{key.replace('_', ' ').title()}**")
                            st.info(value)

                    if "optimization_tip" in result:
                        st.markdown("**💡 A/B Testing Tip**")
                        st.info(result["optimization_tip"])

                    with st.expander("Token Usage"):
                        st.json(meta)
                except Exception as e:
                    st.error(f"Generation failed: {e}\n\nEnsure ANTHROPIC_API_KEY is set in your `.env` file.")

    with tab2:
        st.markdown("#### Source Content")
        source_content = st.text_area(
            "Paste your marketing copy here",
            height=200,
            placeholder="Paste your English marketing copy here. It will be adapted for each selected market...",
        )
        source_market = st.selectbox("Source Market", MARKETS, key="src_mkt")
        target_markets = st.multiselect("Localize For", [m for m in MARKETS if m != source_market], default=[m for m in MARKETS if m != source_market][:3])

        if st.button("🌍 Localize Now", type="primary", disabled=not (source_content and target_markets)):
            with st.spinner(f"Localizing for {len(target_markets)} markets..."):
                try:
                    results = localize_content(source_content, source_market, target_markets)
                    st.success("Localization complete!")

                    cols = st.columns(min(len(results), 3))
                    for i, (market_code, data) in enumerate(results.items()):
                        with cols[i % len(cols)]:
                            flag_map = {"us": "🇺🇸", "uk": "🇬🇧", "de": "🇩🇪", "es": "🇪🇸", "sg": "🇸🇬", "ae": "🇦🇪"}
                            st.markdown(f"**{flag_map.get(market_code, '')} {data['language']}**")
                            st.text_area(f"{market_code.upper()}", value=data["content"], height=200, key=f"loc_{market_code}")
                            if data.get("input_tokens"):
                                st.caption(f"↑{data['input_tokens']} ↓{data['output_tokens']} tokens")
                except Exception as e:
                    st.error(f"Localization failed: {e}\n\nEnsure ANTHROPIC_API_KEY is set in your `.env` file.")


# ─────────────────────────────────────────
# PAGE 3: PIPELINE MANAGER
# ─────────────────────────────────────────
elif page == PAGES[2]:
    st.title("Pipeline Manager")
    st.caption("Run and monitor the marketing data ETL pipeline. Extracts mock campaign data, computes KPIs, and loads to DuckDB.")

    # ── Status card ───────────────────────
    st.markdown("### Pipeline Status")
    if is_initialized():
        row = query_campaigns(
            "SELECT COUNT(*) AS records, MAX(loaded_at) AS last_run, MIN(date) AS date_from, MAX(date) AS date_to FROM campaigns"
        ).iloc[0]
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Status", "✅ Healthy")
        c2.metric("Records", f"{int(row['records']):,}")
        c3.metric("Last Run", pd.to_datetime(row["last_run"]).strftime("%Y-%m-%d %H:%M"))
        c4.metric("Date Range", f"{str(row['date_from'])[:10]} → {str(row['date_to'])[:10]}")
    else:
        st.info("Pipeline not yet initialized. Run it below to load data.")

    st.divider()

    # ── Run controls ──────────────────────
    st.markdown("### Run Pipeline")
    st.markdown("""
    The pipeline follows a standard **Extract → Transform → Load** pattern:

    | Stage | Description |
    |-------|-------------|
    | **Extract** | Generates realistic mock campaign performance data using configurable parameters |
    | **Transform** | Calculates KPIs: CTR, CVR, CPC, CPM, CPA, ROAS, ROI, profit, performance tier |
    | **Load** | Writes to DuckDB using Snowflake-compatible SQL (drop-in for production Snowflake) |
    """)

    col_a, col_b = st.columns([1, 3])
    days = col_a.slider("Days of history", 30, 365, 90, step=30)
    col_b.markdown(f"**Estimated records:** ~{days * 3:,} campaign entries across 5 channels × 6 markets")

    if st.button("▶ Run ETL Pipeline", type="primary"):
        with st.spinner("Running pipeline..."):
            import time
            t0 = time.time()
            raw = extract_campaign_data(days=days)
            transformed = transform_campaign_data(raw)
            count = load_campaigns(transformed)
            elapsed = round(time.time() - t0, 2)
            st.cache_data.clear()

        st.success(f"✅ Pipeline complete — {count:,} records loaded in {elapsed}s")
        st.balloons()

    st.divider()

    # ── Data preview ──────────────────────
    if is_initialized():
        st.markdown("### Warehouse Preview")
        preview_df = query_campaigns(
            "SELECT campaign_id, campaign_name, channel, market, date, spend, revenue, roas, roi, performance_tier "
            "FROM campaigns ORDER BY date DESC LIMIT 25"
        )
        st.dataframe(preview_df, use_container_width=True)

        st.markdown("### Schema")
        schema_df = query_campaigns("DESCRIBE campaigns")
        st.dataframe(schema_df[["column_name", "column_type"]], use_container_width=True)
