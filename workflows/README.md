# n8n Workflow Definitions

## Importing into n8n

1. Open your n8n instance
2. Go to **Workflows** → **Import from File**
3. Select the desired `.json` file

## Workflows

### `campaign_sync.json` — Hourly ETL Trigger
Runs the ETL pipeline every hour, fetches aggregated campaign KPIs, and computes a rolled-up performance summary. Uses conditional branching to handle pipeline errors gracefully.

### `content_distribution.json` — AI Content Generation & Multi-Market Localization
Exposes a webhook endpoint that accepts a campaign brief, generates channel-specific copy via the AI Hub API, localizes it for all 6 markets in parallel, and returns a distribution report with per-market asset IDs.

## Prerequisites
- MarketingOps AI Hub API running on `http://localhost:8000`
- n8n instance (local or cloud)
- `ANTHROPIC_API_KEY` configured in the API service
