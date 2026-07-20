"""Dry-run by default; --live performs one bounded ORATS summary request."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from variance_dispersion.orats import ORATSClient, ORATSSummaryRequest, TOKEN_ENV


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--trade-date", default="2024-01-31")
    args = parser.parse_args()
    request = ORATSSummaryRequest.create(["SPY"], args.trade_date)
    result = {
        "connection_attempted": False,
        "provider": "ORATS",
        "token_env": TOKEN_ENV,
        "endpoint": "/hist/summaries",
        "bounded_probe": {"tickers": list(request.tickers), "trade_date": request.trade_date},
    }
    if args.live:
        rows = ORATSClient().fetch_summaries(request)
        result.update({
            "connection_attempted": True,
            "connection_succeeded": True,
            "rows": int(len(rows)),
            "required_fields_valid": not rows.empty,
        })
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
