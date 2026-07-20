"""Shrinkage estimator for the variance-trading card game."""
from __future__ import annotations

from dataclasses import dataclass
from typing import List

import numpy as np


@dataclass
class VarianceEstimate:
    mean: float = 0.0
    std: float = 0.0
    lower_95: float = 0.0
    upper_95: float = 0.0
    n_observed: int = 0


class BayesianVarianceEstimator:
    """Empirical-Bayes-style shrinkage toward a stated prior variance.

    This is an educational estimator, not an exact conjugate posterior: the
    sample variance is pooled with ``prior_mean`` using ``prior_strength``
    pseudo-observations, and the uncertainty band contracts with sample size.
    """

    def __init__(self, prior_mean: float = 100.0, prior_strength: float = 2.0):
        if prior_mean <= 0:
            raise ValueError("prior_mean must be positive")
        if prior_strength <= 0:
            raise ValueError("prior_strength must be positive")
        self.prior_mean = float(prior_mean)
        self.prior_strength = float(prior_strength)
        self.observed: List[float] = []

    def update(self, card_value: float) -> None:
        self.observed.append(float(card_value))

    def estimate(self) -> VarianceEstimate:
        n_observed = len(self.observed)
        if n_observed < 2:
            posterior_mean = self.prior_mean
        else:
            sample_variance = float(np.var(self.observed, ddof=1))
            posterior_mean = (
                self.prior_strength * self.prior_mean + (n_observed - 1) * sample_variance
            ) / (self.prior_strength + n_observed - 1)
        posterior_std = posterior_mean * np.sqrt(2.0 / (self.prior_strength + n_observed + 1.0))
        return VarianceEstimate(
            mean=posterior_mean,
            std=posterior_std,
            lower_95=max(0.0, posterior_mean - 1.96 * posterior_std),
            upper_95=posterior_mean + 1.96 * posterior_std,
            n_observed=n_observed,
        )

    def suggested_spread(self) -> tuple[float, float]:
        estimate = self.estimate()
        half_spread = 1.96 * estimate.std
        return max(0.0, estimate.mean - half_spread), estimate.mean + half_spread

    def reset(self) -> None:
        self.observed.clear()
