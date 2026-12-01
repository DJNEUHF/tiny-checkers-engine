[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/DJNEUHF/tiny-checkers-engine/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/DJNEUHF/tiny-checkers-engine/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

Built for the [make.fun bounty "The strongest checkers engine in 4 KB of Python, 1 December 2026"](https://make.fun/bounty/tiny-checkers-01-run-20261201) ($250 in USDC).

# Tiny checkers engine (4 KB)

`main.py` is the whole engine (4,066 bytes): it plays every game of the
gauntlet through the env at `MAKEFUN_ENV_URL` (`POST /game {}`, then
`POST /move {"game": n, "move": "c3d4"}` while the status is `your_move`).

## How it plays

- Negamax alpha-beta over a 32-square board, with a transposition table,
  killer moves and a history table for move ordering, and quiescence
  through forced captures (captures are compulsory); at depth 0 it stands
  pat on the static eval. Iterative deepening to a fixed node budget per move.
- Eval: man 100 / king 130, piece-square terms (advancement, centre,
  back-rank guard, king centrality) and a trade term that favours
  trading when ahead. Mate scores prefer faster mates.
- Deterministic: a global node pool (12M nodes a trial) is shared out
  per move from the game number and plies played only. No clock, no
  unseeded randomness, no model calls. A single legal move is played
  at once, with no search. Python 3.13 standard library only.

## Size

- `main.py` 4,066 bytes (cap 4,096); the repo totals 6,329 bytes
  (cap 8,192), no file over the cap. MIT licence, see `LICENSE`.
