import pandas as pd
import pytest

from variance_dispersion.orats import (
    ORATSClient,
    ORATSSummaryRequest,
    dispersion_snapshot,
    normalize_summaries,
)


def test_request_rejects_untrusted_ticker():
    with pytest.raises(ValueError):
        ORATSSummaryRequest.create(["SPY&token=stolen"], "2024-01-31")


def test_summary_normalization_and_dispersion_formula():
    request = ORATSSummaryRequest.create(["SPY", "AAPL", "MSFT"], "2024-01-31")
    rows = pd.DataFrame([
        {"ticker": "SPY", "tradeDate": "2024-01-31", "iv30d": 0.20},
        {"ticker": "AAPL", "tradeDate": "2024-01-31", "iv30d": 0.30},
        {"ticker": "MSFT", "tradeDate": "2024-01-31", "iv30d": 40.0},
    ])
    normalized = normalize_summaries(rows, request)
    result = dispersion_snapshot(normalized, "SPY", {"AAPL": 0.6, "MSFT": 0.4})
    assert result["weighted_constituent_implied_variance"] == pytest.approx(0.6 * 0.3**2 + 0.4 * 0.4**2)
    assert result["index_implied_variance"] == pytest.approx(0.2**2)
    assert "return" not in result


def test_http_errors_do_not_expose_token():
    class Response:
        status_code = 500
        ok = False

    class Session:
        def get(self, *args, **kwargs):
            return Response()

    client = ORATSClient(token="do-not-log-this-token", session=Session(), min_interval=0)
    with pytest.raises(RuntimeError) as error:
        client.fetch_summaries(ORATSSummaryRequest.create(["SPY"], "2024-01-31"))
    assert "do-not-log-this-token" not in str(error.value)
