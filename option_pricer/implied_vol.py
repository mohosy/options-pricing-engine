from .black_scholes import black_scholes_greeks, black_scholes_price
from .models import MarketState, OptionContract


def implied_volatility(
    contract: OptionContract,
    spot: float,
    rate: float,
    market_price: float,
    dividend_yield: float = 0.0,
    initial_guess: float = 0.2,
    tol: float = 1e-7,
    max_iter: int = 100
) -> float:
    if market_price <= 0:
        raise ValueError("market_price must be positive")

    sigma = max(initial_guess, 1e-5)

    for _ in range(max_iter):
        market = MarketState(spot=spot, rate=rate, volatility=sigma, dividend_yield=dividend_yield)
        model_price = black_scholes_price(contract, market)
        diff = model_price - market_price

        if abs(diff) < tol:
            return sigma

        vega = black_scholes_greeks(contract, market)["vega"]
        if abs(vega) < 1e-9:
            break

        sigma = max(1e-5, sigma - diff / vega)

    low, high = 1e-5, 5.0
    for _ in range(max_iter):
        mid = 0.5 * (low + high)
        market = MarketState(spot=spot, rate=rate, volatility=mid, dividend_yield=dividend_yield)
        price = black_scholes_price(contract, market)
        if abs(price - market_price) < tol:
            return mid
        if price > market_price:
            high = mid
        else:
            low = mid

    return 0.5 * (low + high)
