"""TradingView webhook endpoint for automated signals."""

import logging

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ...core.config import tv_cfg
from ...core.database import get_db

router = APIRouter(prefix="/tradingview", tags=["TradingView"])
logger = logging.getLogger(__name__)


class TVSignal(BaseModel):
    secret: str = ""
    action: str  # BUY, SELL
    symbol: str
    exchange: str = "NSE"
    quantity: int = 1
    price: float = 0.0
    strategy: str = "tradingview"
    order_type: str = "MARKET"


@router.post("/webhook")
async def tradingview_webhook(signal: TVSignal, db: Session = Depends(get_db)):
    cfg = tv_cfg()
    expected_secret = cfg.get("webhook_secret", "")

    if expected_secret and signal.secret != expected_secret:
        raise HTTPException(403, "Invalid webhook secret")

    logger.info(
        "TradingView signal: %s %s %s qty=%d",
        signal.action, signal.symbol, signal.exchange, signal.quantity,
    )

    # Store signal for processing
    return {
        "status": "received",
        "action": signal.action,
        "symbol": signal.symbol,
        "exchange": signal.exchange,
        "quantity": signal.quantity,
        "message": f"Signal received: {signal.action} {signal.symbol}",
    }


@router.get("/config")
def get_tv_config():
    cfg = tv_cfg()
    return {
        "webhook_url": "/api/v1/tradingview/webhook",
        "allowed_ips": cfg.get("allowed_ips", []),
        "instructions": (
            "Configure TradingView alerts to send POST requests to "
            "your-server:9901/api/v1/tradingview/webhook with JSON body: "
            '{"secret": "your-secret", "action": "BUY", "symbol": "RELIANCE", '
            '"exchange": "NSE", "quantity": 10}'
        ),
    }
