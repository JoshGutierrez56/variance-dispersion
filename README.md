# Variance Dispersion Card Game

An educational variance-trading game in which players update estimates and quote spreads as community cards are revealed.

The package is no longer a placeholder: the syntax errors are fixed, the full-card variance is invariant to reveal order, the estimator is explicitly described as shrinkage rather than an exact conjugate posterior, and tests, CI, and committed results are included.

## Verified result

On the deterministic seed-42 demonstration:

- true population variance: 18.2449
- initial estimator uncertainty standard deviation: 11.3137
- final estimator uncertainty standard deviation: 9.8322
- final absolute estimation error: 2.6122

This is an educational card simulation, not a VIX, variance-swap, or market-dispersion backtest. The full reveal path is in [`results/`](results/README.md).

## Run it

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
pytest -q
python scripts/run_demo.py
```

```python
from variance_dispersion import GameConfig, VarianceGame

game = VarianceGame(GameConfig(seed=42, prior_mean=16.0))
state = game.reset()
game.reveal_card(state)
print(game.player_estimate(0, state))
```

## Method

The estimator pools the revealed-card sample variance with a stated prior variance using pseudo-observation strength. Its interval is a transparent educational uncertainty heuristic, not an exact posterior credible interval. Settlement scores quote-mid error against the invariant population variance of every card drawn at reset.

## Real-data upgrade assessment

**Status: feasible only as a substantial new variance-dispersion research branch.**

- Use options surfaces for an index and its constituents with executable bid/ask quotes, expiries, strikes or deltas, open interest, and synchronized underlying prices.
- Use WRDS CRSP for point-in-time constituent returns and corporate-action handling; use OptionMetrics, ORATS, or the licensed options source for implied variance inputs, subject to the exact entitlement.
- Construct model-free implied variance consistently, compare it with realized variance over a predeclared horizon, and form vega-neutral index-versus-constituent dispersion positions.
- Include delta hedging, contract rolls, stale-quote filters, liquidity screens, transaction costs, margin, and an untouched out-of-sample period. Licensed news may be an optional event-conditioning variable, not a substitute for the options surface.

The current card estimator cannot ingest these data without new market conventions, portfolio construction, and execution modules. Its existing results must remain labeled educational.

## Limitations

- Small card samples can make the estimate and quoted interval non-monotonic.
- Cards are independent discrete draws, unlike financial returns.
- No implied/realized variance risk premium, transaction costs, or volatility surface is modeled.
