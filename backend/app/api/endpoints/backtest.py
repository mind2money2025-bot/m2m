"""Backtesting endpoints."""

import json
from datetime import datetime, timezone

import numpy as np
import pandas as pd
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ...core.database import get_db
from ...models.trading import BacktestResult
from ...models.user import User
from ..deps import get_current_user

router = APIRouter(prefix="/backtest", tags=["Backtesting"])


class BacktestRequest(BaseModel):
    strategy_id: str
    symbol: str
    exchange: str = "NSE"
    start_date: str  # YYYY-MM-DD
    end_date: str
    initial_capital: float = 1000000.0
    params: dict = {}


class BacktestSummary(BaseModel):
    id: int
    strategy_id: str
    symbol: str
    start_date: str
    end_date: str
    initial_capital: float
    final_capital: float
    total_return_pct: float
    total_trades: int
    winning_trades: int
    losing_trades: int
    max_drawdown: float
    sharpe_ratio: float


def _generate_mock_prices(symbol: str, start: str, end: str) -> pd.DataFrame:
    """Generate synthetic price data for backtesting demo."""
    dates = pd.date_range(start=start, end=end, freq="B")
    np.random.seed(hash(symbol) % 2**31)
    base_price = np.random.uniform(500, 3000)
    returns = np.random.normal(0.0005, 0.02, len(dates))
    prices = base_price * np.cumprod(1 + returns)
    return pd.DataFrame({
        "date": dates,
        "open": prices * np.random.uniform(0.99, 1.0, len(dates)),
        "high": prices * np.random.uniform(1.0, 1.02, len(dates)),
        "low": prices * np.random.uniform(0.98, 1.0, len(dates)),
        "close": prices,
        "volume": np.random.randint(100000, 5000000, len(dates)),
    })


def _run_sma_crossover(df: pd.DataFrame, params: dict) -> dict:
    fast = params.get("fast_period", 9)
    slow = params.get("slow_period", 21)
    df["sma_fast"] = df["close"].rolling(window=fast).mean()
    df["sma_slow"] = df["close"].rolling(window=slow).mean()
    df = df.dropna().reset_index(drop=True)

    trades = []
    position = None

    for i in range(1, len(df)):
        if df["sma_fast"].iloc[i] > df["sma_slow"].iloc[i] and df["sma_fast"].iloc[i - 1] <= df["sma_slow"].iloc[i - 1]:
            if position is None:
                position = {"side": "BUY", "price": df["close"].iloc[i], "date": str(df["date"].iloc[i])}
        elif df["sma_fast"].iloc[i] < df["sma_slow"].iloc[i] and df["sma_fast"].iloc[i - 1] >= df["sma_slow"].iloc[i - 1]:
            if position is not None:
                pnl = df["close"].iloc[i] - position["price"]
                trades.append({**position, "exit_price": df["close"].iloc[i], "pnl": pnl, "exit_date": str(df["date"].iloc[i])})
                position = None

    return {"trades": trades}


def _run_rsi_reversal(df: pd.DataFrame, params: dict) -> dict:
    period = params.get("period", 14)
    overbought = params.get("overbought", 70)
    oversold = params.get("oversold", 30)

    delta = df["close"].diff()
    gain = delta.where(delta > 0, 0).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / loss.replace(0, np.inf)
    df["rsi"] = 100 - (100 / (1 + rs))
    df = df.dropna().reset_index(drop=True)

    trades = []
    position = None

    for i in range(1, len(df)):
        if df["rsi"].iloc[i] < oversold and position is None:
            position = {"side": "BUY", "price": df["close"].iloc[i], "date": str(df["date"].iloc[i])}
        elif df["rsi"].iloc[i] > overbought and position is not None:
            pnl = df["close"].iloc[i] - position["price"]
            trades.append({**position, "exit_price": df["close"].iloc[i], "pnl": pnl, "exit_date": str(df["date"].iloc[i])})
            position = None

    return {"trades": trades}


STRATEGY_RUNNERS = {
    "sma_crossover": _run_sma_crossover,
    "rsi_reversal": _run_rsi_reversal,
}


