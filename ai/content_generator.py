import json
import anthropic
from .prompts import SYSTEM_CONTENT_WRITER, CHANNEL_SPECS, MARKET_CONTEXT

_client = None


def _get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic()
    return _client


def generate_campaign_content(
    product: str,
    channel: str,
    market: str,
    campaign_goal: str,
    key_benefit: str,
) -> dict:
    """Generate channel-specific marketing copy using Claude with prompt caching."""
    client = _get_client()
    market_ctx = MARKET_CONTEXT.get(market, "Global B2B enterprise audience.")
    channel_spec = CHANNEL_SPECS.get(channel, {})

    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1024,
        system=[
            {
                "type": "text",
                "text": SYSTEM_CONTENT_WRITER,
                "cache_control": {"type": "ephemeral"},
            }
        ],
        messages=[
            {
                "role": "user",
                "content": f"""Generate marketing content for the following campaign:

**Product:** {product}
**Channel:** {channel}
**Target Market:** {market.upper()} — {market_ctx}
**Campaign Goal:** {campaign_goal}
**Key Benefit / Differentiator:** {key_benefit}

**Required Format (match these exact keys):**
{json.dumps(channel_spec, indent=2)}

Return a single valid JSON object with keys exactly matching the format above.
Add one extra key "optimization_tip" with a 1-sentence A/B testing suggestion.""",
            }
        ],
    )

    raw = response.content[0].text
    try:
        start, end = raw.find("{"), raw.rfind("}") + 1
        result = json.loads(raw[start:end])
    except Exception:
        result = {"raw_output": raw}

    result["_meta"] = {
        "model": response.model,
        "input_tokens": response.usage.input_tokens,
        "output_tokens": response.usage.output_tokens,
        "cache_read_tokens": getattr(response.usage, "cache_read_input_tokens", 0),
    }
    return result
