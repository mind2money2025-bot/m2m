"""Upstox broker integration."""

import logging
from typing import Any

import httpx

from ..core.config import broker_cfg
from .broker_base import BaseBroker

logger = logging.getLogger(__name__)


class UpstoxBroker(BaseBroker):
    def __init__(self, account):
        super().__init__(account)
        self.cfg = broker_cfg("upstox")
        self.base_url = self.cfg.get("base_url", "https://api.upstox.com/v2")
        self.access_token = account.access_token or ""

    def _headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    def authenticate(self) -> bool:
        logger.info("Upstox uses OAuth2. Redirect user to auth URL.")
        return bool(self.access_token)

    def get_auth_url(self) -> str:
        api_key = self.account.api_key or self.cfg.get("api_key", "")
        redirect = self.cfg.get("redirect_uri", "")
        return (
            f"https://api.upstox.com/v2/login/authorization/dialog"
            f"?response_type=code&client_id={api_key}&redirect_uri={redirect}"
        )

    def exchange_code(self, code: str) -> str:
        try:
            payload = {
                "code": code,
                "client_id": self.account.api_key or self.cfg.get("api_key", ""),
                "client_secret": self.account.api_secret or self.cfg.get("api_secret", ""),
                "redirect_uri": self.cfg.get("redirect_uri", ""),
                "grant_type": "authorization_code",
            }
            with httpx.Client() as client:
                resp = client.post(f"{self.base_url}/login/authorization/token", data=payload)
                data = resp.json()
                self.access_token = data.get("access_token", "")
                return self.access_token
        except Exception as e:
            logger.error("Upstox token exchange failed: %s", e)
            return ""

    def place_order(
        self, symbol: str, exchange: str, side: str, quantity: int,
        order_type: str, price: float,
    ) -> dict[str, Any]:
        try:
            payload = {
                "quantity": quantity,
                "product": "I",
                "validity": "DAY",
                "price": price,
                "instrument_token": f"{exchange}|{symbol}",
                "order_type": order_type,
                "transaction_type": side,
                "disclosed_quantity": 0,
                "trigger_price": 0,
                "is_amo": False,
            }
            with httpx.Client() as client:
                resp = client.post(
                    f"{self.base_url}/order/place",
                    json=payload,
                    headers=self._headers(),
                )
                return resp.json()
        except Exception as e:
            logger.error("Upstox order failed: %s", e)
            return {"status": "error", "message": str(e)}

    def get_positions(self) -> list[dict]:
        try:
            with httpx.Client() as client:
                resp = client.get(f"{self.base_url}/portfolio/short-term-positions", headers=self._headers())
                data = resp.json()
                return data.get("data", [])
        except Exception:
            return []

    def get_order_book(self) -> list[dict]:
        try:
            with httpx.Client() as client:
                resp = client.get(f"{self.base_url}/order/retrieve-all", headers=self._headers())
                data = resp.json()
                return data.get("data", [])
        except Exception:
            return []

    def get_ltp(self, symbol: str, exchange: str) -> float:
        try:
            instrument = f"{exchange}|{symbol}"
            with httpx.Client() as client:
                resp = client.get(
                    f"{self.base_url}/market-quote/ltp",
                    params={"instrument_key": instrument},
                    headers=self._headers(),
                )
                data = resp.json()
                return float(data.get("data", {}).get(instrument, {}).get("last_price", 0))
        except Exception:
            return 0.0

    def cancel_order(self, order_id: str) -> dict:
        try:
            with httpx.Client() as client:
                resp = client.delete(
                    f"{self.base_url}/order/cancel",
                    params={"order_id": order_id},
                    headers=self._headers(),
                )
                return resp.json()
        except Exception as e:
            return {"status": "error", "message": str(e)}
