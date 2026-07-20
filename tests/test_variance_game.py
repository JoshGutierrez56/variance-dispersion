import pytest

from variance_dispersion import BayesianVarianceEstimator, GameConfig, VarianceGame


def test_estimator_requires_positive_prior():
    with pytest.raises(ValueError):
        BayesianVarianceEstimator(prior_mean=0)


def test_estimator_uncertainty_contracts_with_observations():
    estimator = BayesianVarianceEstimator(prior_mean=16, prior_strength=2)
    initial = estimator.estimate()
    for card in [2, 14, 3, 13, 4, 12]:
        estimator.update(card)
    assert estimator.estimate().std < initial.std


def test_true_variance_is_invariant_to_reveal():
    game = VarianceGame(GameConfig(seed=42))
    state = game.reset()
    truth = state.true_variance_all_cards
    game.reveal_card(state)
    assert state.true_variance_all_cards == pytest.approx(truth)


def test_unrevealed_count_declines():
    game = VarianceGame(GameConfig(seed=42))
    state = game.reset()
    before = state.n_hidden_remaining
    game.reveal_card(state)
    assert state.n_hidden_remaining == before - 1


def test_game_is_deterministic():
    first = VarianceGame(GameConfig(seed=5)).reset()
    second = VarianceGame(GameConfig(seed=5)).reset()
    assert first.hidden_cards == second.hidden_cards
    assert first.community_remaining == second.community_remaining


def test_invalid_quote_is_rejected():
    game = VarianceGame(GameConfig(seed=42))
    state = game.reset()
    with pytest.raises(ValueError):
        game.record_quote(state, 0, 10, 9)
