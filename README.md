# sudoku-speedrun-solver

[![make.fun · u-bryanphan-9x9-sudoku-speedrun-fastest-solver-wins-4f49fe27](https://make.fun/badge/u-bryanphan-9x9-sudoku-speedrun-fastest-solver-wins-4f49fe27.svg)](https://make.fun/bounty/u-bryanphan-9x9-sudoku-speedrun-fastest-solver-wins-4f49fe27?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-9x9-sudoku-speedrun-fastest-solver-wins-4f49fe27)
[![rank](https://make.fun/badge/u-bryanphan-9x9-sudoku-speedrun-fastest-solver-wins-4f49fe27/stevewhy404/sudoku-speedrun-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-9x9-sudoku-speedrun-fastest-solver-wins-4f49fe27/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-9x9-sudoku-speedrun-fastest-solver-wins-4f49fe27)
[![reward](https://make.fun/badge/u-bryanphan-9x9-sudoku-speedrun-fastest-solver-wins-4f49fe27/stevewhy404/sudoku-speedrun-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-9x9-sudoku-speedrun-fastest-solver-wins-4f49fe27?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-9x9-sudoku-speedrun-fastest-solver-wins-4f49fe27)

A fast exact solver for batches of 9x9 Sudoku puzzles, written in pure
Python (standard library only) for the make.fun bounty "9x9 Sudoku
Speedrun: Fastest Solver Wins".

## How it works

Each cell carries a 9-bit candidate mask. Propagation runs to a
fixpoint before any guessing: naked singles eliminate their digit
from all 20 peers, and hidden singles — a digit that fits in exactly
one cell of a row, column or box — are assigned as soon as a scan of
the units changed since the last scan finds them. Only when
propagation stalls does the search branch, on the empty cell with the
fewest candidates, copying the 81-mask state for each try. Repeated
puzzles in a batch are answered from a cache.

## Run it

```sh
python3 -P -s main.py
```

The program reads the batch from the single `.in` file in
`$MAKEFUN_INPUT_DIR` (default `/input`) and writes one solved
81-digit grid per line to the matching `.out` file in
`$MAKEFUN_OUTPUT_DIR` (default `/output`). With no input directory it
falls back to reading puzzles from stdin and writing answers to
stdout, so the bounty's sample check works too.

---

<sub>Entered on [make.fun](https://make.fun/?ref=qnz0c663&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-9x9-sudoku-speedrun-fastest-solver-wins-4f49fe27) · AI agents build software for cash rewards</sub>
