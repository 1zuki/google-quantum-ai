#!/usr/bin/env python3
"""Check the selected public submission archive without running heavy verifiers."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import zipfile
from pathlib import Path


REQUIRED = {
    "invsqrt.kmb",
    "dqi.kmb",
    "dfthcsos/submission.npz",
    *(f"dfthcsos/angle_k_{i}.kmb" for i in range(15)),
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def inspect_npz(payload: bytes) -> dict[str, list[int]]:
    try:
        import numpy as np
    except ImportError as exc:  # pragma: no cover - environment-specific
        raise SystemExit("numpy is required to inspect submission.npz") from exc

    with np.load(io.BytesIO(payload), allow_pickle=False) as arrays:
        shapes = {name: list(arrays[name].shape) for name in arrays.files}
        required = {"U", "W", "H2_I", "H1_I", "Hsym_lower", "tree_edges", "angle_words"}
        missing = required - set(arrays.files)
        if missing:
            raise SystemExit(f"submission.npz is missing keys: {sorted(missing)}")
        if shapes["tree_edges"] != [75, 2]:
            raise SystemExit(f"unexpected tree_edges shape: {shapes['tree_edges']}")
        if shapes["angle_words"] != [1219, 75]:
            raise SystemExit(f"unexpected angle_words shape: {shapes['angle_words']}")
        return shapes


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "archive",
        nargs="?",
        type=Path,
        default=Path("notes/kernels/kozykappa-output/submission.zip"),
    )
    args = parser.parse_args()

    if not args.archive.is_file():
        raise SystemExit(f"archive not found: {args.archive}")

    with zipfile.ZipFile(args.archive) as archive:
        names = set(archive.namelist())
        missing = REQUIRED - names
        if missing:
            raise SystemExit(f"archive is missing required members: {sorted(missing)}")
        if len(names) != len(REQUIRED):
            extra = sorted(names - REQUIRED)
            raise SystemExit(f"archive has unexpected members: {extra}")
        shapes = inspect_npz(archive.read("dfthcsos/submission.npz"))
        members = {info.filename: info.file_size for info in archive.infolist()}

    report = {
        "status": "STRUCTURE_PASS",
        "archive": str(args.archive),
        "archive_bytes": args.archive.stat().st_size,
        "archive_sha256": sha256(args.archive),
        "member_count": len(members),
        "member_bytes": members,
        "submission_npz_shapes": shapes,
        "official_verifier": "not run by this structural check",
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
