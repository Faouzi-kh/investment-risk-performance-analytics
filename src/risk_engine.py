
import numpy as np
import pandas as pd


def calculate_returns(prices):
    """Calculate daily percentage returns."""
    return prices.pct_change().dropna()


def calculate_volatility(returns):
    """Annualized volatility based on daily returns."""
    return returns.std() * np.sqrt(252)


def calculate_historical_var(returns, confidence=0.95):
    """Historical VaR, expressed as a positive loss."""
    return -returns.quantile(1 - confidence)


def calculate_expected_shortfall(returns, confidence=0.95):
    """Average loss beyond the historical VaR threshold."""
    var_threshold = returns.quantile(1 - confidence)
    tail_returns = returns[returns <= var_threshold]

    return -tail_returns.mean()


def calculate_max_drawdown(returns):
    """
    Maximum drawdown including the initial portfolio value.
    """
    wealth_index = (1 + returns).cumprod()

    # Include initial portfolio value of 1.0
    wealth_index = pd.concat([
        pd.Series([1.0]),
        wealth_index.reset_index(drop=True)
    ], ignore_index=True)

    running_max = wealth_index.cummax()
    drawdowns = wealth_index / running_max - 1

    return drawdowns.min()


def calculate_sharpe_ratio(returns, risk_free_rate=0.02):
    """
    Annualized Sharpe ratio using an annual risk-free rate.
    """
    daily_rf = (1 + risk_free_rate) ** (1 / 252) - 1

    excess_returns = returns - daily_rf
    volatility = excess_returns.std()

    if pd.isna(volatility) or volatility == 0:
        return np.nan

    return (
        excess_returns.mean() / volatility
    ) * np.sqrt(252)


def calculate_portfolio_metrics(returns):
    """
    Calculate the main portfolio risk and performance indicators.
    """

    returns = returns.dropna()

    if len(returns) == 0:
        raise ValueError("No valid returns available.")

    if (returns <= -1).any():
        raise ValueError(
            "Returns must be greater than -100%."
        )

    annualized_return = (
        (1 + returns).prod() ** (252 / len(returns)) - 1
    )

    return {
        "Annualized Return": annualized_return,
        "Annualized Volatility": calculate_volatility(returns),
        "VaR 95%": calculate_historical_var(returns, 0.95),
        "VaR 99%": calculate_historical_var(returns, 0.99),
        "Expected Shortfall 95%": calculate_expected_shortfall(
            returns, 0.95
        ),
        "Maximum Drawdown": calculate_max_drawdown(returns),
        "Sharpe Ratio": calculate_sharpe_ratio(returns)
    }
