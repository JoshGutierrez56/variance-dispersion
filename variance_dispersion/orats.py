"""Bounded ORATS adapter and implied-variance dispersion snapshot.

This module is separate from the educational card game.  It creates a market
research input, not a backtest or a claim of executable returns.
"""
from __future__ import annotations

from dataclasses import dataclass
import os
import re
import time
from typing import Iterable, Mapping

import pandas as pd
import requests


BASE_URL = "https://api.orats.io/datav2"
SUMMARY_ENDPOINT = "/hist/summaries"
TOKEN_ENV = "ORATS_API_TOKEN"
_TICKER = re.compile(r"^[A-Z][A-Z0-9.-]{0,11}$")


@dataclass(frozen=True)
class ORATSSummaryRequest:
    tickers: tuple[str, ...]
    trade_date: str

    @classmethod
    def create(cls, tickers: Iterable[str], trade_date: str) -> "ORATSSummaryRequest":
        clean = tuple(dict.fromkeys(str(t).strip().upper() for t in tickers))
        if not clean or len(clean) > 100:
            raise ValueError("ORATS request requires 1-100 tickers")
        if any(not _TICKER.fullmatch(ticker) for ticker in clean):
            raise ValueError("ticker contains unsupported characters")
        date = pd.Timestamp(trade_date).date().isoformat()
        return cls(clean, date)


def normalize_iv(value) -> float:
    numeric = float(value)
    if not 0 < numeric <= 500.0:
        raise ValueError(f"invalid implied volatility: {value!r}")
    return numeric / 100.0 if numeric > 1.0 else numeric


class ORATSClient:
    def __init__(self, token: str | None = None, session=None, min_interval: float = 0.26):
        self._token = token or os.environ.get(TOKEN_ENV) or os.environ.get("ORATS_TOKEN")
        if not self._token:
            raise RuntimeError(f"set {TOKEN_ENV} locally before a live ORATS request")
        self._session = session or requests.Session()
        self._min_interval = min_interval
        self._last_request = 0.0

    def _get(self, endpoint: str, params: Mapping[str, str]) -> list[dict]:
        elapsed = time.monotonic() - self._last_request
        if elapsed < self._min_interval:
            time.sleep(self._min_interval - elapsed)
        try:
            response = self._session.get(
                f"{BASE_URL}{endpoint}",
                params={**params, "token": self._token},
                timeout=30,
            )
        except requests.RequestException:
            raise RuntimeError("ORATS request failed before a response was received") from None
        self._last_request = time.monotonic()
        if response.status_code == 401:
            raise RuntimeError("ORATS authentication failed")
        if not response.ok:
            raise RuntimeError(f"ORATS request failed with HTTP {response.status_code}")
        payload = response.json()
        data = payload.get("data", [])
        if not isinstance(data, list):
            raise ValueError("ORATS response data is not a list")
        return data

    def fetch_summaries(self, request: ORATSSummaryRequest) -> pd.DataFrame:
        rows = []
        for start in range(0, len(request.tickers), 10):
            batch = request.tickers[start : start + 10]
            rows.extend(self._get(SUMMARY_ENDPOINT, {
                "ticker": ",".join(batch),
                "tradeDate": request.trade_date,
            }))
        return normalize_summaries(pd.DataFrame(rows), request)


def normalize_summaries(rows: pd.DataFrame, request: ORATSSummaryRequest) -> pd.DataFrame:
    required = {"ticker", "tradeDate", "iv30d"}
    missing = required.difference(rows.columns)
    if missing:
        raise ValueError(f"ORATS summaries missing columns: {sorted(missing)}")
    frame = rows.copy()
    frame["ticker"] = frame["ticker"].astype(str).str.upper()
    frame = frame[frame["ticker"].isin(request.tickers)]
    frame["tradeDate"] = pd.to_datetime(frame["tradeDate"], errors="raise").dt.date.astype(str)
    frame = frame[frame["tradeDate"] == request.trade_date]
    frame["iv30d_decimal"] = frame["iv30d"].map(normalize_iv)
    if frame.duplicated(["ticker", "tradeDate"]).any():
        raise ValueError("duplicate ORATS ticker/date summaries")
    return frame[["ticker", "tradeDate", "iv30d", "iv30d_decimal"]].sort_values("ticker").reset_index(drop=True)


def dispersion_snapshot(
    summaries: pd.DataFrame,
    index_ticker: str,
    constituent_weights: Mapping[str, float],
) -> dict:
    """Compute a transparent IV-squared spread; no P&L or execution claim."""
    index_ticker = index_ticker.upper()
    indexed = summaries.set_index("ticker")
    if index_ticker not in indexed.index:
        raise ValueError(f"missing index summary: {index_ticker}")
    clean_weights = {str(t).upper(): float(w) for t, w in constituent_weights.items() if float(w) > 0}
    if not clean_weights:
        raise ValueError("constituent weights are empty")
    missing = [ticker for ticker in clean_weights if ticker not in indexed.index]
    if missing:
        raise ValueError(f"missing constituent summaries: {missing}")
    weight_total = sum(clean_weights.values())
    weights = {ticker: value / weight_total for ticker, value in clean_weights.items()}
    constituent_variance = sum(
        weight * float(indexed.loc[ticker, "iv30d_decimal"]) ** 2
        for ticker, weight in weights.items()
    )
    index_variance = float(indexed.loc[index_ticker, "iv30d_decimal"]) ** 2
    return {
        "data_boundary": "ORATS historical summary snapshot; not an executable dispersion return",
        "trade_date": str(indexed.loc[index_ticker, "tradeDate"]),
        "index_ticker": index_ticker,
        "constituents": len(weights),
        "constituent_weight_coverage": round(weight_total, 8),
        "weighted_constituent_implied_variance": constituent_variance,
        "index_implied_variance": index_variance,
        "implied_variance_spread": constituent_variance - index_variance,
        "formula": "sum(normalized_weight_i * iv30d_i^2) - iv30d_index^2",
    }
