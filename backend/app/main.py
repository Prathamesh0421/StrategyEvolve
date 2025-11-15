from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import get_settings
from app.core.database import engine, Base
from app.api import strategies, trades, evolution, market

settings = get_settings()

app = FastAPI(
    title="StrategyEvolve API",
    description="Self-evolving trading strategy agent API",
    version="1.0.0"
)


@app.on_event("startup")
async def startup_event():
    """Initialize database on startup."""
    # Import models to register them with Base
    from app.models import db_models
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    print("✓ Database tables initialized")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(strategies.router, prefix="/api/strategies", tags=["strategies"])
app.include_router(trades.router, prefix="/api/trades", tags=["trades"])
app.include_router(evolution.router, prefix="/api/evolution", tags=["evolution"])
app.include_router(market.router, prefix="/api/market", tags=["market"])


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "StrategyEvolve API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}
