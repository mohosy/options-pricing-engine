import math
from typing import Dict

from .math_utils import normal_cdf, normal_pdf
from .models import MarketState, OptionContract


def _d1_d2(contract: OptionContract, market: MarketState) -> tuple:
    t = contract.maturity
    sigma = market.volatility
    numer = math.log(market.spot / contract.strike) + (
        market.rate - market.dividend_yield + 0.5 * sigma * sigma
    ) * t
    denom = sigma * math.sqrt(t)
    d1 = numer / denom
    d2 = d1 - sigma * math.sqrt(t)
    return d1, d2


def black_scholes_price(contract: OptionContract, market: MarketState) -> float:
    d1, d2 = _d1_d2(contract, market)
    discount_r = math.exp(-market.rate * contract.maturity)
    discount_q = math.exp(-market.dividend_yield * contract.maturity)

    if contract.is_call:
        return market.spot * discount_q * normal_cdf(d1) - contract.strike * discount_r * normal_cdf(d2)

    return contract.strike * discount_r * normal_cdf(-d2) - market.spot * discount_q * normal_cdf(-d1)


def black_scholes_greeks(contract: OptionContract, market: MarketState) -> Dict[str, float]:
    d1, d2 = _d1_d2(contract, market)
    t = contract.maturity
    discount_r = math.exp(-market.rate * t)
    discount_q = math.exp(-market.dividend_yield * t)
    pdf_d1 = normal_pdf(d1)

    if contract.is_call:
        delta = discount_q * normal_cdf(d1)
        theta = (
            -market.spot * discount_q * pdf_d1 * market.volatility / (2.0 * math.sqrt(t))
            - market.rate * contract.strike * discount_r * normal_cdf(d2)
            + market.dividend_yield * market.spot * discount_q * normal_cdf(d1)
        )
        rho = contract.strike * t * discount_r * normal_cdf(d2)
    else:
        delta = discount_q * (normal_cdf(d1) - 1.0)
        theta = (
            -market.spot * discount_q * pdf_d1 * market.volatility / (2.0 * math.sqrt(t))
            + market.rate * contract.strike * discount_r * normal_cdf(-d2)
            - market.dividend_yield * market.spot * discount_q * normal_cdf(-d1)
        )
        rho = -contract.strike * t * discount_r * normal_cdf(-d2)

    gamma = discount_q * pdf_d1 / (market.spot * market.volatility * math.sqrt(t))
    vega = market.spot * discount_q * pdf_d1 * math.sqrt(t)

    return {
        "delta": delta,
        "gamma": gamma,
        "vega": vega,
        "theta": theta,
        "rho": rho
    }
