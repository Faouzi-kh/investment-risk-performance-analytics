
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))

from risk_engine import (
    calculate_returns,
    calculate_volatility,
    calculate_historical_var,
    calculate_expected_shortfall,
    calculate_max_drawdown,
    calculate_sharpe_ratio,
    calculate_portfolio_metrics,
)


class TestRiskEngine(unittest.TestCase):

    def test_calculate_returns(self):
        prices = pd.Series([100, 110, 99])
        returns = calculate_returns(prices)

        self.assertAlmostEqual(returns.iloc[0], 0.10)
        self.assertAlmostEqual(returns.iloc[1], -0.10)

    def test_calculate_volatility(self):
        returns = pd.Series([0.01, -0.01, 0.02, -0.02])
        result = calculate_volatility(returns)

        self.assertAlmostEqual(
            result,
            returns.std() * np.sqrt(252)
        )

    def test_historical_var(self):
        returns = pd.Series([-0.10, -0.05, 0.01, 0.02, 0.03])
        result = calculate_historical_var(returns, 0.80)

        self.assertAlmostEqual(result, 0.06)

    def test_expected_shortfall(self):
        returns = pd.Series([-0.10, -0.05, 0.01, 0.02, 0.03])
        result = calculate_expected_shortfall(returns, 0.80)

        self.assertAlmostEqual(result, 0.10)

    def test_maximum_drawdown_includes_initial_capital(self):
        returns = pd.Series([-0.10, 0.05, 0.10])
        result = calculate_max_drawdown(returns)

        self.assertAlmostEqual(result, -0.10)

    def test_sharpe_ratio(self):
        returns = pd.Series([0.01, 0.02, 0.015, 0.012, 0.018])
        result = calculate_sharpe_ratio(returns)

        self.assertTrue(np.isfinite(result))

    def test_portfolio_metrics(self):
        returns = pd.Series(
            [0.01, -0.005, 0.008, -0.003, 0.012] * 50
        )

        metrics = calculate_portfolio_metrics(returns)

        expected_metrics = {
            "Annualized Return",
            "Annualized Volatility",
            "VaR 95%",
            "VaR 99%",
            "Expected Shortfall 95%",
            "Maximum Drawdown",
            "Sharpe Ratio",
        }

        self.assertEqual(set(metrics.keys()), expected_metrics)
        self.assertGreater(metrics["Annualized Volatility"], 0)


if __name__ == "__main__":
    unittest.main()
