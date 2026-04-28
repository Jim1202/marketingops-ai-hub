from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes import campaigns, content, pipeline

app = FastAPI(
    title="MarketingOps AI Hub",
    description="AI-powered marketing automation, ETL pipeline, and content generation platform.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(campaigns.router, prefix="/campaigns", tags=["Campaigns"])
app.include_router(content.router, prefix="/content", tags=["AI Content"])
app.include_router(pipeline.router, prefix="/pipeline", tags=["Pipeline"])


@app.get("/health", tags=["System"])
def health():
    return {"status": "ok", "service": "MarketingOps AI Hub", "version": "1.0.0"}
