"""Strategy management endpoints."""

import json

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ...core.config import get_strategies
from ...core.database import get_db
from ...models.trading import Strategy
from ...models.user import User
from ..deps import get_current_user

router = APIRouter(prefix="/strategies", tags=["Strategies"])


class StrategyCreateRequest(BaseModel):
    name: str
    strategy_id: str
    params: dict = {}
    mode: str = "demo"


class StrategyUpdateRequest(BaseModel):
    is_active: bool | None = None
    params: dict | None = None
    mode: str | None = None


@router.get("/available")
def list_available_strategies():
    cfg = get_strategies()
    return cfg.get("strategies", [])


@router.get("/")
def list_user_strategies(
    db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    strategies = db.query(Strategy).filter(Strategy.user_id == user.id).all()
    return [
        {
            "id": s.id,
            "name": s.name,
            "strategy_id": s.strategy_id,
            "params": json.loads(s.params) if s.params else {},
            "is_active": s.is_active,
            "mode": s.mode,
            "created_at": str(s.created_at),
        }
        for s in strategies
    ]


@router.post("/")
def create_strategy(
    req: StrategyCreateRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    strategy = Strategy(
        user_id=user.id,
        name=req.name,
        strategy_id=req.strategy_id,
        params=json.dumps(req.params),
        mode=req.mode,
    )
    db.add(strategy)
    db.commit()
    db.refresh(strategy)
    return {"id": strategy.id, "message": "Strategy created"}


@router.put("/{strategy_db_id}")
def update_strategy(
    strategy_db_id: int,
    req: StrategyUpdateRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    s = db.query(Strategy).filter(Strategy.id == strategy_db_id, Strategy.user_id == user.id).first()
    if not s:
        raise HTTPException(404, "Strategy not found")
    if req.is_active is not None:
        s.is_active = req.is_active
    if req.params is not None:
        s.params = json.dumps(req.params)
    if req.mode is not None:
        s.mode = req.mode
    db.commit()
    return {"message": "Strategy updated"}


@router.delete("/{strategy_db_id}")
def delete_strategy(
    strategy_db_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    s = db.query(Strategy).filter(Strategy.id == strategy_db_id, Strategy.user_id == user.id).first()
    if not s:
        raise HTTPException(404, "Strategy not found")
    db.delete(s)
    db.commit()
    return {"message": "Strategy deleted"}
