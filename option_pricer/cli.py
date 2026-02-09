import argparse
import json
from dataclasses import asdict

from .black_scholes import black_scholes_greeks, black_scholes_price
from .binomial import crr_binomial_price
from .implied_vol import implied_volatility
from .models import MarketState, OptionContract
from .monte_carlo import monte_carlo_price
from .surface import calibrate_surface, load_chain_csv, summarize_smile


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="opt-pricer", description="Options pricing engine CLI")
    subs = parser.add_subparsers(dest="command", required=True)

    price = subs.add_parser("price", help="Price one option with multiple methods")
    price.add_argument("--spot", type=float, required=True)
    price.add_argument("--strike", type=float, required=True)
    price.add_argument("--maturity", type=float, required=True)
    price.add_argument("--rate", type=float, required=True)
    price.add_argument("--vol", type=float, required=True)
    price.add_argument("--dividend", type=float, default=0.0)
    price.add_argument("--put", action="store_true")
    price.add_argument("--american", action="store_true")
    price.add_argument("--steps", type=int, default=500)
    price.add_argument("--paths", type=int, default=100000)
    price.add_argument("--seed", type=int, default=42)
    price.add_argument("--json", default="")

    iv = subs.add_parser("iv", help="Solve implied volatility from market price")
    iv.add_argument("--spot", type=float, required=True)
    iv.add_argument("--strike", type=float, required=True)
    iv.add_argument("--maturity", type=float, required=True)
    iv.add_argument("--rate", type=float, required=True)
    iv.add_argument("--price", type=float, required=True)
    iv.add_argument("--dividend", type=float, default=0.0)
    iv.add_argument("--put", action="store_true")

    surface = subs.add_parser("surface", help="Calibrate implied vol surface from CSV chain")
    surface.add_argument("--spot", type=float, required=True)
    surface.add_argument("--rate", type=float, required=True)
    surface.add_argument("--chain", required=True)
    surface.add_argument("--dividend", type=float, default=0.0)
    surface.add_argument("--json", default="")

    return parser


def _write_json(path: str, payload) -> None:
    with open(path, "w", encoding="utf-8") as fp:
        json.dump(payload, fp, indent=2)


def run_price(args: argparse.Namespace) -> dict:
    contract = OptionContract(
        strike=args.strike,
        maturity=args.maturity,
        is_call=not args.put,
        is_american=args.american
    )
    market = MarketState(spot=args.spot, rate=args.rate, volatility=args.vol, dividend_yield=args.dividend)

    bs_price = black_scholes_price(contract, market)
    crr_price = crr_binomial_price(contract, market, steps=args.steps)
    mc_price = monte_carlo_price(contract, market, n_paths=args.paths, seed=args.seed)
    greeks = black_scholes_greeks(contract, market)

    payload = {
        "contract": asdict(contract),
        "market": asdict(market),
        "prices": {
            "black_scholes": bs_price,
            "binomial_crr": crr_price,
            "monte_carlo": mc_price
        },
        "greeks": greeks
    }

    print("black_scholes  : {:.6f}".format(bs_price))
    print("binomial_crr   : {:.6f}".format(crr_price))
    print("monte_carlo    : {:.6f}".format(mc_price))
    print("delta          : {:.6f}".format(greeks["delta"]))
    print("gamma          : {:.6f}".format(greeks["gamma"]))
    print("vega           : {:.6f}".format(greeks["vega"]))
    print("theta          : {:.6f}".format(greeks["theta"]))
    print("rho            : {:.6f}".format(greeks["rho"]))

    return payload


def run_iv(args: argparse.Namespace) -> float:
    contract = OptionContract(
        strike=args.strike,
        maturity=args.maturity,
        is_call=not args.put,
        is_american=False
    )
    vol = implied_volatility(
        contract=contract,
        spot=args.spot,
        rate=args.rate,
        market_price=args.price,
        dividend_yield=args.dividend
    )
    print("implied_volatility : {:.8f}".format(vol))
    return vol


def run_surface(args: argparse.Namespace) -> dict:
    chain = load_chain_csv(args.chain)
    points = calibrate_surface(chain=chain, spot=args.spot, rate=args.rate, dividend_yield=args.dividend)
    summary = summarize_smile(points)

    for maturity in sorted(summary.keys()):
        low, avg, high = summary[maturity]
        print(
            "maturity={:.2f}  iv_min={:.6f}  iv_avg={:.6f}  iv_max={:.6f}".format(
                maturity, low, avg, high
            )
        )

    payload = {
        "point_count": len(points),
        "points": [asdict(point) for point in points],
        "summary": {
            str(k): {"min": v[0], "avg": v[1], "max": v[2]}
            for k, v in summary.items()
        }
    }
    return payload


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()

    if args.command == "price":
        payload = run_price(args)
        if args.json:
            _write_json(args.json, payload)
        return

    if args.command == "iv":
        run_iv(args)
        return

    if args.command == "surface":
        payload = run_surface(args)
        if args.json:
            _write_json(args.json, payload)
        return


if __name__ == "__main__":
    main()
