# Steady Favourite Prediction Paper Bot

[make.fun bounty](https://make.fun/bounty/predicted-predictions-week-01)

Buys high-probability YES contracts (0.82-0.94) at $1000 each (1% of paper
equity), max 8 positions, exits above 0.97 or below 0.70. Bounded payoff,
low variance, steady carry under MPPM(gamma=10) on predicted.gg.
Every race order tagged `mf1.<commit8>.<n>`.

- `strategy.py` — order planning (pure, self-tested)
- `runner.py` — live runner, API key from `PREDICTED_API_KEY` env only
- `main.py` — copies `PREDICTED.json` bind receipt to `/output/`

![make.fun](https://make.fun/badge/predicted-predictions-week-01.svg)
![rank](https://make.fun/badge/predicted-predictions-week-01/gunstery/makefun-predicted-predictions/rank.svg)
![reward](https://make.fun/badge/predicted-predictions-week-01/gunstery/makefun-predicted-predictions/reward.svg)
