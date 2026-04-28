"""M2M Trading Platform - Main Application Entry Point (v0.0.1)"""

import logging
import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .api.endpoints import admin, auth, backtest, brokers, strategies, trading, tradingview, watchlist
from .core.config import app_cfg
from .core.database import init_db

# Configure logging
log_cfg = {"level": "INFO", "format": "%(asctime)s [%(levelname)s] %(name)s: %(message)s"}
logging.basicConfig(**log_cfg)
logger = logging.getLogger(__name__)

# Ensure data and log directories exist
BASE_DIR = Path(__file__).resolve().parent.parent.parent
(BASE_DIR / "data").mkdir(exist_ok=True)
(BASE_DIR / "logs").mkdir(exist_ok=True)


def create_app() -> FastAPI:
    cfg = app_cfg()
    app = FastAPI(
        title=cfg.get("name", "M2M Trading Platform"),
        version=cfg.get("version", "v0.0.1"),
        description="Automated Demo Trading, Backtesting & Real Trading on NSE Exchange",
        docs_url="/api/docs",
        redoc_url="/api/redoc",
    )

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # API routes
    prefix = "/api/v1"
    app.include_router(auth.router, prefix=prefix)
    app.include_router(admin.router, prefix=prefix)
    app.include_router(trading.router, prefix=prefix)
    app.include_router(brokers.router, prefix=prefix)
    app.include_router(backtest.router, prefix=prefix)
    app.include_router(strategies.router, prefix=prefix)
    app.include_router(tradingview.router, prefix=prefix)
    app.include_router(watchlist.router, prefix=prefix)

    @app.get("/api/health")
    def health():
        return {"status": "ok", "version": cfg.get("version", "v0.0.1")}

    @app.get("/api/version")
    def version():
        return {
            "version": cfg.get("version", "v0.0.1"),
            "name": cfg.get("name", "M2M Trading Platform"),
        }

    @app.on_event("startup")
    def on_startup():
        logger.info("M2M Trading Platform %s starting...", cfg.get("version", "v0.0.1"))
        init_db()
        _create_default_admin()
        logger.info("Database initialized. Server ready on port %s", cfg.get("port", 9901))

    # Serve frontend static files (must be last - catch-all)
    frontend_dist = BASE_DIR / "frontend" / "dist"
    if frontend_dist.exists():
        app.mount("/", StaticFiles(directory=str(frontend_dist), html=True), name="frontend")

    return app


def _create_default_admin():
    """Create a default admin user if none exists."""
    from sqlalchemy.orm import Session
    from .core.database import SessionLocal
    from .core.security import hash_password
    from .models.user import User

    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.is_admin == True).first()
        if not admin:
            admin = User(
                email="admin@m2mtrading.app",
                username="admin",
                hashed_password=hash_password("admin123"),
                full_name="System Admin",
                is_active=True,
                is_admin=True,
                is_verified=True,
            )
            db.add(admin)
            db.commit()
            logger.info("Default admin created: admin@m2mtrading.app / admin123")
    finally:
        db.close()


app = create_app()
