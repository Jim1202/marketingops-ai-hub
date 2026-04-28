import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
from unittest.mock import patch, MagicMock
import json


def _make_mock_response(text: str):
    response = MagicMock()
    response.model = "claude-haiku-4-5-20251001"
    response.content = [MagicMock(text=text)]
    response.usage.input_tokens = 150
    response.usage.output_tokens = 80
    response.usage.cache_read_input_tokens = 100
    return response


def test_generate_content_returns_dict():
    from ai.content_generator import generate_campaign_content

    mock_content = json.dumps({
        "subject_line": "Cut Energy Costs by 30% This Quarter",
        "headline": "Smarter Buildings, Lower Bills",
        "body": "Deploy Smart Building Suite and watch operational costs drop.",
        "cta_button": "Book a Free Demo",
        "optimization_tip": "Test 'Cut Energy Costs' vs 'Reduce Energy Bills' in subject line."
    })

    with patch("ai.content_generator._get_client") as mock_factory:
        mock_client = MagicMock()
        mock_factory.return_value = mock_client
        mock_client.messages.create.return_value = _make_mock_response(mock_content)

        result = generate_campaign_content(
            product="Smart Building Suite",
            channel="email",
            market="us",
            campaign_goal="Lead generation",
            key_benefit="30% energy cost reduction",
        )

    assert isinstance(result, dict)
    assert "subject_line" in result
    assert "_meta" in result


def test_generate_content_includes_meta():
    from ai.content_generator import generate_campaign_content

    mock_content = '{"headline": "Test", "_meta": {}}'
    with patch("ai.content_generator._get_client") as mock_factory:
        mock_client = MagicMock()
        mock_factory.return_value = mock_client
        mock_client.messages.create.return_value = _make_mock_response(mock_content)

        result = generate_campaign_content("Product", "display_ad", "de", "Goal", "Benefit")

    assert "_meta" in result
    assert result["_meta"]["input_tokens"] == 150


def test_localize_content_returns_all_markets():
    from ai.localizer import localize_content

    with patch("ai.localizer._get_client") as mock_factory:
        mock_client = MagicMock()
        mock_factory.return_value = mock_client
        mock_client.messages.create.return_value = _make_mock_response("Localized content for market.")

        results = localize_content(
            source_content="Cut energy costs by 30% with Smart Building Suite.",
            source_market="us",
            target_markets=["uk", "de", "sg"],
        )

    assert set(results.keys()) == {"uk", "de", "sg"}
    for market, data in results.items():
        assert "content" in data
        assert "language" in data


def test_localize_skips_api_for_source_market():
    from ai.localizer import localize_content

    with patch("ai.localizer._get_client") as mock_factory:
        mock_client = MagicMock()
        mock_factory.return_value = mock_client

        results = localize_content(
            source_content="Test content.",
            source_market="us",
            target_markets=["us", "uk"],
        )

    assert results["us"]["note"] == "Source market — no localization applied."
    assert mock_client.messages.create.call_count == 1
