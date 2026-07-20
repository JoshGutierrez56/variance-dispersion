"""Build an ignored local ORATS implied-variance dispersion snapshot."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from variance_dispersion.orats import ORATSClient, ORATSSummaryRequest, dispersion_snapshot


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--trade-date", required=True)
    parser.add_argument("--index", default="SPY")
    parser.add_argument("--weights", type=Path, required=True,
                        help="CSV with ticker,weight; must be point-in-time and user-authorized")
    parser.add_argument("--output", type=Path, default=Path("data/private/orats_dispersion_snapshot.json"))
    args = parser.parse_args()
    weights_frame = pd.read_csv(args.weights)
    if not {"ticker", "weight"}.issubset(weights_frame.columns):
        raise SystemExit("weights CSV requires ticker and weight columns")
    weights = dict(zip(weights_frame["ticker"], weights_frame["weight"]))
    request = ORATSSummaryRequest.create([args.index, *weights], args.trade_date)
    summaries = ORATSClient().fetch_summaries(request)
    result = dispersion_snapshot(summaries, args.index, weights)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
