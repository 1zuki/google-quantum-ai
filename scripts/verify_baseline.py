#!/usr/bin/env python3
"""Run the official three-task verifier on a local submission archive."""

from __future__ import annotations

import argparse
import json
import math
import sys
import tempfile
import zipfile
from pathlib import Path


REFERENCE_COSTS = {
    "invsqrt": 2_076_774.233715282,
    "dqi": 24_439_463_583_672.93,
    "dfthcsos": 3_355_599_588.3155375,
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "archive",
        nargs="?",
        type=Path,
        default=Path("notes/kernels/kozykappa-output/submission.zip"),
    )
    parser.add_argument(
        "--competition-dir",
        type=Path,
        default=Path("data/competition"),
        help="Downloaded competition assets containing kickmix/ and verifiers/.",
    )
    parser.add_argument("--salt", default="local-kozykappa")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("notes/baseline-local-verification.json"),
    )
    args = parser.parse_args()

    if sys.version_info[:2] != (3, 13):
        raise SystemExit(
            f"kickmix.so requires Python 3.13; got {sys.version_info.major}.{sys.version_info.minor}"
        )
    if not args.archive.is_file():
        raise SystemExit(f"archive not found: {args.archive}")

    sys.path[:0] = [str(args.competition_dir / "verifiers"), str(args.competition_dir / "kickmix")]
    import kickmix as km
    from dfthcsos import verify as verify_dfthcsos
    from dqi import verify_submission_dqi as verify_dqi
    from invsqrt import verify_submission_invsqrt as verify_invsqrt

    with tempfile.TemporaryDirectory(prefix="vqcc-baseline-") as temp_dir:
        submission = Path(temp_dir)
        with zipfile.ZipFile(args.archive) as archive:
            archive.extractall(submission)

        results = {}
        circuit = km.Circuit.from_file(str(submission / "invsqrt.kmb"), format="kmb")
        results["invsqrt"] = verify_invsqrt.verify(
            circuit, verify_invsqrt.ProblemSpecInvSqrt.for_n_p(10), salt=args.salt
        )

        circuit = km.Circuit.from_file(str(submission / "dqi.kmb"), format="kmb")
        results["dqi"] = verify_dqi.verify(
            circuit, verify_dqi.ProblemSpecDQI.benchmark_instance(), salt=args.salt
        )
        results["dfthcsos"] = verify_dfthcsos.verify(
            str(submission / "dfthcsos"), salt=args.salt
        )

    if any(result.get("status") != "PASS" for result in results.values()):
        raise SystemExit(json.dumps(results, indent=2, default=str))

    ratios = [REFERENCE_COSTS[task] / float(results[task]["score"]) for task in REFERENCE_COSTS]
    report = {
        "status": "PASS",
        "archive": str(args.archive),
        "salt": args.salt,
        "task_results": results,
        "reference_costs": REFERENCE_COSTS,
        "ratios": dict(zip(REFERENCE_COSTS, ratios)),
        "geometric_mean": math.prod(ratios) ** (1 / 3),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, default=str) + "\n")
    print(json.dumps(report, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
