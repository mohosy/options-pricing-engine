import csv
from dataclasses import dataclass
from typing import Dict, List, Tuple

from .implied_vol import implied_volatility
from .models import OptionContract


@dataclass(frozen=True)
class SurfacePoint:
    maturity: float
    strike: float
    implied_vol: float


def calibrate_surface(
    chain: List[Dict[str, float]],
    spot: float,
    rate: float,
    dividend_yield: float = 0.0
) -> List[SurfacePoint]:
    points: List[SurfacePoint] = []

    for row in chain:
        contract = OptionContract(
            strike=row["strike"],
            maturity=row["maturity"],
            is_call=bool(row.get("is_call", 1.0)),
            is_american=False
        )
        iv = implied_volatility(
            contract=contract,
            spot=spot,
            rate=rate,
            market_price=row["price"],
            dividend_yield=dividend_yield,
            initial_guess=row.get("initial_vol", 0.2)
        )
        points.append(SurfacePoint(maturity=contract.maturity, strike=contract.strike, implied_vol=iv))

    points.sort(key=lambda p: (p.maturity, p.strike))
    return points


def load_chain_csv(path: str) -> List[Dict[str, float]]:
    rows: List[Dict[str, float]] = []
    with open(path, "r", encoding="utf-8") as fp:
        reader = csv.DictReader(fp)
        for line in reader:
            rows.append(
                {
                    "maturity": float(line["maturity"]),
                    "strike": float(line["strike"]),
                    "price": float(line["price"]),
                    "is_call": float(line.get("is_call", 1.0)),
                    "initial_vol": float(line.get("initial_vol", 0.2))
                }
            )
    return rows


def summarize_smile(points: List[SurfacePoint]) -> Dict[float, Tuple[float, float, float]]:
    grouped: Dict[float, List[float]] = {}
    for point in points:
        grouped.setdefault(point.maturity, []).append(point.implied_vol)

    summary: Dict[float, Tuple[float, float, float]] = {}
    for maturity, vols in grouped.items():
        summary[maturity] = (min(vols), sum(vols) / len(vols), max(vols))

    return summary
