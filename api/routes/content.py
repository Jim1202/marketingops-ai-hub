from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List
from ai.content_generator import generate_campaign_content
from ai.localizer import localize_content
from ai.prompts import CHANNEL_SPECS, MARKET_CONTEXT

router = APIRouter()

VALID_CHANNELS = list(CHANNEL_SPECS.keys())
VALID_MARKETS = list(MARKET_CONTEXT.keys())


class ContentRequest(BaseModel):
    product: str = Field(..., example="Smart Building Suite")
    channel: str = Field(..., example="email")
    market: str = Field(..., example="us")
    campaign_goal: str = Field(..., example="Generate qualified leads for Q1 pipeline")
    key_benefit: str = Field(..., example="Reduces energy costs by up to 30% in the first year")


class LocalizeRequest(BaseModel):
    source_content: str = Field(..., description="The marketing copy to localize")
    source_market: str = Field(..., example="us")
    target_markets: List[str] = Field(..., example=["uk", "de", "sg"])


@router.post("/generate", summary="Generate AI marketing content for a channel and market")
def generate_content(req: ContentRequest):
    if req.channel not in VALID_CHANNELS:
        raise HTTPException(400, f"Invalid channel. Choose from: {VALID_CHANNELS}")
    if req.market not in VALID_MARKETS:
        raise HTTPException(400, f"Invalid market. Choose from: {VALID_MARKETS}")

    result = generate_campaign_content(
        product=req.product,
        channel=req.channel,
        market=req.market,
        campaign_goal=req.campaign_goal,
        key_benefit=req.key_benefit,
    )
    return {"status": "success", "request": req.model_dump(), "content": result}


@router.post("/localize", summary="Localize existing copy across multiple markets")
def localize(req: LocalizeRequest):
    invalid = [m for m in req.target_markets if m not in VALID_MARKETS]
    if invalid:
        raise HTTPException(400, f"Invalid markets: {invalid}. Valid: {VALID_MARKETS}")

    result = localize_content(
        source_content=req.source_content,
        source_market=req.source_market,
        target_markets=req.target_markets,
    )
    return {"status": "success", "localizations": result}


@router.get("/channels", summary="List supported channels and their format specs")
def list_channels():
    return CHANNEL_SPECS


@router.get("/markets", summary="List supported markets and their context")
def list_markets():
    return MARKET_CONTEXT
