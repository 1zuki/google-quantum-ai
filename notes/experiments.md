# VQCC experiment and submission ledger

## Local verification

Each row passed all three official local verifiers. Task costs are rounded to three decimals (lower is better). The geometric mean uses the unrounded costs (higher is better).

| Date | Archive | Salt | Inverse cost | DQI cost | Chemistry cost | Geometric mean |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| 2026-12-29 | [Kozykappa](baseline-local-verification.json) | `local-kozykappa` | 58,522.369 | 305,723,908,582.403 | 242,895,129.493 | 33.96724527 |
| 2026-12-29 | [Atakan Carry V2](https://www.kaggle.com/code/atakanaldemir/qcc-carry-paths-and-phase-budgets) | `carry-local` | 58,522.371 | 305,727,719,538.801 | 242,895,129.741 | 33.96710380 |
| 2027-01-02 | [Angle loaders](../output/jupyter-notebook/angle-loaders.ipynb) | `local-kozykappa` | 58,522.369 | 305,723,908,582.403 | 242,173,921.889 | 34.00093065 |

Compare the angle loaders to Kozykappa: **+0.03368537** at the same salt, with identical inverse and DQI results. Each local run had one DQI value error in 102,400 shots. The salt and circuit affect sampling. Do not compare a local mean directly to a leaderboard score.

## Kaggle submissions

| Date (UTC) | Archive | Reference | Status | Public score |
| --- | --- | --- | --- | ---: |
| 2026-12-29 | Atakan Carry V2 | `60678705` | COMPLETE | 34.01910 |

Checked with `kaggle competitions submissions -c google-verifiable-quantum-circuit-compilation` on January 2, 2027. The angle-loader archive has not been submitted.

## January 2 chemistry experiments

- A truth-table scan found no individual CCX gates replaceable by a linear XOR in the cases tested. Testing 8,910 weight-column pairs at rotation breakpoints did not lower cost.
- Selecting four compatible public loaders saved 38 Toffolis. Guarded phase compression then removed 41,276 instructions with no further cost change. See the [three-way comparison and replay commands](../baseline/README.md#reproduce-the-angle-loader-experiment).
- The full verifier ran on `artifacts/angle-loaders/candidate.zip`. The notebook reproduced the same ZIP as `artifacts/angle-loaders/submission.zip`. Local results are in `full-report.json` and `experiment.json` in that directory.

## ZIP fingerprints (SHA-256)

| Archive | Digest |
| --- | --- |
| [Kozykappa baseline](https://www.kaggle.com/code/kozykappa/vqcc-34-01919-fast-circuits-smarter-carry) | `fb0a3a306708ad31358d85352fb33897a65d3f81946b0d74513628bfc677b518` |
| Atakan Carry V2 | `2c0937a3fafc3f129e0cf4e37ac14c604c8c42055de6329a83fc2c9de6fe804c` |
| [Friends donor, January 2](https://www.kaggle.com/code/manwithacat/the-real-150k-was-the-friends-we-made) | `b98c29a294628ed5244bd24d5408c7d65d830c492e0a81390bb1464967793607` |
| Angle loaders | `818ec6c336a61cd665d40c0844b9a5ac58b7a6a0dfc1f50a95bf897110857ee2` |
