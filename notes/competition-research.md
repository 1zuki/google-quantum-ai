# Google Verifiable Quantum Circuit Compilation — research digest

Research date: 2026-12-29.

This digest records the useful findings from the Kaggle competition pages, all
160 saved discussion topics, the public notebook index, and the first baseline
artifacts. Raw API responses remain local under `notes/raw/` and are ignored by
Git. The crawl saved 160 topic message files and recorded no remaining crawl
failures.

## Competition contract

- The submission is a ZIP with `invsqrt.kmb` or `.kmx`, `dqi.kmb` or `.kmx`, and
  `dfthcsos/` containing contiguous `angle_k_0` ... `angle_k_<n-1>` files plus
  `submission.npz`.
- The score is the geometric mean of the three reference-cost ratios:

  `Score = (cost_ref_invsqrt / cost_invsqrt * cost_ref_dqi / cost_dqi * cost_ref_dfthcsos / cost_dfthcsos) ** (1/3)`

- `invsqrt` cost is `Q * (Toffolis + T gates / 4)`.
- `dqi` cost is `R(epsilon_plus) * Q^2 * T`. Width is therefore a quadratic
  lever, not a cosmetic metric.
- `dfthcsos` cost is `lambda_eff * T * Q` over the full block encoding. ANGLE
  circuits wider than 128 qubits are rejected.
- The official verifiers are the authoritative contract. They check reversible
  behavior, scratch cleanup, phase, chemistry accuracy, and the DQI failure
  bound.
- The competition pages state that scoring takes about 45 minutes.

Competition files and page captures are saved in:

- `notes/raw/competition-pages.json`
- `notes/raw/competition-files.json`
- `notes/raw/public-leaderboard.json`

## Rules that affect implementation

### Submission limits and dates

- Maximum five submissions per day.
- Up to two final submissions.
- Entry and team-merger deadline: January 13, 2027, 23:59 UTC.
- Final submission and Longest Leader deadline: January 20, 2027, 23:59 UTC.

### Prize reproducibility

The host clarification in Topic 768065 is the important rule:

- Cash-prize artifacts must programmatically generate every submitted `.kmx` or
  `.kmb` file.
- Taking a public compiled circuit as generator input, embedding raw circuit
  text, or shipping unexplained gate/table dumps is not prize-safe.
- Official reference generators, eligible permissive open-source generators,
  and own generators are allowed with license notices and attribution.
- Saved structured fit/search parameters are allowed only with the optimization
  or search code and a deterministic generator path documented.
- The generator rule applies to all three tasks for overall and single-task
  prize eligibility.
- Public compiled circuits may still be reused for leaderboard ranking and
  medals under the clarified non-prize rule in Topics 752010 and 766279.

Working decision: build a source-generated pipeline from the start. A public
archive may be used as a local benchmark or a medal-oriented baseline, but it
must not become the only source of the final implementation if prize eligibility
matters.

## Technical findings from the discussion

### DQI

- The dominant public decoder family is around 900 qubits. Topic 771480 argues
  that reducing width is usually more valuable than a small Toffoli reduction
  because the metric contains `Q^2`.
- The decoder acts coherently. Data-dependent early exits are not safe just
  because they look useful in a classical per-shot simulator.
- At 102,400 shots, zero observed failures still pays the Clopper–Pearson floor.
  The verifier discussion reports `R(0) = 1.191260...`.
- One DQI failure increases `R` enough to create visible leaderboard noise. The
  discussion estimates roughly 0.153% geometric-mean movement per failure.
- Public score is therefore a noisy draw. Rank DQI candidates by expected cost,
  clean-draw probability, width, and Toffolis; do not rank only by one public
  score.
- Rare zero-divisor failures in the GF(2^24) inversion family were reported in
  Topic 772837. A zero-failure local run does not prove that the design is
  robust across salts.

### invsqrt

- The official domain is every integer `x` from 1 through 3,133,452.
- Topic 771910 showed that thousands of random tests can miss rare carry or
  boundary failures. Reported examples passed random tests but failed on rare
  carry-overflow inputs or near the 22-bit boundary.
- Use deterministic corner vectors before any expensive full verifier run:
  `x = 484`, `x = 4,617`, `x = 1,493,566`, powers of two with nearby offsets,
  and the 256 addresses just above the official maximum.
- A full official run is still required because the domain is exhaustive.
- The public search appears close to a local floor. New work should target a
  clearly measured structural lever, not repeated angle refits alone.

### DF-THC-SOS chemistry

- The chemistry task has strict gates on the encoded Hamiltonian, energy gap,
  normalization, and the 128-qubit ANGLE limit.
- Topic 771910 reports a sharp quantization cliff: a compact `C=44` candidate
  retained almost all trace but still failed an error gate. Reducing columns or
  B precision can improve a headline metric while invalidating the submission.
