# Exposure ledger

Every look at simulated risk values before and after the seal. Seeds 0 to 99 are the development pool; evaluation seeds start at 1000 and are not touched before the seal.

| date | what was looked at | seeds | n values | r values | purpose |
|---|---|---|---|---|---|
| 2026-12-02 | one timing cell, risks printed | 0 | 2048 | 2 | preflight timing (2.7 s per cell) |
| 2026-12-02 | baseline: tuned risks, exponents, ratio slopes | 0 to 4 | 128 to 2048 | 0.5, 2 | baseline fidelity and discriminating-power check |
| 2026-12-02 | top-5 bias share, one cell each | 0 | 128 | 0.5, 2 | smoke test of a candidate mechanism check (dropped) |
| 2026-12-02 | tuning slopes recomputed from the baseline file | 0 to 4 | 128 to 2048 | 0.5, 2 | trial of the replacement mechanism check |
| 2026-12-02 | sealed evaluation: tuned risks, endpoint, secondary measures | 1000 to 1019 | 128 to 2048 | 0.5, 2 | the registered extension run (first and only look) |
