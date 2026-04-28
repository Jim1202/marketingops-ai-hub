import anthropic
from .prompts import SYSTEM_CONTENT_WRITER, MARKET_CONTEXT

_client = None

LANGUAGE_MAP = {
    "us": ("English (US)", "en-US"),
    "uk": ("English (UK)", "en-GB"),
    "de": ("German", "de-DE"),
    "es": ("Spanish (Castilian)", "es-ES"),
    "sg": ("English (Singapore)", "en-SG"),
    "ae": ("English (UAE)", "en-AE"),
}


def _get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic()
    return _client


def localize_content(
    source_content: str,
    source_market: str,
    target_markets: list[str],
) -> dict[str, dict]:
    """Localize marketing copy for multiple markets using Claude with prompt caching."""
    client = _get_client()
    results = {}

    for market in target_markets:
        if market == source_market:
            results[market] = {
                "market": market,
                "language": LANGUAGE_MAP.get(market, ("Original", ""))[0],
                "content": source_content,
                "note": "Source market — no localization applied.",
                "input_tokens": 0,
                "output_tokens": 0,
            }
            continue

        lang_name, lang_code = LANGUAGE_MAP.get(market, ("English", "en"))
        market_ctx = MARKET_CONTEXT.get(market, "")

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
                    "content": f"""Localize the following B2B marketing content for the **{market.upper()} market**.

**Source Content:**
{source_content}

**Target Language:** {lang_name} ({lang_code})
**Market Context:** {market_ctx}

Instructions:
- Translate to {lang_name} where applicable (DE → German, ES → Spanish; others stay in English but adapt tone)
- Adjust cultural references, idioms, and messaging priorities to fit the market
- Preserve the content structure and intent exactly
- Return only the localized content — no preamble, no explanations""",
                }
            ],
        )

        results[market] = {
            "market": market,
            "language": lang_name,
            "content": response.content[0].text.strip(),
            "input_tokens": response.usage.input_tokens,
            "output_tokens": response.usage.output_tokens,
            "cache_read_tokens": getattr(response.usage, "cache_read_input_tokens", 0),
        }

    return results
