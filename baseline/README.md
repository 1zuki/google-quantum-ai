# Baseline

The selected starting point is the public Kozykappa notebook:

- `kozykappa/vqcc-34-01919-fast-circuits-smarter-carry`
- Local source: `notes/kernels/kozykappa/vqcc-34-01919-fast-circuits-smarter-carry.ipynb`
- Local archive: `notes/kernels/kozykappa-output/submission.zip`

## Download the inputs

Run from the repository root with `uv` and an authenticated Kaggle account that has access to the competition. Skip downloads you already have. Keep the archives outside Git.

```bash
competition=google-verifiable-quantum-circuit-compilation
uvx --from kaggle kaggle competitions download -c "$competition" -p data
unzip -n "data/$competition.zip" 'kickmix/*' 'verifiers/*' -d data/competition
uvx --from kaggle kaggle kernels output kozykappa/vqcc-34-01919-fast-circuits-smarter-carry \
  --file-pattern '^submission\.zip$' -p notes/kernels/kozykappa-output
uvx --from kaggle kaggle kernels output manwithacat/the-real-150k-was-the-friends-we-made \
  --file-pattern '^(submission\.zip|credits\.csv)$' -p notes/kernels/research/friends-jan-output
```

The [angle-loader notebook](../output/jupyter-notebook/angle-loaders.ipynb) checks both ZIP hashes against the [experiment ledger](../notes/experiments.md). Kaggle can change the default output. If a hash differs, select the historical output by appending `/VERSION` to the notebook slug. Do not change the pins to bypass the check.

## Check the baseline

Run the light structural check with:

```bash
uv run --python 3.13 --no-project --with numpy python scripts/check_baseline.py
```

Run the full official verifier with Python 3.13 and the downloaded competition
assets:

```bash
UV_CACHE_DIR=/tmp/uv-cache uv run --python 3.13 --no-project \
  --with numpy --with scipy python scripts/verify_baseline.py \
  --salt local-kozykappa --output artifacts/angle-loaders/baseline-replay.json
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

## Reproduce the angle-loader experiment

Run the small phase tests without Kaggle data. Then execute the notebook in a fresh Python 3.13 kernel. The notebook checks all three chemistry variants before writing `submission.zip` and `experiment.json` under `artifacts/angle-loaders/`. It never submits to Kaggle.

```bash
python3 -m unittest discover -s tests -v
UV_CACHE_DIR=/tmp/uv-cache OPENBLAS_NUM_THREADS=2 \
  uv run --python 3.13 --no-project --with numpy --with scipy --with nbformat \
  --with nbclient --with ipykernel python - <<'PY'
import nbformat
from nbclient import NotebookClient

notebook = nbformat.read('output/jupyter-notebook/angle-loaders.ipynb', as_version=4)
nbformat.validate(notebook)
NotebookClient(notebook, timeout=420, kernel_name='python3').execute()
for cell in notebook.cells:
    for output in cell.get('outputs', []):
        if output.output_type == 'stream':
            print(output.text, end='')
PY
```

Check the exported archive and run all three official verifiers. Allow space for the temporary extraction, including a 1 GB DQI circuit.

```bash
out=artifacts/angle-loaders
uv run --python 3.13 --no-project --with numpy python scripts/check_baseline.py "$out/submission.zip"
UV_CACHE_DIR=/tmp/uv-cache OPENBLAS_NUM_THREADS=2 \
  uv run --python 3.13 --no-project --with numpy --with scipy \
  python scripts/verify_baseline.py "$out/submission.zip" \
  --salt local-kozykappa --output "$out/replay-report.json"
```

## Local chemistry results, January 2, 2027

All three variants passed. Lower values are better in this table. Costs are rounded to the nearest integer.

| Variant | Toffolis | Instructions | Reaction depth | Chemistry cost |
| --- | ---: | ---: | ---: | ---: |
| Kozykappa | 12,798 | 727,984 | 1,658 | 242,895,129 |
| Public loader selection | 12,760 | 749,299 | 1,622 | 242,173,922 |
| Selection + phase compression | 12,760 | 708,023 | 1,622 | 242,173,922 |

Replacing loaders 1, 5, 7 and 11 saved 19 Toffolis per pass, or 38 total. These loaders came from すて via manwithacat's Friends compilation (`credits.csv`, chemistry entry `458d44ced43f`). This step accounts for the entire score gain.

Our phase rewrite removed 41,276 instructions relative to selection alone, or 19,961 relative to Kozykappa. It groups wires that share the same guarded CZ targets, computes their parity and undoes it after the CZs. Loader 10 kept its selected circuit because compression would increase reaction depth.

All variants recovered the same 91,425 angle words and used 128 angle qubits. The verifier samples measurement outcomes; passing does not prove every possible branch. Both error estimates were only about `3.9e-13` below `0.020`. Keep the fitted weights fixed unless you reverify them. This experiment reuses compiled circuits and does not include all generators needed for [prize eligibility](../notes/competition-research.md).
