# Baseline

The selected starting point is the public Kozykappa notebook:

- `kozykappa/vqcc-34-01919-fast-circuits-smarter-carry`
- Local source: `notes/kernels/kozykappa/vqcc-34-01919-fast-circuits-smarter-carry.ipynb`
- Local archive: `notes/kernels/kozykappa-output/submission.zip`

Run the light structural check with:

```bash
python3 scripts/check_baseline.py
```

Run the full official verifier with Python 3.13 and the downloaded competition
assets:

```bash
UV_CACHE_DIR=/tmp/uv-cache uv run --python 3.13 --no-project \
  --with numpy --with scipy python scripts/verify_baseline.py
```

The archive is intentionally not committed. It contains a very large DQI
circuit after decompression. The research digest records its SHA-256, reported
score, provenance, and verification status.

The selected notebook reports `34.01919079`, but its fast path skips the official
verifiers. Our local official-verifier run passes all three tasks and measures
`33.96724527` at salt `local-kozykappa`. The difference is DQI draw noise: the
local run had one value error in 102,400 shots. The older Heliosli starter is a
verified fallback and reports a 24.4325 geometric mean.

The host default is Python 3.14, while Kaggle's bundled `kickmix.so` targets
Python 3.13. The verifier was run successfully in an isolated Python 3.13
environment.
