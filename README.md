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

**Status: ORATS snapshot adapter and WRDS entitlement gates are implemented; a tradable backtest is not.**

- Use options surfaces for an index and its constituents with executable bid/ask quotes, expiries, strikes or deltas, open interest, and synchronized underlying prices.
- Use WRDS CRSP for point-in-time constituent returns and corporate-action handling. This repository is now explicitly configured for **ORATS**, using `ORATS_API_TOKEN`; it does not require or claim OptionMetrics access.
- Construct model-free implied variance consistently, compare it with realized variance over a predeclared horizon, and form vega-neutral index-versus-constituent dispersion positions.
- Include delta hedging, contract rolls, stale-quote filters, liquidity screens, transaction costs, margin, and an untouched out-of-sample period. Licensed news may be an optional event-conditioning variable, not a substitute for the options surface.

`variance_dispersion/orats.py` can produce an IV-squared index-versus-constituent snapshot from a user-supplied, point-in-time weight file. That snapshot is a data-readiness artifact, not P&L. The current card estimator remains educational, and the full market strategy still requires hedging, rolls, costs, and out-of-sample evaluation.

### Credentialed setup

```bash
pip install -r requirements-live.txt
python scripts/check_orats_access.py
python scripts/check_wrds_access.py
```

The ORATS token already follows the Pure News convention: `ORATS_API_TOKEN`. A bounded live check uses one SPY/date request:

```bash
python scripts/check_orats_access.py --live --trade-date 2024-01-31
```

After a point-in-time constituent-weight CSV is supplied:

```bash
python scripts/run_orats_snapshot.py --trade-date 2024-01-31 --index SPY --weights data/private/weights_2024-01-31.csv
```

Run `python scripts/check_wrds_access.py --live` only at the PC. TAQ is optional for later execution research and is not assumed.

## Limitations

- Small card samples can make the estimate and quoted interval non-monotonic.
- Cards are independent discrete draws, unlike financial returns.
- No implied/realized variance risk premium, transaction costs, or volatility surface is modeled.
