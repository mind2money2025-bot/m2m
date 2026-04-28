"""TradeMartonline broker integration."""

import logging
from typing import Any

import httpx

from ..core.config import broker_cfg
from .broker_base import BaseBroker

logger = logging.getLogger(__name__)


class TradeMartonlineBroker(BaseBroker):
    def __init__(self, account):
        super().__init__(account)
        self.cfg = broker_cfg("trademartonline")
        self.base_url = self.cfg.get("base_url", "https://api.trademartonline.com")
        self.session_token = account.access_token or ""

    def _headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.session_token}",
            "Content-Type": "application/json",
        }

    def authenticate(self) -> bool:
        try:
            payload = {
                "api_key": self.account.api_key or self.cfg.get("api_key", ""),
                "api_secret": self.account.api_secret or self.cfg.get("api_secret", ""),
                "user_id": self.cfg.get("user_id", ""),
                "password": self.cfg.get("password", ""),
            }
            with httpx.Client() as client:
                resp = client.post(f"{self.base_url}/auth/login", json=payload)
                data = resp.json()
                if data.get("status") == "success":
                    self.session_token = data.get("token", "")
                    return True
            return False
        except Exception as e:
            logger.error("TradeMartonline auth failed: %s", e)
            return False

    def place_order(
        self, symbol: str, exchange: str, side: str, quantity: int,
        order_type: str, price: float,
    ) -> dict[str, Any]:
        try:
            payload = {
                "symbol": symbol,
                "exchange": exchange,
                "transaction_type": side,
                "quantity": quantity,
                "order_type": order_type,
                "price": price,
                "product": "MIS",
                "validity": "DAY",
            }
            with httpx.Client() as client:
                resp = client.post(
                    f"{self.base_url}/orders/place",
                    json=payload,
                    headers=self._headers(),
                )
                return resp.json()
        except Exception as e:
            logger.error("TradeMartonline order failed: %s", e)
            return {"status": "error", "message": str(e)}

    def get_positions(self) -> list[dict]:
        try:
            with httpx.Client() as client:
                resp = client.get(f"{self.base_url}/portfolio/positions", headers=self._headers())
                data = resp.json()
                return data.get("data", [])
        except Exception:
            return []

    def get_order_book(self) -> list[dict]:
        try:
            with httpx.Client() as client:
                resp = client.get(f"{self.base_url}/orders", headers=self._headers())
                data = resp.json()
                return data.get("data", [])
        except Exception:
            return []

    def get_ltp(self, symbol: str, exchange: str) -> float:
        try:
            with httpx.Client() as client:
                resp = client.get(
                    f"{self.base_url}/market/quote",
                    params={"symbol": symbol, "exchange": exchange},
                    headers=self._headers(),
                )
                data = resp.json()
                return float(data.get("data", {}).get("ltp", 0))
        except Exception:
            return 0.0

    def cancel_order(self, order_id: str) -> dict:
        try:
            with httpx.Client() as client:
                resp = client.delete(
                    f"{self.base_url}/orders/{order_id}",
                    headers=self._headers(),
                )
                return resp.json()
        except Exception as e:
            return {"status": "error", "message": str(e)}
