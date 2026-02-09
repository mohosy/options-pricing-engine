# Options Pricing Engine

![Language](https://img.shields.io/badge/language-Python-3776AB)
![Domain](https://img.shields.io/badge/domain-Quant%20Derivatives-0EA5E9)
![Methods](https://img.shields.io/badge/methods-BS%20%7C%20CRR%20%7C%20MC-22C55E)
![License](https://img.shields.io/badge/license-MIT-blue)

A quant pricing toolkit that implements Black-Scholes analytics, CRR binomial tree pricing, Monte Carlo with variance reduction, implied volatility inversion, and volatility-surface calibration from option-chain data.

![Demo](docs/demo.svg)

## Why This Is Strong for Quant Roles
- Multiple independent pricing methods for cross-validation.
- Numerical calibration workflow (implied vol and surface extraction) used in production derivatives systems.
- Reproducible Monte Carlo with antithetic variates and control variates.
- Test suite checks theoretical relationships and numerical convergence.

## Implemented Models
- **Black-Scholes**: closed-form price + Greeks (`delta`, `gamma`, `vega`, `theta`, `rho`).
- **CRR Binomial Tree**: European and American exercise support.
- **Monte Carlo**: GBM terminal simulation with variance reduction.
- **Implied Vol Solver**: Newton-Raphson with bisection fallback.
- **Surface Calibration**: chain CSV -> implied vol points + maturity summaries.

## Architecture
```mermaid
flowchart LR
  A[CLI / API] --> B[Contract + Market Models]
  B --> C[Black-Scholes]
  B --> D[CRR Binomial]
  B --> E[Monte Carlo]
  C --> F[Implied Vol Solver]
  F --> G[Surface Calibration]
```

Core files:
- `/Users/mo/Downloads/options-pricing-engine/option_pricer/black_scholes.py`
- `/Users/mo/Downloads/options-pricing-engine/option_pricer/binomial.py`
- `/Users/mo/Downloads/options-pricing-engine/option_pricer/monte_carlo.py`
- `/Users/mo/Downloads/options-pricing-engine/option_pricer/implied_vol.py`
- `/Users/mo/Downloads/options-pricing-engine/option_pricer/surface.py`
- `/Users/mo/Downloads/options-pricing-engine/option_pricer/cli.py`

## Install
```bash
cd /Users/mo/Downloads/options-pricing-engine
python3 -m pip install -e .
```

## Usage
Price with all methods:
```bash
opt-pricer price --spot 100 --strike 100 --maturity 1.0 --rate 0.05 --vol 0.2
```

Solve implied volatility:
```bash
opt-pricer iv --spot 100 --strike 100 --maturity 1.0 --rate 0.05 --price 10.4506
```

Calibrate surface from chain:
```bash
opt-pricer surface --spot 100 --rate 0.03 --chain samples/option_chain.csv
```

## Test
```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

## Complexity Notes
- Black-Scholes: `O(1)`.
- Binomial tree: `O(N^2)` time, `O(N)` memory.
- Monte Carlo: `O(P)` time where `P = #paths`.
- IV inversion: iterative root-finding, typically fast convergence near liquid strikes.

## Author
Mo Shirmohammadi
- GitHub: [github.com/mohosy](https://github.com/mohosy)
