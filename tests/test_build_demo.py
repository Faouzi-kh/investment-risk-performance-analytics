import tempfile
import unittest
from pathlib import Path

from src.build_demo import BENCHMARK_NAME, PORTFOLIOS, build, simulate


class BuildDemoTests(unittest.TestCase):
    def test_simulation_shape_and_weights(self):
        data = simulate()
        self.assertEqual(len(data["dates"]), 1304)
        self.assertEqual(len(data["eur_returns"]), 15)
        for definition in PORTFOLIOS.values():
            self.assertAlmostEqual(sum(definition["weights"].values()), 1.0)

    def test_build_exports_and_manifest(self):
        with tempfile.TemporaryDirectory() as directory:
            result = build(Path(directory))
            self.assertEqual(result["manifest"]["return_observations"], 1304)
            self.assertIn(BENCHMARK_NAME, result["summary"])
            self.assertTrue((Path(directory) / "daily_performance.csv").exists())
            self.assertTrue((Path(directory) / "manifest.json").exists())


if __name__ == "__main__":
    unittest.main()
