# Football Probability Calculator

A small command-line tool that turns home/away expected goals (lambda)
into match probabilities using a Poisson model with an optional
Dixon-Coles low-score correction.

## What it does

- 1X2 probabilities (home win / draw / away win)
- Over/Under 1.5, 2.5 and 3.5 goals
- European handicap probabilities (home -1 / home +1)
- Both teams to score (BTTS)
- Goal-margin distribution (win by 1, 2, 3+ goals)
- Half-time 1X2 probabilities
- Five most likely scorelines
- Optional comparison against bookmaker odds (no-vig implied
  probabilities and the difference in percentage points)

## Usage

No dependencies. Requires Python 3.9+.

```bash
# Basic: home lambda 1.35, away lambda 1.20
python football_probability.py --home 1.35 --away 1.20

# With Dixon-Coles correction (rho is typically between -0.15 and 0)
python football_probability.py --home 1.80 --away 1.00 --rho -0.10

# Compare against market odds
python football_probability.py --home 1.35 --away 1.20 --odds 2.10 3.05 2.98
```

Example output:

```
Expected goals: home 1.35 / away 1.20  (rho=0.0)
Home win :  40.2%
Draw     :  26.6%
Away win :  33.2%
Over 2.5 :  46.9%   Under 2.5:  53.1%
BTTS     :  51.8%
Most likely scorelines:
  1-1   12.6%
  1-0    10.5%
  0-1    9.4%
  2-1    8.5%
  0-0    7.8%
```

## Tests

```bash
python -m unittest -v
```

See `CHANGELOG.md` for release notes.

## How to estimate lambda

Lambda is each team's expected goals in this specific match. A common
starting point is league-average goals, adjusted for team attack/defence
strength, home advantage, recent form, squad availability and schedule
fatigue. The tool does not estimate lambda for you — it converts your
estimate into probabilities consistently, so your judgement can be
compared against the market on equal terms.

## Method

Scoreline probabilities follow independent Poisson distributions for
home and away goals. The optional Dixon-Coles tau correction adjusts
the four lowest scorelines (0-0, 1-0, 0-1, 1-1), which the plain
Poisson model tends to misprice.

## Disclaimer

For analysis and education only. Probabilities are estimates, not
predictions of certainty. Bet responsibly, if at all.

## License

MIT
