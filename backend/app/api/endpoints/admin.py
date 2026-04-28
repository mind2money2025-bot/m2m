"""Admin panel endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ...core.database import get_db
from ...core.security import hash_password
from ...models.trading import (
    BacktestResult,
    BrokerAccount,
    DemoAccount,
    Order,
    Position,
    Strategy,
    Trade,
)
from ...models.user import User
from ..deps import get_admin_user

router = APIRouter(prefix="/admin", tags=["Admin"])


class UserUpdateRequest(BaseModel):
    is_active: bool | None = None
    is_admin: bool | None = None
    is_verified: bool | None = None


@router.get("/dashboard")
def admin_dashboard(
    db: Session = Depends(get_db), admin: User = Depends(get_admin_user)
):
    total_users = db.query(User).count()
    active_users = db.query(User).filter(User.is_active == True).count()
    total_orders = db.query(Order).count()
    total_trades = db.query(Trade).count()
    open_positions = db.query(Position).filter(Position.is_open == True).count()
    total_strategies = db.query(Strategy).count()
    total_backtests = db.query(BacktestResult).count()
    broker_accounts = db.query(BrokerAccount).count()

    return {
        "total_users": total_users,
        "active_users": active_users,
        "total_orders": total_orders,
        "total_trades": total_trades,
        "open_positions": open_positions,
        "total_strategies": total_strategies,
        "total_backtests": total_backtests,
        "broker_accounts": broker_accounts,
    }


@router.get("/users")
def list_users(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user),
):
    users = db.query(User).offset(skip).limit(limit).all()
    return [
        {
            "id": u.id,
            "email": u.email,
            "username": u.username,
            "full_name": u.full_name,
            "is_active": u.is_active,
            "is_admin": u.is_admin,
            "is_verified": u.is_verified,
            "created_at": str(u.created_at),
        }
        for u in users
    ]


@router.put("/users/{user_id}")
def update_user(
    user_id: int,
    req: UserUpdateRequest,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(404, "User not found")
    if req.is_active is not None:
        user.is_active = req.is_active
    if req.is_admin is not None:
        user.is_admin = req.is_admin
    if req.is_verified is not None:
        user.is_verified = req.is_verified
    db.commit()
    return {"message": "User updated"}


@router.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(404, "User not found")
    user.is_active = False
    db.commit()
    return {"message": "User deactivated"}


@router.get("/orders")
def list_all_orders(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user),
):
    orders = db.query(Order).order_by(Order.created_at.desc()).offset(skip).limit(limit).all()
    return [
        {
            "id": o.id,
            "user_id": o.user_id,
            "symbol": o.symbol,
            "exchange": o.exchange,
            "side": o.side,
            "quantity": o.quantity,
            "price": o.price,
            "status": o.status,
            "mode": o.mode,
            "broker": o.broker,
            "created_at": str(o.created_at),
        }
        for o in orders
    ]


@router.get("/trades")
def list_all_trades(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user),
):
    trades = db.query(Trade).order_by(Trade.created_at.desc()).offset(skip).limit(limit).all()
    return [
        {
            "id": t.id,
            "user_id": t.user_id,
            "symbol": t.symbol,
            "side": t.side,
            "quantity": t.quantity,
            "price": t.price,
            "pnl": t.pnl,
            "mode": t.mode,
            "broker": t.broker,
            "created_at": str(t.created_at),
        }
        for t in trades
    ]


@router.get("/positions")
def list_all_positions(
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user),
):
    positions = db.query(Position).filter(Position.is_open == True).all()
    return [
        {
            "id": p.id,
            "user_id": p.user_id,
            "symbol": p.symbol,
            "side": p.side,
            "quantity": p.quantity,
            "avg_price": p.avg_price,
            "current_price": p.current_price,
            "pnl": p.pnl,
            "mode": p.mode,
            "broker": p.broker,
        }
        for p in positions
    ]
