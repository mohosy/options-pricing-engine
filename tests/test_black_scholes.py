import unittest

from option_pricer.black_scholes import black_scholes_greeks, black_scholes_price
from option_pricer.models import MarketState, OptionContract


class BlackScholesTests(unittest.TestCase):
    def test_call_price_close_to_reference(self):
        contract = OptionContract(strike=100.0, maturity=1.0, is_call=True)
        market = MarketState(spot=100.0, rate=0.05, volatility=0.2)
        price = black_scholes_price(contract, market)
        self.assertAlmostEqual(price, 10.4506, places=3)

    def test_put_call_parity(self):
        call = OptionContract(strike=100.0, maturity=1.0, is_call=True)
        put = OptionContract(strike=100.0, maturity=1.0, is_call=False)
        market = MarketState(spot=100.0, rate=0.03, volatility=0.25)

        c = black_scholes_price(call, market)
        p = black_scholes_price(put, market)
        lhs = c - p
        rhs = market.spot - 100.0 * (2.718281828459045 ** (-market.rate * call.maturity))
        self.assertAlmostEqual(lhs, rhs, places=3)

    def test_greeks_exist(self):
        contract = OptionContract(strike=100.0, maturity=0.75, is_call=True)
        market = MarketState(spot=102.0, rate=0.04, volatility=0.22)
        greeks = black_scholes_greeks(contract, market)
        for key in ("delta", "gamma", "vega", "theta", "rho"):
            self.assertIn(key, greeks)


if __name__ == "__main__":
    unittest.main()
