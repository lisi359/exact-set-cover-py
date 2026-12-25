# Exact Set Cover (Python)

Entry for [Exact Set Cover Benchmark (Python)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918) on make.fun.

![make.fun competition](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)
![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/lisi359/exact-set-cover-py/rank.svg)
![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/lisi359/exact-set-cover-py/reward.svg)

`main.py` reads the batch in `/input/<id>.in` and writes the exact minimum
number of subsets covering each universe (or `-1`) to `/output/<id>.out`,
one answer per line. With no `/input` it reads stdin and writes stdout, so
the brief's sample runs locally.

Method: subsets as int bitmasks with dominated sets dropped, a greedy upper
bound, packing and size lower bounds, and an iterative-deepening decision
search branching on a minimum-degree uncovered element (located via
precomputed degree masks) with failed-state memoisation. Exact optima only.

Verified locally: all four public examples byte-identical to the kit
reference outputs; 600 random small instances cross-checked against brute
force with no mismatches; practice/large batches run in about 0.33s/0.28s
wall including Python start on the build machine.

MIT licensed.
