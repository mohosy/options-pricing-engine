import math
import random

from .black_scholes import black_scholes_price
from .models import MarketState, OptionContract


def _payoff(contract: OptionContract, spot_t: float) -> float:
    if contract.is_call:
        return max(spot_t - contract.strike, 0.0)
    return max(contract.strike - spot_t, 0.0)


def monte_carlo_price(
    contract: OptionContract,
    market: MarketState,
    n_paths: int = 100_000,
    seed: int = 42,
    antithetic: bool = True,
    control_variate: bool = True
) -> float:
    if n_paths <= 0:
        raise ValueError("n_paths must be positive")

    rng = random.Random(seed)

    t = contract.maturity
    drift = (market.rate - market.dividend_yield - 0.5 * market.volatility * market.volatility) * t
    vol_term = market.volatility * math.sqrt(t)
    disc = math.exp(-market.rate * t)

    payoffs = []
    control = []

    effective_paths = n_paths // 2 if antithetic else n_paths

    for _ in range(effective_paths):
        z = rng.gauss(0.0, 1.0)

        for shock in ([z, -z] if antithetic else [z]):
            st = market.spot * math.exp(drift + vol_term * shock)
            payoffs.append(_payoff(contract, st))
            if control_variate:
                control.append(st)

    if not payoffs:
        return 0.0

    if control_variate:
        mean_payoff = sum(payoffs) / len(payoffs)
        mean_control = sum(control) / len(control)

        cov = sum((payoffs[i] - mean_payoff) * (control[i] - mean_control) for i in range(len(payoffs)))
        var_control = sum((x - mean_control) ** 2 for x in control)

        if var_control > 0:
            beta = cov / var_control
            target = market.spot * math.exp((market.rate - market.dividend_yield) * t)
            adjusted = [payoffs[i] - beta * (control[i] - target) for i in range(len(payoffs))]
            return disc * (sum(adjusted) / len(adjusted))

    return disc * (sum(payoffs) / len(payoffs))
