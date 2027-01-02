"""Select compatible chemistry loaders and simplify conditional CZ layers."""

import io
from itertools import groupby
from pathlib import Path
import re
import shutil
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


CZ = re.compile(r"CZ (q\d+) (q\d+) if (b\d+)")


def _compress_layer(edges, guard):
    # Two identical CZs with the same guard cancel. Represent the rest as a graph.
    neighbors = {}
    for a, b in edges:
        neighbors.setdefault(a, set()).symmetric_difference_update({b})
        neighbors.setdefault(b, set()).symmetric_difference_update({a})

    # Group vertices with identical neighborhoods. They cannot be adjacent.
    # For common targets T, sum_i sum_j x_i*t_j = (XOR_i x_i)*(XOR_j t_j)
    # over GF(2). Compute only the first parity, then undo the CXs.
    groups = {}
    for wire, targets in neighbors.items():
        if len(targets) > 2:
            groups.setdefault(frozenset(targets), []).append(wire)
    for group in groups.values():
        pivot, *rest = group
        targets = sorted(neighbors[pivot])
        if not rest or len(targets) <= 2:
            continue
        ladder = [f"CX {wire} {pivot}" for wire in rest]
        yield from ladder
        for target in targets:
            yield f"CZ {pivot} {target} if {guard}"
            neighbors[target].difference_update(group)
        yield from reversed(ladder)
        for wire in group:
            neighbors[wire].clear()

    for a, targets in neighbors.items():
        for b in sorted(targets):
            if a < b:
                yield f"CZ {a} {b} if {guard}"


def compress_phases(text: str) -> str:
    """Optimize contiguous, equally guarded CZs in canonical Kickmix text."""
    def guard(line):
        match = CZ.fullmatch(line)
        return match[3] if match else None

    output = []
    for bit, block in groupby(text.splitlines(), key=guard):
        if bit is None:
            output.extend(block)
            continue
        lines = list(block)
        edges = [line.split()[1:3] for line in lines]
        shorter = list(_compress_layer(edges, bit))
        output.extend(shorter if len(shorter) < len(lines) else lines)
    return "\n".join(output)


def optimize_loaders(base: ZipFile, donor: ZipFile, work: Path):
    """Stage three chemistry families. Only swap loaders for the same word table."""
    import kickmix as km
    import numpy as np

    table = "dfthcsos/submission.npz"
    payload = base.read(table)
    with np.load(io.BytesIO(payload)) as original, np.load(io.BytesIO(donor.read(table))) as other:
        for key in ("tree_edges", "angle_words"):
            if not np.array_equal(original[key], other[key]):
                raise ValueError(f"donor differs in {key}")
    for name in ("baseline", "selected", "compressed"):
        directory = work / name
        directory.mkdir()
        (directory / "submission.npz").write_bytes(payload)

    rows = []
    for k in range(15):
        filename = f"angle_k_{k}.kmb"
        inputs = [z.read(f"dfthcsos/{filename}") for z in (base, donor)]
        circuits = [km.Circuit.from_file(io.BytesIO(data), format="kmb") for data in inputs]
        counts = [c.operation_statistics().num_toffoli_like for c in circuits]
        # Prefer the baseline on ties. These pinned circuits have unconditional CCXs.
        index = int(counts[1] < counts[0])
        selected = circuits[index]
        candidate = km.Circuit(compress_phases(str(selected)))
        if candidate.operation_statistics().num_toffoli_like != counts[index]:
            raise ValueError(f"unexpected Toffoli count after compression: {filename}")
        if (candidate.reaction_depth() > selected.reaction_depth()
                or candidate.num_qubits > selected.num_qubits or len(candidate) >= len(selected)):
            candidate = selected
        (work / "baseline" / filename).write_bytes(inputs[0])
        (work / "selected" / filename).write_bytes(inputs[index])
        candidate.to_file(work / "compressed" / filename, format="kmb")
        rows.append({"loader": k, "base_ccx": counts[0], "selected_ccx": counts[index],
                     "ops_saved": len(selected) - len(candidate)})
    return rows


def export_archive(base: ZipFile, chemistry: Path, output: Path):
    """Stream the two unmodified circuits; use fixed timestamps for reproducibility."""
    with ZipFile(output, "x") as archive:
        for name in sorted(base.namelist()):
            entry = ZipInfo(name)
            entry.compress_type = ZIP_DEFLATED
            with archive.open(entry, "w") as dest:
                if name.startswith("dfthcsos/"):
                    dest.write((chemistry / Path(name).name).read_bytes())
                else:
                    with base.open(name) as src:
                        shutil.copyfileobj(src, dest, length=1 << 20)
