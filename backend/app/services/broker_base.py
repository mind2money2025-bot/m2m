"""Base broker interface."""

from abc import ABC, abstractmethod
from typing import Any


class BaseBroker(ABC):
    def __init__(self, account):
        self.account = account

    @abstractmethod
    def authenticate(self) -> bool:
        ...

    @abstractmethod
    def place_order(
        self,
        symbol: str,
        exchange: str,
        side: str,
        quantity: int,
        order_type: str,
        price: float,
    ) -> dict[str, Any]:
        ...

    @abstractmethod
    def get_positions(self) -> list[dict]:
        ...

    @abstractmethod
    def get_order_book(self) -> list[dict]:
        ...

    @abstractmethod
    def get_ltp(self, symbol: str, exchange: str) -> float:
        ...

    @abstractmethod
    def cancel_order(self, order_id: str) -> dict:
        ...
