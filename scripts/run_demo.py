"""Generate a deterministic quote-convergence result path."""
from __future__ import annotations

import csv
import json
from pathlib import Path

from variance_dispersion import GameConfig, VarianceGame


def main() -> None:
    output = Path("results")
    output.mkdir(exist_ok=True)
    game = VarianceGame(GameConfig(seed=42, prior_mean=16.0, prior_strength=2.0))
    state = game.reset()
    rows = []
    while state.community_remaining:
        game.reveal_card(state)
        estimate = game.player_estimate(0, state)
        bid, ask = game.estimators[0].suggested_spread()
        game.record_quote(state, 0, bid, ask)
        rows.append({
            "round": state.round_num,
            "revealed_card": state.community_revealed[-1],
            "estimate": round(estimate.mean, 6),
            "estimate_std": round(estimate.std, 6),
            "bid": round(bid, 6),
            "ask": round(ask, 6),
            "true_variance": round(state.true_variance_all_cards, 6),
        })

    with (output / "estimate_path.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    summary = {
        "data_boundary": "deterministic card-game simulation; not market data",
        "seed": 42,
        "true_variance": rows[-1]["true_variance"],
        "initial_uncertainty_std": rows[0]["estimate_std"],
        "final_uncertainty_std": rows[-1]["estimate_std"],
        "final_absolute_error": round(abs(rows[-1]["estimate"] - rows[-1]["true_variance"]), 6),
    }
    (output / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
