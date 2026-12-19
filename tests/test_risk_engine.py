import math
import unittest

from src.risk_engine import (
    annualised_return,
    benchmark_metrics,
    daily_returns,
    expected_shortfall,
    historical_var,
    maximum_drawdown,
    portfolio_metrics,
    sharpe_ratio,
)


class RiskEngineTests(unittest.TestCase):
    def test_daily_returns_include_base_price(self):
        result = daily_returns([100, 110, 99])
        self.assertAlmostEqual(result[0], 0.10)
        self.assertAlmostEqual(result[1], -0.10)

    def test_annualised_return_is_geometric(self):
        returns = [0.01] * 252
        self.assertAlmostEqual(annualised_return(returns), 1.01**252 - 1)

    def test_var_and_expected_shortfall_positive_loss_convention(self):
        returns = [-0.10, -0.05, 0.01, 0.02, 0.03]
        self.assertAlmostEqual(historical_var(returns, 0.80), 0.06)
        self.assertAlmostEqual(expected_shortfall(returns, 0.80), 0.10)

    def test_drawdown_includes_initial_wealth(self):
        self.assertAlmostEqual(maximum_drawdown([-0.10, 0.05, 0.10]), -0.10)

    def test_sharpe_ratio_is_finite(self):
        self.assertTrue(math.isfinite(sharpe_ratio([0.01, 0.02, 0.015, 0.012])))

    def test_benchmark_metrics_distinguish_active_return_conventions(self):
        portfolio = [0.02, -0.01, 0.03, 0.00]
        benchmark = [0.01, -0.02, 0.02, 0.01]
        metrics = benchmark_metrics(portfolio, benchmark)
        self.assertIn("annualised_active_return_arithmetic", metrics)
        self.assertIn("annualised_return_difference_geometric", metrics)
        self.assertAlmostEqual(metrics["beta"], 8 / 9)

    def test_portfolio_metrics_complete(self):
        metrics = portfolio_metrics([0.01, -0.005, 0.008, -0.003] * 20)
        self.assertEqual(metrics["observations"], 80)
        self.assertGreater(metrics["annualised_volatility"], 0)
        self.assertGreaterEqual(
            metrics["expected_shortfall_95_1d"], metrics["var_95_1d"]
        )


if __name__ == "__main__":
    unittest.main()
