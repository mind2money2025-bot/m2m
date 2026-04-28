"""Watchlist endpoints."""

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from ...core.config import get_watchlists
from ...models.user import User
from ..deps import get_current_user

router = APIRouter(prefix="/watchlist", tags=["Watchlist"])


@router.get("/")
def list_watchlists(user: User = Depends(get_current_user)):
    wl = get_watchlists()
    return wl.get("watchlists", [])


@router.get("/{name}")
def get_watchlist(name: str, user: User = Depends(get_current_user)):
    wl = get_watchlists()
    for w in wl.get("watchlists", []):
        if w.get("name", "").lower() == name.lower():
            return w
    return {"name": name, "symbols": []}
