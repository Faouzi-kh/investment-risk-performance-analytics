"""Transparent portfolio risk and performance calculations.

The module deliberately uses only the Python standard library.  Returns are
simple daily returns expressed as fractions (0.01 means +1%).  VaR and
Expected Shortfall are reported as positive one-day loss fractions.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Iterable, Sequence

TRADING_DAYS = 252


def _clean(returns: Iterable[float]) -> list[float]:
    values = [float(value) for value in returns if value is not None]
    if not values:
        raise ValueError("At least one return is required.")
    if any(not math.isfinite(value) for value in values):
        raise ValueError("Returns must be finite numbers.")
    if any(value <= -1.0 for value in values):
        raise ValueError("Returns must be greater than -100%.")
    return values


def daily_returns(prices: Sequence[float]) -> list[float]:
    """Convert a price series, including its starting price, to returns."""
    values = [float(price) for price in prices]
    if len(values) < 2:
        raise ValueError("At least two prices are required.")
    if any(not math.isfinite(price) or price <= 0 for price in values):
        raise ValueError("Prices must be positive finite numbers.")
    return [values[i] / values[i - 1] - 1.0 for i in range(1, len(values))]


def cumulative_return(returns: Iterable[float]) -> float:
    wealth = 1.0
    for value in _clean(returns):
        wealth *= 1.0 + value
    return wealth - 1.0


def annualised_return(returns: Iterable[float], trading_days: int = TRADING_DAYS) -> float:
    """Geometric annualised return based on the number of daily returns."""
    values = _clean(returns)
    return (1.0 + cumulative_return(values)) ** (trading_days / len(values)) - 1.0


def annualised_volatility(
    returns: Iterable[float], trading_days: int = TRADING_DAYS
) -> float:
    """Sample standard deviation of daily returns, annualised by sqrt(time)."""
    values = _clean(returns)
    if len(values) < 2:
        raise ValueError("At least two returns are required for volatility.")
    return statistics.stdev(values) * math.sqrt(trading_days)


def quantile(values: Sequence[float], probability: float) -> float:
    """Linear-interpolation quantile, matching the common type-7 convention."""
    if not 0.0 <= probability <= 1.0:
        raise ValueError("Probability must be between 0 and 1.")
    ordered = sorted(_clean(values))
    if len(ordered) == 1:
        return ordered[0]
    position = probability * (len(ordered) - 1)
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    weight = position - lower
    return ordered[lower] * (1.0 - weight) + ordered[upper] * weight


def historical_var(returns: Iterable[float], confidence: float = 0.95) -> float:
    """One-day historical VaR as a positive loss fraction."""
    if not 0.0 < confidence < 1.0:
        raise ValueError("Confidence must be between 0 and 1.")
    return -quantile(list(returns), 1.0 - confidence)


def expected_shortfall(returns: Iterable[float], confidence: float = 0.95) -> float:
    """Mean loss in the tail at or beyond the historical VaR threshold."""
    if not 0.0 < confidence < 1.0:
        raise ValueError("Confidence must be between 0 and 1.")
    values = _clean(returns)
    threshold = quantile(values, 1.0 - confidence)
    tail = [value for value in values if value <= threshold]
    return -statistics.fmean(tail)


def drawdown_series(returns: Iterable[float]) -> list[float]:
    """Drawdown after each return, including the initial wealth of 1.0."""
    wealth = 1.0
    peak = 1.0
    result: list[float] = []
    for value in _clean(returns):
        wealth *= 1.0 + value
        peak = max(peak, wealth)
        result.append(wealth / peak - 1.0)
    return result


def maximum_drawdown(returns: Iterable[float]) -> float:
    return min(drawdown_series(returns))


def sharpe_ratio(
    returns: Iterable[float],
    annual_risk_free_rate: float = 0.02,
    trading_days: int = TRADING_DAYS,
) -> float:
    """Annualised Sharpe ratio using a constant annual risk-free assumption."""
    values = _clean(returns)
    if len(values) < 2:
        raise ValueError("At least two returns are required for Sharpe ratio.")
    daily_risk_free = (1.0 + annual_risk_free_rate) ** (1.0 / trading_days) - 1.0
    excess = [value - daily_risk_free for value in values]
    daily_volatility = statistics.stdev(excess)
    if daily_volatility == 0:
        return math.nan
    return statistics.fmean(excess) / daily_volatility * math.sqrt(trading_days)


def benchmark_metrics(
    portfolio_returns: Iterable[float],
    benchmark_returns: Iterable[float],
    trading_days: int = TRADING_DAYS,
) -> dict[str, float]:
    """Benchmark-relative metrics on exactly aligned daily observations.

    Active return is arithmetic: mean daily active return multiplied by 252.
    The geometric annualised return difference is reported separately so the
    two conventions are never mixed silently.
    """
    portfolio = _clean(portfolio_returns)
    benchmark = _clean(benchmark_returns)
    if len(portfolio) != len(benchmark):
        raise ValueError("Portfolio and benchmark returns must be aligned.")
    if len(portfolio) < 2:
        raise ValueError("At least two aligned returns are required.")

    active = [p - b for p, b in zip(portfolio, benchmark)]
    tracking_error = statistics.stdev(active) * math.sqrt(trading_days)
    annualised_active_return = statistics.fmean(active) * trading_days
    benchmark_variance = statistics.variance(benchmark)
    covariance = statistics.covariance(portfolio, benchmark)
    correlation = statistics.correlation(portfolio, benchmark)
    return {
        "tracking_error": tracking_error,
        "annualised_active_return_arithmetic": annualised_active_return,
        "annualised_return_difference_geometric": (
            annualised_return(portfolio, trading_days)
            - annualised_return(benchmark, trading_days)
        ),
        "information_ratio": (
            annualised_active_return / tracking_error
            if tracking_error != 0
            else math.nan
        ),
        "beta": covariance / benchmark_variance if benchmark_variance else math.nan,
        "correlation": correlation,
        "up_capture": _capture(portfolio, benchmark, positive=True),
        "down_capture": _capture(portfolio, benchmark, positive=False),
    }


def _capture(
    portfolio: Sequence[float], benchmark: Sequence[float], *, positive: bool
) -> float:
    pairs = [
        (p, b)
        for p, b in zip(portfolio, benchmark)
        if (b > 0 if positive else b < 0)
    ]
    if not pairs:
        return math.nan
    # Geometric mean return on the selected days.  Compounding hundreds of
    # selected days before taking the ratio would make capture meaningless.
    portfolio_compounded = math.prod(1.0 + p for p, _ in pairs) ** (1 / len(pairs)) - 1.0
    benchmark_compounded = math.prod(1.0 + b for _, b in pairs) ** (1 / len(pairs)) - 1.0
    if benchmark_compounded == 0:
        return math.nan
    return portfolio_compounded / benchmark_compounded


def portfolio_metrics(
    returns: Iterable[float],
    annual_risk_free_rate: float = 0.02,
    trading_days: int = TRADING_DAYS,
) -> dict[str, float]:
    values = _clean(returns)
    return {
        "observations": float(len(values)),
        "cumulative_return": cumulative_return(values),
        "annualised_return": annualised_return(values, trading_days),
        "annualised_volatility": annualised_volatility(values, trading_days),
        "var_95_1d": historical_var(values, 0.95),
        "var_99_1d": historical_var(values, 0.99),
        "expected_shortfall_95_1d": expected_shortfall(values, 0.95),
        "expected_shortfall_99_1d": expected_shortfall(values, 0.99),
        "maximum_drawdown": maximum_drawdown(values),
        "sharpe_ratio": sharpe_ratio(values, annual_risk_free_rate, trading_days),
        "best_day": max(values),
        "worst_day": min(values),
        "positive_days_pct": sum(value > 0 for value in values) / len(values),
    }
