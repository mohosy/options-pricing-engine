import math

from .models import MarketState, OptionContract


def crr_binomial_price(contract: OptionContract, market: MarketState, steps: int = 400) -> float:
    if steps <= 0:
        raise ValueError("steps must be positive")

    dt = contract.maturity / steps
    u = math.exp(market.volatility * math.sqrt(dt))
    d = 1.0 / u

    growth = math.exp((market.rate - market.dividend_yield) * dt)
    p = (growth - d) / (u - d)
    if not (0.0 <= p <= 1.0):
        raise ValueError("risk-neutral probability out of range; increase steps or review inputs")

    disc = math.exp(-market.rate * dt)

    values = [0.0] * (steps + 1)
    for i in range(steps + 1):
        spot_t = market.spot * (u ** i) * (d ** (steps - i))
        intrinsic = spot_t - contract.strike if contract.is_call else contract.strike - spot_t
        values[i] = max(intrinsic, 0.0)

    for step in range(steps - 1, -1, -1):
        for i in range(step + 1):
            cont = disc * (p * values[i + 1] + (1.0 - p) * values[i])
            if contract.is_american:
                spot_now = market.spot * (u ** i) * (d ** (step - i))
                intrinsic = spot_now - contract.strike if contract.is_call else contract.strike - spot_now
                values[i] = max(cont, intrinsic)
            else:
                values[i] = cont

    return values[0]