@router.post("/run", response_model=BacktestSummary)
def run_backtest(
    req: BacktestRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if req.strategy_id not in STRATEGY_RUNNERS:
        raise HTTPException(400, f"Unknown strategy: {req.strategy_id}. Available: {list(STRATEGY_RUNNERS.keys())}")

    df = _generate_mock_prices(req.symbol, req.start_date, req.end_date)
    if df.empty:
        raise HTTPException(400, "No data for the given date range")

    result = STRATEGY_RUNNERS[req.strategy_id](df, req.params)
    trades = result.get("trades", [])

    winning = [t for t in trades if t["pnl"] > 0]
    losing = [t for t in trades if t["pnl"] <= 0]

    total_pnl = sum(t["pnl"] for t in trades)
    quantity = int(req.initial_capital / df["close"].iloc[0]) if len(df) > 0 else 1
    scaled_pnl = total_pnl * quantity
    final_capital = req.initial_capital + scaled_pnl
    return_pct = (scaled_pnl / req.initial_capital) * 100

    # Calculate max drawdown
    equity_curve = [req.initial_capital]
    for t in trades:
        equity_curve.append(equity_curve[-1] + t["pnl"] * quantity)
    peak = equity_curve[0]
    max_dd = 0
    for eq in equity_curve:
        if eq > peak:
            peak = eq
        dd = (peak - eq) / peak * 100
        if dd > max_dd:
            max_dd = dd

    # Sharpe ratio (annualized)
    if trades:
        daily_returns = [t["pnl"] / df["close"].mean() for t in trades]
        sharpe = (np.mean(daily_returns) / np.std(daily_returns) * np.sqrt(252)) if np.std(daily_returns) > 0 else 0
    else:
        sharpe = 0

    bt = BacktestResult(
        user_id=user.id,
        strategy_id=req.strategy_id,
        symbol=req.symbol,
        exchange=req.exchange,
        start_date=req.start_date,
        end_date=req.end_date,
        initial_capital=req.initial_capital,
        final_capital=round(final_capital, 2),
        total_trades=len(trades),
        winning_trades=len(winning),
        losing_trades=len(losing),
        max_drawdown=round(max_dd, 2),
        sharpe_ratio=round(float(sharpe), 2),
        total_return_pct=round(return_pct, 2),
        params=json.dumps(req.params),
        result_data=json.dumps({"trades": trades[:100]}),
    )
    db.add(bt)
    db.commit()
    db.refresh(bt)

    return BacktestSummary(
        id=bt.id,
        strategy_id=bt.strategy_id,
        symbol=bt.symbol,
        start_date=bt.start_date,
        end_date=bt.end_date,
        initial_capital=bt.initial_capital,
        final_capital=bt.final_capital,
        total_return_pct=bt.total_return_pct,
        total_trades=bt.total_trades,
        winning_trades=bt.winning_trades,
        losing_trades=bt.losing_trades,
        max_drawdown=bt.max_drawdown,
        sharpe_ratio=bt.sharpe_ratio,
    )


@router.get("/results")
def get_backtest_results(
    limit: int = 20,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    results = (
        db.query(BacktestResult)
        .filter(BacktestResult.user_id == user.id)
        .order_by(BacktestResult.created_at.desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "id": r.id,
            "strategy_id": r.strategy_id,
            "symbol": r.symbol,
            "start_date": r.start_date,
            "end_date": r.end_date,
            "initial_capital": r.initial_capital,
            "final_capital": r.final_capital,
            "total_return_pct": r.total_return_pct,
            "total_trades": r.total_trades,
            "winning_trades": r.winning_trades,
            "losing_trades": r.losing_trades,
            "max_drawdown": r.max_drawdown,
            "sharpe_ratio": r.sharpe_ratio,
            "created_at": str(r.created_at),
        }
        for r in results
    ]


@router.get("/results/{result_id}")
def get_backtest_detail(
    result_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    r = (
        db.query(BacktestResult)
        .filter(BacktestResult.id == result_id, BacktestResult.user_id == user.id)
        .first()
    )
    if not r:
        raise HTTPException(404, "Backtest result not found")
    return {
        "id": r.id,
        "strategy_id": r.strategy_id,
        "symbol": r.symbol,
        "start_date": r.start_date,
        "end_date": r.end_date,
        "initial_capital": r.initial_capital,
        "final_capital": r.final_capital,
        "total_return_pct": r.total_return_pct,
        "total_trades": r.total_trades,
        "winning_trades": r.winning_trades,
        "losing_trades": r.losing_trades,
        "max_drawdown": r.max_drawdown,
        "sharpe_ratio": r.sharpe_ratio,
        "params": json.loads(r.params) if r.params else {},
        "trades": json.loads(r.result_data).get("trades", []) if r.result_data else [],
    }
