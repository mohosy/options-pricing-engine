import unittest

from option_pricer.binomial import crr_binomial_price
from option_pricer.black_scholes import black_scholes_price
from option_pricer.implied_vol import implied_volatility
from option_pricer.models import MarketState, OptionContract
from option_pricer.monte_carlo import monte_carlo_price


class NumericalMethodTests(unittest.TestCase):
    def test_binomial_converges_to_black_scholes(self):
        contract = OptionContract(strike=100.0, maturity=1.0, is_call=True, is_american=False)
        market = MarketState(spot=100.0, rate=0.05, volatility=0.2)

        tree = crr_binomial_price(contract, market, steps=1200)
        bs = black_scholes_price(contract, market)

        self.assertLess(abs(tree - bs), 0.1)

    def test_monte_carlo_close_to_black_scholes(self):
        contract = OptionContract(strike=100.0, maturity=1.0, is_call=True)
        market = MarketState(spot=100.0, rate=0.05, volatility=0.2)

        mc = monte_carlo_price(contract, market, n_paths=120000, seed=123)
        bs = black_scholes_price(contract, market)

        self.assertLess(abs(mc - bs), 0.25)

    def test_implied_vol_recovery(self):
        contract = OptionContract(strike=100.0, maturity=1.0, is_call=True)
        true_market = MarketState(spot=100.0, rate=0.05, volatility=0.19)
        model_price = black_scholes_price(contract, true_market)

        recovered = implied_volatility(
            contract=contract,
            spot=100.0,
            rate=0.05,
            market_price=model_price,
            initial_guess=0.3
        )
        self.assertAlmostEqual(recovered, 0.19, places=4)


if __name__ == "__main__":
    unittest.main()
