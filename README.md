# MarketingOps AI Hub

> An end-to-end marketing automation platform combining ETL pipelines, AI-powered content generation, multi-market localization, and real-time analytics — built for global B2B enterprise marketing operations.

---

## Overview

MarketingOps AI Hub is a production-grade reference architecture for modern marketing technology stacks. It demonstrates how automation, data engineering, and generative AI can work together to:

- **Automate** campaign data ingestion and KPI computation via a Python ETL pipeline
- **Analyze** performance across 5 channels × 6 markets in an interactive analytics dashboard
- **Generate** channel-specific marketing copy using Claude AI with enterprise-grade prompt design
- **Localize** content for US, UK, DE, ES, SG, and AE markets at scale
- **Orchestrate** workflows via n8n automation definitions

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     n8n Workflows                        │
│   campaign_sync.json   │   content_distribution.json    │
└──────────────┬──────────────────────────┬───────────────┘
               │ HTTP                      │ Webhook
               ▼                           ▼
┌──────────────────────────────────────────────────────────┐
│                  FastAPI REST API (:8000)                 │
│   /campaigns   │   /content   │   /pipeline              │
└───────┬────────────────┬──────────────┬──────────────────┘
        │                │              │
        ▼                ▼              ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐
│  DuckDB      │  │  Claude AI   │  │  ETL Pipeline        │
│  Warehouse   │  │  (Anthropic) │  │  Extract → Transform │
│  (Snowflake- │  │  Haiku 4.5   │  │  → Load              │
│  compatible) │  │  + Caching   │  │                      │
└──────────────┘  └──────────────┘  └──────────────────────┘
        │
        ▼
┌──────────────────────────────────────────────────────────┐
│              Streamlit Dashboard (:8501)                  │
│  Campaign Analytics  │  AI Content Studio  │  Pipeline   │
└──────────────────────────────────────────────────────────┘
```

---

## Key Features

| Layer | Capability | Technology |
|-------|-----------|------------|
| **Automation** | Hourly ETL scheduling, webhook-triggered content distribution | n8n, Python |
| **Data Pipeline** | Extract → Transform → Load with 12+ computed KPIs | pandas, DuckDB |
| **AI Content** | Channel-specific copy generation with prompt caching | Claude Haiku 4.5, Anthropic SDK |
| **Localization** | 6-market adaptation (EN-US, EN-GB, DE, ES, EN-SG, EN-AE) | Claude + market context system |
| **Analytics** | Interactive KPI dashboards, ROAS heatmap, trend analysis | Streamlit, Plotly |
| **REST API** | Documented endpoints for all operations | FastAPI, Pydantic |
| **Testing** | Unit tests with mocked AI calls, ETL data quality checks | pytest |

---

## Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Add your ANTHROPIC_API_KEY to .env
```

### 3. Run the ETL pipeline

```bash
make pipeline
# → Loaded 300 records into DuckDB warehouse
```

### 4. Start the Streamlit dashboard

```bash
make dashboard
# → Opens at http://localhost:8501
```

### 5. Start the REST API (optional)

```bash
make api
# → Docs at http://localhost:8000/docs
```

---

## API Reference

### Pipeline

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/pipeline/run?days=90` | Run full ETL pipeline |
| `GET` | `/pipeline/status` | Pipeline health + metadata |
| `GET` | `/pipeline/preview` | First N rows of warehouse |

### Campaigns

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/campaigns/` | List campaigns (filterable) |
| `GET` | `/campaigns/summary` | KPIs grouped by channel × market |
| `GET` | `/campaigns/top` | Top campaigns by ROAS |
| `GET` | `/campaigns/trend` | Monthly spend/revenue trend |

### AI Content

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/content/generate` | Generate channel-specific copy |
| `POST` | `/content/localize` | Localize copy for target markets |
| `GET` | `/content/channels` | Available channels + format specs |
| `GET` | `/content/markets` | Supported markets + context |

**Generate content example:**

```bash
curl -X POST http://localhost:8000/content/generate \
  -H "Content-Type: application/json" \
  -d '{
    "product": "Smart Building Suite",
    "channel": "email",
    "market": "de",
    "campaign_goal": "Drive Q2 enterprise demos in DACH",
    "key_benefit": "Reduces building energy costs by up to 30% in year one"
  }'
```

---

## Project Structure

```
marketingops-ai-hub/
├── etl/                  # Data pipeline
│   ├── extract.py        # Mock data generation (Faker + numpy)
│   ├── transform.py      # KPI computation (pandas)
│   └── load.py           # DuckDB warehouse operations
├── ai/                   # AI content layer
│   ├── prompts.py        # System prompts, channel specs, market context
│   ├── content_generator.py  # Claude content generation + prompt caching
│   └── localizer.py      # Multi-market localization
├── api/                  # REST API
│   ├── main.py           # FastAPI app
│   └── routes/           # campaigns, content, pipeline
├── dashboard/
│   └── app.py            # Streamlit analytics + content UI
├── workflows/            # n8n workflow definitions (importable JSON)
│   ├── campaign_sync.json
│   └── content_distribution.json
├── tests/
│   ├── test_etl.py       # Data pipeline unit tests
│   └── test_ai.py        # AI module tests (mocked API calls)
└── Makefile              # Common commands
```

---

## Tech Stack

- **AI**: [Anthropic Claude](https://anthropic.com) (Haiku 4.5) with prompt caching
- **Data Warehouse**: [DuckDB](https://duckdb.org) (Snowflake-compatible SQL)
- **ETL**: Python, pandas, NumPy, Faker
- **API**: FastAPI, Pydantic, Uvicorn
- **Dashboard**: Streamlit, Plotly
- **Automation**: n8n workflow definitions
- **Testing**: pytest, unittest.mock

---

## Supported Markets

| Code | Language | Market Context |
|------|----------|---------------|
| `us` | English (US) | ROI-first, direct, competitive-edge messaging |
| `uk` | English (UK) | Reliability, long-term partnership, credibility |
| `de` | German | Technical precision, quality, formal tone |
| `es` | Spanish | Relationship-driven, warm, partnership-focused |
| `sg` | English (SG) | Innovation, smart-city, APAC growth narrative |
| `ae` | English (UAE) | Scale, prestige, Vision 2030 alignment |

---

## Running Tests

```bash
make test
# or
pytest tests/ -v
```

Tests cover ETL data quality (7 assertions) and AI module behavior with mocked API calls (4 scenarios). No live API calls required for testing.
