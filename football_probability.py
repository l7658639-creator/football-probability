#!/usr/bin/env python3
"""Football match probability calculator based on expected goals (lambda).

Uses a Poisson model with an optional Dixon-Coles low-score correction
to estimate 1X2 probabilities, over/under lines, and the most likely
scorelines from home/away expected goals.

Usage:
    python football_probability.py --home 1.35 --away 1.20
    python football_probability.py --home 1.80 --away 1.00 --rho -0.10
    python football_probability.py --home 1.35 --away 1.20 --odds 2.10 3.05 2.98
"""

import argparse
import math


def poisson_pmf(k: int, lam: float) -> float:
    return math.exp(-lam) * lam**k / math.factorial(k)


def dixon_coles_tau(home_goals: int, away_goals: int,
                    lam_home: float, lam_away: float, rho: float) -> float:
    """Dixon-Coles adjustment for low scorelines (0-0, 1-0, 0-1, 1-1)."""
    if home_goals == 0 and away_goals == 0:
        return 1 - lam_home * lam_away * rho
    if home_goals == 1 and away_goals == 0:
        return 1 + lam_away * rho
    if home_goals == 0 and away_goals == 1:
        return 1 + lam_home * rho
    if home_goals == 1 and away_goals == 1:
        return 1 - rho
    return 1.0


def score_matrix(lam_home: float, lam_away: float,
                 rho: float = 0.0, max_goals: int = 10) -> list[list[float]]:
    """Return a (max_goals+1) x (max_goals+1) matrix of scoreline probabilities."""
    matrix = []
    for h in range(max_goals + 1):
        row = []
        for a in range(max_goals + 1):
            p = poisson_pmf(h, lam_home) * poisson_pmf(a, lam_away)
            p *= dixon_coles_tau(h, a, lam_home, lam_away, rho)
            row.append(max(p, 0.0))
        matrix.append(row)
    total = sum(sum(row) for row in matrix)
    return [[p / total for p in row] for row in matrix]


def analyse(lam_home: float, lam_away: float, rho: float = 0.0) -> dict:
    m = score_matrix(lam_home, lam_away, rho)
    home_win = sum(m[h][a] for h in range(len(m)) for a in range(len(m)) if h > a)
    draw = sum(m[i][i] for i in range(len(m)))
    away_win = sum(m[h][a] for h in range(len(m)) for a in range(len(m)) if h < a)
    over_25 = sum(m[h][a] for h in range(len(m)) for a in range(len(m)) if h + a > 2)
    over_lines = {line: sum(m[h][a] for h in range(len(m)) for a in range(len(m)) if h + a > line) for line in (1.5, 2.5, 3.5)}
    # European handicap: home team starts with the given goal advantage
    handicaps = {}
    for adv in (-1, 1):
        handicaps[adv] = (
            sum(m[h][a] for h in range(len(m)) for a in range(len(m)) if h + adv > a),
            sum(m[h][a] for h in range(len(m)) for a in range(len(m)) if h + adv == a),
            sum(m[h][a] for h in range(len(m)) for a in range(len(m)) if h + adv < a),
        )
    btts = sum(m[h][a] for h in range(1, len(m)) for a in range(1, len(m)))
    scores = sorted(
        ((m[h][a], h, a) for h in range(len(m)) for a in range(len(m))),
        reverse=True,
    )
    return {
        "home_win": home_win,
        "draw": draw,
        "away_win": away_win,
        "over_2_5": over_25,
        "under_2_5": 1 - over_25,
        "btts": btts,
        "top_scores": [(h, a, p) for p, h, a in scores[:5]],
        "over_lines": over_lines,
        "handicaps": handicaps,
    }


def implied_probabilities(odds: list[float]) -> list[float]:
    """Convert decimal odds to no-vig (normalised) implied probabilities."""
    raw = [1 / o for o in odds]
    total = sum(raw)
    return [r / total for r in raw]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--home", type=float, required=True,
                        help="Home team expected goals (lambda)")
    parser.add_argument("--away", type=float, required=True,
                        help="Away team expected goals (lambda)")
    parser.add_argument("--rho", type=float, default=0.0,
                        help="Dixon-Coles rho (typical range -0.15 to 0)")
    parser.add_argument("--odds", type=float, nargs=3, metavar=("H", "D", "A"),
                        help="Optional decimal odds for home/draw/away comparison")
    args = parser.parse_args()

    if args.home <= 0 or args.away <= 0:
        parser.error("expected goals must be positive")

    r = analyse(args.home, args.away, args.rho)
    print(f"Expected goals: home {args.home:.2f} / away {args.away:.2f}"
          f"  (rho={args.rho})")
    print(f"Home win : {r['home_win'] * 100:5.1f}%")
    print(f"Draw     : {r['draw'] * 100:5.1f}%")
    print(f"Away win : {r['away_win'] * 100:5.1f}%")
    print(f"Over 2.5 : {r['over_2_5'] * 100:5.1f}%   "
          f"Under 2.5: {r['under_2_5'] * 100:5.1f}%")
    print(f"BTTS     : {r['btts'] * 100:5.1f}%")
    for line, p in r["over_lines"].items():
        print(f"Over {line} : {p * 100:5.1f}%   Under {line}: {(1-p) * 100:5.1f}%")
    for adv, (hw, dr, aw) in r["handicaps"].items():
        sign = f"+{adv}" if adv > 0 else str(adv)
        print(f"Handicap home {sign}: win {hw*100:5.1f}%  draw {dr*100:5.1f}%  lose {aw*100:5.1f}%")
    print("Most likely scorelines:")
    for h, a, p in r["top_scores"]:
        print(f"  {h}-{a}  {p * 100:5.1f}%")

    if args.odds:
        implied = implied_probabilities(args.odds)
        model = [r["home_win"], r["draw"], r["away_win"]]
        labels = ["Home", "Draw", "Away"]
        print("\nModel vs market (no-vig implied):")
        for label, mp, ip, odd in zip(labels, model, implied, args.odds):
            print(f"  {label:5s} model {mp * 100:5.1f}%  "
                  f"market {ip * 100:5.1f}%  diff {(mp - ip) * 100:+5.1f}pp"
                  f"  (odds {odd:.2f})")


if __name__ == "__main__":
    main()


def margin_distribution(matrix: list[list[float]]) -> dict[int, float]:
    """Goal-margin (home minus away) probability distribution."""
    dist: dict[int, float] = {}
    for h, row in enumerate(matrix):
        for a, p in enumerate(row):
            dist[h - a] = dist.get(h - a, 0.0) + p
    return dict(sorted(dist.items()))


def half_time_probabilities(lam_home: float, lam_away: float,
                            rho: float = 0.0,
                            first_half_share: float = 0.5) -> dict[str, float]:
    """Half-time 1X2 probabilities, splitting expected goals by half."""
    ht = score_matrix(lam_home * first_half_share,
                      lam_away * first_half_share, rho)
    home = sum(ht[h][a] for h in range(len(ht)) for a in range(len(ht)) if h > a)
    draw = sum(ht[h][h] for h in range(len(ht)))
    away = sum(ht[h][a] for h in range(len(ht)) for a in range(len(ht)) if h < a)
    return {"home": home, "draw": draw, "away": away}
