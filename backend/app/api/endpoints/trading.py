"""Trading endpoints - orders, positions, demo trading."""

import json
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ...core.config import trading_cfg
from ...core.database import get_db
from ...models.trading import DemoAccount, Order, Position, Trade
from ...models.user import User
from ..deps import get_current_user

router = APIRouter(prefix="/trading", tags=["Trading"])


class PlaceOrderRequest(BaseModel):
    symbol: str
    exchange: str = "NSE"
    order_type: str = "MARKET"
    side: str  # BUY or SELL
    quantity: int
    price: float = 0.0
    trigger_price: float = 0.0
    broker: str = "demo"
    strategy_id: str = "manual"
    mode: str = "demo"


class ClosePositionRequest(BaseModel):
    position_id: int
    price: float = 0.0


# ---- Demo Account ----

@router.get("/demo/account")
def get_demo_account(
    db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    account = db.query(DemoAccount).filter(DemoAccount.user_id == user.id).first()
    if not account:
        tcfg = trading_cfg()
        account = DemoAccount(
            user_id=user.id,
            balance=tcfg.get("demo_initial_balance", 1000000),
            initial_balance=tcfg.get("demo_initial_balance", 1000000),
        )
        db.add(account)
        db.commit()
        db.refresh(account)
    return {
        "id": account.id,
        "balance": account.balance,
        "initial_balance": account.initial_balance,
        "pnl": account.pnl,
        "pnl_pct": round(
            (account.pnl / account.initial_balance) * 100, 2
        ) if account.initial_balance else 0,
    }


@router.post("/demo/reset")
def reset_demo_account(
    db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    account = db.query(DemoAccount).filter(DemoAccount.user_id == user.id).first()
    if account:
        tcfg = trading_cfg()
        account.balance = tcfg.get("demo_initial_balance", 1000000)
        account.pnl = 0.0
        db.commit()
    # Close all open demo positions
    db.query(Position).filter(
        Position.user_id == user.id, Position.mode == "demo", Position.is_open == True
    ).update({"is_open": False})
    db.commit()
    return {"message": "Demo account reset"}


# ---- Orders ----

@router.post("/orders")
def place_order(
    req: PlaceOrderRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    order = Order(
        user_id=user.id,
        broker=req.broker,
        symbol=req.symbol.upper(),
        exchange=req.exchange.upper(),
        order_type=req.order_type.upper(),
        side=req.side.upper(),
        quantity=req.quantity,
        price=req.price,
        trigger_price=req.trigger_price,
        strategy_id=req.strategy_id,
        mode=req.mode,
        status="PENDING",
    )
    db.add(order)
    db.commit()
    db.refresh(order)

    # For demo mode, execute immediately
    if req.mode == "demo":
        _execute_demo_order(order, db, user)

    return {
        "order_id": order.id,
        "status": order.status,
        "message": f"Order placed: {req.side} {req.quantity} {req.symbol}",
    }


def _execute_demo_order(order: Order, db: Session, user: User):
    """Simulate order execution for demo trading."""
    import random

    # Simulate a price (in real mode, this comes from broker)
    sim_price = order.price if order.price > 0 else round(random.uniform(100, 5000), 2)

    order.status = "EXECUTED"
    order.executed_at = datetime.now(timezone.utc)
    order.price = sim_price

    # Create trade record
    trade = Trade(
        user_id=user.id,
        order_id=order.id,
        symbol=order.symbol,
        exchange=order.exchange,
        side=order.side,
        quantity=order.quantity,
        price=sim_price,
        broker="demo",
        strategy_id=order.strategy_id,
        mode="demo",
    )
    db.add(trade)

    # Update or create position
    existing = (
        db.query(Position)
        .filter(
            Position.user_id == user.id,
            Position.symbol == order.symbol,
            Position.mode == "demo",
            Position.is_open == True,
        )
        .first()
    )

    if existing:
        if existing.side == order.side:
            # Add to position
            total_cost = existing.avg_price * existing.quantity + sim_price * order.quantity
            existing.quantity += order.quantity
            existing.avg_price = total_cost / existing.quantity
        else:
            # Reduce or close position
            if order.quantity >= existing.quantity:
                pnl = (sim_price - existing.avg_price) * existing.quantity
                if existing.side == "SELL":
                    pnl = -pnl
                existing.is_open = False
                existing.pnl = pnl
                trade.pnl = pnl
                # Update demo account
                account = db.query(DemoAccount).filter(DemoAccount.user_id == user.id).first()
                if account:
                    account.balance += pnl
                    account.pnl += pnl
            else:
                pnl = (sim_price - existing.avg_price) * order.quantity
                if existing.side == "SELL":
                    pnl = -pnl
                existing.quantity -= order.quantity
                trade.pnl = pnl
                account = db.query(DemoAccount).filter(DemoAccount.user_id == user.id).first()
                if account:
                    account.balance += pnl
                    account.pnl += pnl
    else:
        pos = Position(
            user_id=user.id,
            symbol=order.symbol,
            exchange=order.exchange,
            side=order.side,
            quantity=order.quantity,
            avg_price=sim_price,
            current_price=sim_price,
            broker="demo",
            mode="demo",
        )
        db.add(pos)

    db.commit()


@router.get("/orders")
def get_orders(
    mode: str = "demo",
    limit: int = 50,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    orders = (
        db.query(Order)
        .filter(Order.user_id == user.id, Order.mode == mode)
        .order_by(Order.created_at.desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "id": o.id,
            "symbol": o.symbol,
            "exchange": o.exchange,
            "side": o.side,
            "order_type": o.order_type,
            "quantity": o.quantity,
            "price": o.price,
            "status": o.status,
            "broker": o.broker,
            "strategy_id": o.strategy_id,
            "created_at": str(o.created_at),
        }
        for o in orders
    ]


# ---- Positions ----

@router.get("/positions")
def get_positions(
    mode: str = "demo",
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    positions = (
        db.query(Position)
        .filter(Position.user_id == user.id, Position.mode == mode, Position.is_open == True)
        .all()
    )
    return [
        {
            "id": p.id,
            "symbol": p.symbol,
            "exchange": p.exchange,
            "side": p.side,
            "quantity": p.quantity,
            "avg_price": p.avg_price,
            "current_price": p.current_price,
            "pnl": p.pnl,
            "broker": p.broker,
        }
        for p in positions
    ]


@router.post("/positions/close")
def close_position(
    req: ClosePositionRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    pos = (
        db.query(Position)
        .filter(Position.id == req.position_id, Position.user_id == user.id, Position.is_open == True)
        .first()
    )
    if not pos:
        raise HTTPException(404, "Position not found")

    close_side = "SELL" if pos.side == "BUY" else "BUY"
    order_req = PlaceOrderRequest(
        symbol=pos.symbol,
        exchange=pos.exchange,
        side=close_side,
        quantity=pos.quantity,
        price=req.price,
        broker=pos.broker,
        mode=pos.mode,
    )
    return place_order(order_req, db, user)


# ---- Trades ----

@router.get("/trades")
def get_trades(
    mode: str = "demo",
    limit: int = 50,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    trades = (
        db.query(Trade)
        .filter(Trade.user_id == user.id, Trade.mode == mode)
        .order_by(Trade.created_at.desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "id": t.id,
            "symbol": t.symbol,
            "exchange": t.exchange,
            "side": t.side,
            "quantity": t.quantity,
            "price": t.price,
            "pnl": t.pnl,
            "broker": t.broker,
            "strategy_id": t.strategy_id,
            "created_at": str(t.created_at),
        }
        for t in trades
    ]
