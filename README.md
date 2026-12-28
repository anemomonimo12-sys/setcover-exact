# Exact Set Cover Benchmark (Python)

Exact minimum set cover solver: for each instance in a batch, outputs the
fewest subsets covering the universe `{0..U-1}`, or `-1` if impossible.

`main.py` (Python 3.13, standard library only) reads the batch from the
single `.in` file in `MAKEFUN_INPUT_DIR` (default `/input`) and writes the
answers to the matching `.out` file in `MAKEFUN_OUTPUT_DIR` (default
`/output`); with no input file present it reads stdin and writes stdout.

Method: bitmask subsets with duplicate/dominated subsets removed, a greedy
upper bound, and iterative-deepening DFS from a lower bound, branching on
the uncovered element covered by the fewest subsets and pruning with a
disjoint-packing bound and a top-gains bound. Failed uncovered masks are
memoised, so every answer is the exact optimum.
