"""Configuration loader - reads from data/config.yaml"""

import os
from pathlib import Path
from typing import Any

import yaml

BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent  # project root
DATA_DIR = BASE_DIR / "data"
CONFIG_PATH = DATA_DIR / "config.yaml"


def load_yaml(path: Path) -> dict[str, Any]:
    with open(path, "r") as f:
        return yaml.safe_load(f) or {}


def get_config() -> dict[str, Any]:
    if not CONFIG_PATH.exists():
        raise FileNotFoundError(f"Config file not found: {CONFIG_PATH}")
    return load_yaml(CONFIG_PATH)


def get_strategies() -> dict[str, Any]:
    path = DATA_DIR / "strategies.yaml"
    return load_yaml(path) if path.exists() else {"strategies": []}


def get_watchlists() -> dict[str, Any]:
    path = DATA_DIR / "watchlist.yaml"
    return load_yaml(path) if path.exists() else {"watchlists": []}


# Singleton config
_config: dict[str, Any] | None = None


def cfg() -> dict[str, Any]:
    global _config
    if _config is None:
        _config = get_config()
    return _config


# Convenience accessors
def app_cfg() -> dict[str, Any]:
    return cfg().get("app", {})


def db_cfg() -> dict[str, Any]:
    return cfg().get("database", {})


def email_cfg() -> dict[str, Any]:
    return cfg().get("email", {})


def broker_cfg(name: str) -> dict[str, Any]:
    return cfg().get("brokers", {}).get(name, {})


def trading_cfg() -> dict[str, Any]:
    return cfg().get("trading", {})


def tv_cfg() -> dict[str, Any]:
    return cfg().get("tradingview", {})
