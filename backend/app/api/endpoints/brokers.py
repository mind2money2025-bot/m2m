"""Broker integration endpoints - Shoonya, Upstox, TradeMartonline."""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ...core.config import broker_cfg
from ...core.database import get_db
from ...models.trading import BrokerAccount
from ...models.user import User
from ...services.broker_shoonya import ShoonyaBroker
from ...services.broker_upstox import UpstoxBroker
from ...services.broker_trademartonline import TradeMartonlineBroker
from ..deps import get_current_user

router = APIRouter(prefix="/brokers", tags=["Brokers"])

BROKER_MAP = {
    "shoonya": ShoonyaBroker,
    "upstox": UpstoxBroker,
    "trademartonline": TradeMartonlineBroker,
}


class BrokerConnectRequest(BaseModel):
    broker_name: str
    api_key: str = ""
    api_secret: str = ""
    extra_params: dict = {}


class BrokerOrderRequest(BaseModel):
    broker_name: str
    symbol: str
    exchange: str = "NSE"
    side: str
    quantity: int
    order_type: str = "MARKET"
    price: float = 0.0


@router.get("/")
def list_brokers(
    db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    accounts = db.query(BrokerAccount).filter(BrokerAccount.user_id == user.id).all()
    available = []
    for name in ["shoonya", "upstox", "trademartonline"]:
        bcfg = broker_cfg(name)
        connected = next((a for a in accounts if a.broker_name == name), None)
        available.append({
            "name": name,
            "enabled": bcfg.get("enabled", False),
            "connected": connected is not None and connected.is_active,
            "account_id": connected.id if connected else None,
        })
    return available


@router.post("/connect")
def connect_broker(
    req: BrokerConnectRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if req.broker_name not in BROKER_MAP:
        raise HTTPException(400, f"Unsupported broker: {req.broker_name}")

    # Save or update broker account
    account = (
        db.query(BrokerAccount)
        .filter(
            BrokerAccount.user_id == user.id,
            BrokerAccount.broker_name == req.broker_name,
        )
        .first()
    )
    if not account:
        account = BrokerAccount(
            user_id=user.id,
            broker_name=req.broker_name,
            api_key=req.api_key,
            api_secret=req.api_secret,
        )
        db.add(account)
    else:
        account.api_key = req.api_key or account.api_key
        account.api_secret = req.api_secret or account.api_secret

    account.is_active = True
    db.commit()
    db.refresh(account)

    return {"message": f"Connected to {req.broker_name}", "account_id": account.id}


@router.post("/disconnect/{broker_name}")
def disconnect_broker(
    broker_name: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    account = (
        db.query(BrokerAccount)
        .filter(
            BrokerAccount.user_id == user.id,
            BrokerAccount.broker_name == broker_name,
        )
        .first()
    )
    if account:
        account.is_active = False
        account.access_token = ""
        db.commit()
    return {"message": f"Disconnected from {broker_name}"}


@router.post("/order")
def place_broker_order(
    req: BrokerOrderRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if req.broker_name not in BROKER_MAP:
        raise HTTPException(400, f"Unsupported broker: {req.broker_name}")

    account = (
        db.query(BrokerAccount)
        .filter(
            BrokerAccount.user_id == user.id,
            BrokerAccount.broker_name == req.broker_name,
            BrokerAccount.is_active == True,
        )
        .first()
    )
    if not account:
        raise HTTPException(400, f"Not connected to {req.broker_name}")

    broker_class = BROKER_MAP[req.broker_name]
    broker = broker_class(account)

    result = broker.place_order(
        symbol=req.symbol,
        exchange=req.exchange,
        side=req.side,
        quantity=req.quantity,
        order_type=req.order_type,
        price=req.price,
    )
    return result


@router.get("/upstox/callback")
def upstox_callback(code: str, db: Session = Depends(get_db)):
    """OAuth callback for Upstox."""
    return {"message": "Authorization code received", "code": code}