- The public chemistry frontier focuses on loader Toffolis, factorization shape,
  Givens trees, gauge choices, and quantized angle words.
- Topic 773857 reports that leaf coverage alone did not explain the frontier and
  that near-parallel “twin” leaves may matter. This is a hypothesis, not a
  verified causal result.
- Every chemistry experiment must log `lambda_eff`, `error_1`, `error_2`,
  `Lambda`, `E_gap`, ANGLE width, loader Toffolis, and the official status.

### Verification discipline

- Separate three values in every experiment: author-reported score,
  locally re-verified score, and Kaggle leaderboard score.
- Hash every selected artifact. Public notebook names and versions can change;
  the SHA-256 identifies the actual circuit bytes.
- Keep a negative-results ledger. Topic 773857 specifically points to the
  public negative-results collection as a way to avoid repeating dead ends.
- Do not call a score “verified” when a notebook explicitly skipped the
  official verifier.

## Public notebook and baseline selection

### Selected strong public candidate

`kozykappa/vqcc-34-01919-fast-circuits-smarter-carry`

- Notebook metadata: `notes/kernels/kozykappa/kernel-metadata.json`.
- Notebook source: `notes/kernels/kozykappa/vqcc-34-01919-fast-circuits-smarter-carry.ipynb`.
- Downloaded submission: `notes/kernels/kozykappa-output/submission.zip`.
- Archive SHA-256:
  `fb0a3a306708ad31358d85352fb33897a65d3f81946b0d74513628bfc677b518`.
- Archive structure: 18 required files, 15 chemistry loaders, `invsqrt.kmb`,
  `dqi.kmb`, and the chemistry `submission.npz`.
- The notebook reports `34.01919079` for its public-frontier geometric mean.
- The notebook reports chemistry at 3,188 CCX per pass and 12,798 chemistry
  Toffolis.
- Its fast path checks known hashes and explicitly skips official verification.
- Our local run under the official verifiers passed all three tasks at salt
  `local-kozykappa` and measured geometric mean `33.96724527`.
- The local task results were `invsqrt=58,522.3689`, `dqi=305,723,908,582.4`,
  and `dfthcsos=242,895,129.4933`.
- DQI had one value error in 102,400 shots, so its local draw cost differs from
  the notebook's public draw. This is expected draw noise, not a contradiction.

This is the chosen optimization starting point because it is the strongest
reproducible public notebook artifact found in the score-oriented search. The
archive is kept outside Git because it contains a roughly 1 GB uncompressed DQI
circuit.

### Verified fallback

`heliosli/baseline-pipeline-v1-starter`

- Notebook source: `notes/kernels/heliosli/baseline-pipeline-v1-starter.ipynb`.
- Downloaded submission: `notes/kernels/heliosli-output/submission.zip`.
- Its Kaggle run copied files, checked SHA-256 values, and ran the three
  unmodified official verifiers.
- Reported result: `invsqrt` ratio 21.0106, `dqi` ratio 65.1066,
  `dfthcsos` ratio 10.6621, geometric mean 24.4325.

This is the correctness reference for the local harness. It is older and weaker
than the selected Kozykappa candidate, so it is not the main optimization target.

The selected Kozykappa archive passes the local structural check and the full
official verifier under an isolated Python 3.13 runtime. All three tasks pass.
The local geometric mean is `33.96724527` at salt `local-kozykappa`; the public
notebook's `34.01919079` uses a different DQI draw.

## Current public board snapshot

The saved public leaderboard snapshot has the following top row at crawl time:

- Entangled Team: 38.09791, submitted December 28, 2026.

The full snapshot is in `notes/raw/public-leaderboard.json`. This is a live
leaderboard observation, not a claim about the selected notebook’s score.

## First implementation plan

1. Keep the Kozykappa archive as the strong local baseline and record its hash.
2. Download the official verifier scripts and `kickmix.so` into ignored local
   data, then run the full official verifier once if memory and runtime allow.
3. Add deterministic invsqrt corner tests before any circuit edit.
4. Build an experiment ledger with per-task costs, verifier status, archive hash,
   DQI salt/failure count, and geometric mean.
5. Work on one structural hypothesis at a time. Prioritize DQI width or a
   provably safe invsqrt live-wire/carry change over cosmetic instruction edits.
6. Keep a source-generated path for any new circuit. Public compiled files are
   benchmark inputs only unless the goal is explicitly leaderboard/medal work.

## Crawl and provenance

- Topic index pages: `notes/raw/topics/page-1.json` through `page-8.json`.
- Full topic messages: `notes/raw/messages/<topic-id>.json`.
- Public notebook index: `notes/raw/kernels-page-1.json` and
  `notes/raw/notebook-search.json`.
- Competition overview pages: `notes/raw/competition-pages.json`.
- All saved discussion data was retrieved through the authenticated Kaggle CLI
  or Python client on December 29, 2026.
