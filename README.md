# Queue-Propagated Futoshiki: Chain Bounds, Hidden Singles, MRV

[![make.fun](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/vansouthrace/futoshiki-blitz-dec17/rank.svg)](https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/vansouthrace/futoshiki-blitz-dec17/reward.svg)](https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

A fast Futoshiki solver in pure Python 3.13 (standard library only), built for the
[make.fun competition](https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989).
Each test file holds up to 32 puzzles (N from 4 to 8, mostly 7x7 and 8x8 with
minimal clues), every puzzle has a unique solution, and the fastest correct
solver wins.

## Run

Judged mode: the program reads the only `<id>.in` file in `MAKEFUN_INPUT_DIR`
(fallback `/input`) and writes the solved grids to `<id>.out` in
`MAKEFUN_OUTPUT_DIR` (fallback `/output`).

```sh
python3 -P -s main.py
```

Local hand run: with no input file present it reads stdin and prints to stdout.

```sh
python3 -P -s main.py < puzzle.in
```

Input format: first line `T`, then per puzzle a line `N K`, N lines of N
integers (0 for empty, 1..N for givens), then K lines `r1 c1 r2 c2` meaning
cell (r1, c1) must be smaller than cell (r2, c2). Output is the solved grid per
puzzle, N lines of N space-separated integers, in input order.

## How it works

Plain backtracking times out on minimal-clue 8x8 grids, so the solver never
guesses until propagation has squeezed every domain it can:

- **Bitmask domains.** Each cell holds a bitmask of candidate values, so domain
  tests, trims, and population counts are single integer operations.
- **Inequality-chain bounds.** Before search, longest-chain relaxation over the
  inequality DAG gives every cell a lower and upper bound (a cell that must sit
  below three others cannot exceed N-3), shrinking the initial domains.
- **Work-queue propagation.** Whenever a domain shrinks, the cell is queued.
  A singleton removes its value from all row and column peers. An inequality
  `a < b` trims `a` to values below the maximum of `b` and `b` to values above
  the minimum of `a`, using precomputed less-than and greater-than masks.
- **Hidden singles.** When the queue drains, each row and column is scanned
  with two bitmask accumulators (values seen once, values seen twice); a value
  that fits in exactly one cell is assigned there and propagation resumes.
- **MRV branching.** Search picks the unsolved cell with the fewest candidates
  (ties broken by inequality degree), copies the domain list, and recurses.
- **Lean startup.** Only `os` and `sys` are imported, input is parsed with one
  `data.split()` pass, and per-size peer/unit/mask tables are cached across
  puzzles of the same N.

On the kit practice file (31 puzzles) the solver reproduces the reference
output exactly and finishes in roughly a tenth of a second including process
startup on a shared VM, far inside the 1.9 second per-file cap.

## License

MIT, see [LICENSE](LICENSE).
