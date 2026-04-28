"""Shoonya (Finvasia) broker integration."""

import logging
from typing import Any

import httpx

from ..core.config import broker_cfg
from .broker_base import BaseBroker

logger = logging.getLogger(__name__)


class ShoonyaBroker(BaseBroker):
    def __init__(self, account):
        super().__init__(account)
        self.cfg = broker_cfg("shoonya")
        self.base_url = self.cfg.get("base_url", "https://api.shoonya.com")
        self.session_token = account.access_token or ""

    def authenticate(self) -> bool:
        try:
            payload = {
                "apkversion": "1.0.0",
                "uid": self.cfg.get("user_id", ""),
                "pwd": self.cfg.get("password", ""),
                "factor2": self.cfg.get("totp_secret", ""),
                "vc": self.cfg.get("vendor_code", ""),
                "appkey": self.account.api_key or self.cfg.get("api_key", ""),
                "imei": self.cfg.get("imei", ""),
                "source": "API",
            }
            with httpx.Client() as client:
                resp = client.post(f"{self.base_url}/NorenWClientTP/QuickAuth", json=payload)
                data = resp.json()
                if data.get("stat") == "Ok":
                    self.session_token = data.get("susertoken", "")
                    return True
            return False
        except Exception as e:
            logger.error("Shoonya auth failed: %s", e)
            return False

    def _headers(self) -> dict:
        return {"Authorization": f"Bearer {self.session_token}"}

    def place_order(
        self, symbol: str, exchange: str, side: str, quantity: int,
        order_type: str, price: float,
    ) -> dict[str, Any]:
        try:
            payload = {
                "uid": self.cfg.get("user_id", ""),
                "actid": self.cfg.get("user_id", ""),
                "exch": exchange,
                "tsym": symbol,
                "qty": str(quantity),
                "prc": str(price),
                "prd": "I",
                "trantype": "B" if side == "BUY" else "S",
                "prctyp": "MKT" if order_type == "MARKET" else "LMT",
                "ret": "DAY",
            }
            with httpx.Client() as client:
                resp = client.post(
                    f"{self.base_url}/NorenWClientTP/PlaceOrder",
                    json=payload,
                    headers=self._headers(),
                )
                return resp.json()
        except Exception as e:
            logger.error("Shoonya order failed: %s", e)
            return {"status": "error", "message": str(e)}

    def get_positions(self) -> list[dict]:
        try:
            with httpx.Client() as client:
                resp = client.post(
                    f"{self.base_url}/NorenWClientTP/PositionBook",
                    json={"uid": self.cfg.get("user_id", ""), "actid": self.cfg.get("user_id", "")},
                    headers=self._headers(),
                )
                return resp.json() if isinstance(resp.json(), list) else []
        except Exception:
            return []

    def get_order_book(self) -> list[dict]:
        try:
            with httpx.Client() as client:
                resp = client.post(
                    f"{self.base_url}/NorenWClientTP/OrderBook",
                    json={"uid": self.cfg.get("user_id", "")},
                    headers=self._headers(),
                )
                return resp.json() if isinstance(resp.json(), list) else []
        except Exception:
            return []

    def get_ltp(self, symbol: str, exchange: str) -> float:
        try:
            with httpx.Client() as client:
                resp = client.post(
                    f"{self.base_url}/NorenWClientTP/GetQuotes",
                    json={"uid": self.cfg.get("user_id", ""), "exch": exchange, "token": symbol},
                    headers=self._headers(),
                )
                data = resp.json()
                return float(data.get("lp", 0))
        except Exception:
            return 0.0

    def cancel_order(self, order_id: str) -> dict:
        try:
            with httpx.Client() as client:
                resp = client.post(
                    f"{self.base_url}/NorenWClientTP/CancelOrder",
                    json={"uid": self.cfg.get("user_id", ""), "norenordno": order_id},
                    headers=self._headers(),
                )
                return resp.json()
        except Exception as e:
            return {"status": "error", "message": str(e)}
