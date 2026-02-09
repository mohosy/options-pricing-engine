import unittest

from option_pricer.surface import calibrate_surface


class SurfaceTests(unittest.TestCase):
    def test_surface_calibration_returns_points(self):
        chain = [
            {"maturity": 0.5, "strike": 95.0, "price": 9.0, "is_call": 1.0, "initial_vol": 0.2},
            {"maturity": 0.5, "strike": 100.0, "price": 6.0, "is_call": 1.0, "initial_vol": 0.2},
            {"maturity": 1.0, "strike": 100.0, "price": 9.0, "is_call": 1.0, "initial_vol": 0.2},
        ]
        points = calibrate_surface(chain=chain, spot=100.0, rate=0.03)
        self.assertEqual(len(points), 3)
        self.assertTrue(all(p.implied_vol > 0 for p in points))


if __name__ == "__main__":
    unittest.main()
