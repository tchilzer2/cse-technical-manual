"""The plane-17 3-6-9 circuit set (manual chapter 9): every file of circuits/ is written by plane_set and checked
by csekit.check, which regenerates the set and compares it byte for byte.

    python -m csekit.export [outdir]      (default: circuits/)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from . import circuits as C
from .plane import Plane
from . import fields as F
from .circuits import QasmBuilder

ROOT = Path(__file__).resolve().parents[1]
DATE = "2026-12-26"
HEADER = ("Chilzer State Engine(TM) User's Technical Manual, circuit set: plane {p} at dial {dial}, the 3-6-9 gate on {n} qubits\n"
          "Tick t = basis state |t>, tick bit j = q[j]; the Auxiliary Control is X on the top qubit q[{top}]\n"
          "This circuit: {what}\n"
          "Made {date} by csekit {ver}; exact answer in expected.json (computed by simulation of this very text)\n"
          "Chilzer State Engine: Thomas Michael Chilzer Jr.; manual and code: Claude (Anthropic), AI contributor")

FIELD_TEXT = {"hit": "the Hit field (the 3)", "class": "the class field (the 6)",
              "still": "the still field (the 9, its fixed point)", "trit": "the trit field (the 9, its reflection)"}
AMP_TEXT = {"swap": "the swap-sign state (moving Hits carry u = +-1), then the QFT",
            "still_amp": "the still state (1 on still Hits), then the QFT",
            "class_amp": "the class-sign state ((-1)^c on Hits), then the QFT"}


def _qiskit_key(y: int, width: int) -> str:
    return format(y, f"0{width}b")


def _dist_expect(dist: np.ndarray, width: int) -> dict:
    return {"kind": "distribution",
            "probs": {_qiskit_key(y, width): float(p) for y, p in enumerate(dist) if p > 1e-15}}


def _calibration(nq: int, qubits: list[int], prepared: int, what: str, hdr: str) -> str:
    c = QasmBuilder(nq)
    for j, q in enumerate(qubits):
        if prepared >> j & 1:
            c.x(q)
    return c.qasm(hdr.format(what=what), qubits)


def plane_set(p: int = 17, dial: int = 0, outdir: Path | None = None, with_amplitude: bool = True) -> dict[str, str]:
    """Returns {file name: text}; writes them to outdir when given."""
    from . import __version__
    m = Plane(p).m
    n = m.bit_length() - 1
    if m != 2 ** n or n < 2:
        raise ValueError(f"plane {p} has period {m}: a circuit set needs a register plane (period 2^n, n >= 2)")
    cnt = Plane(p, dial).counts()
    if not cnt["H"] > cnt["S"] > 0:
        raise ValueError(f"plane {p} has H = {cnt['H']}, S = {cnt['S']}: the full 3-6-9 set needs both still and moving Hits")
    hdr = HEADER.format(p=p, n=n, top=n - 1, dial=dial, what="{what}", date=DATE, ver=__version__)
    files: dict[str, str] = {}
    exp_rows = []
    for kind in F.PHASE_KINDS:
        f = F.field(p, kind, dial)
        for aux in (False, True):
            name = f"spec_{kind}{'_x' if aux else ''}.qasm"
            txt = C.spectral_qasm(f, hdr.format(what="spectral readout of " + FIELD_TEXT[kind]
                                                + (", with the Auxiliary Control" if aux else "")), aux)
            files[name] = txt
            exp_rows.append({"file": name, "role": "field", "expect": _dist_expect(C.simulate(txt)["dist"], n)})
        name = f"had_{kind}.qasm"
        txt = C.hadamard_qasm(f, hdr.format(what="Hadamard test of the Auxiliary Control on " + FIELD_TEXT[kind]))
        files[name] = txt
        exp_rows.append({"file": name, "role": "field", "expect": _dist_expect(C.simulate(txt)["dist"], 1)})
    if with_amplitude:
        for kind in F.AMP_KINDS:
            name = f"qft_{kind}.qasm"
            txt = C.to_qasm2(C.swap_sign_circuit(F.amplitude(p, kind, dial)))
            txt = txt.replace('include "qelib1.inc";\n',
                              'include "qelib1.inc";\n' + "".join(f"// {l}\n" for l in hdr.format(
                                  what=AMP_TEXT[kind] + " (Qiskit StatePreparation and QFTGate, in u3 + cx)").splitlines()), 1)
            files[name] = txt
            exp_rows.append({"file": name, "role": "field", "expect": _dist_expect(C.simulate(txt)["dist"], n)})
    reg = list(range(n))
    for prep, label in ((0, "0" * n), ((1 << n) - 1, "1" * n)):
        name = f"cal_{label}.qasm"
        files[name] = _calibration(n + 1, reg, prep, f"readout calibration of the tick register, prepared {label}", hdr)
        exp_rows.append({"file": name, "role": "calibration", "expect": {"kind": "calibration", "prepared": label}})
    for prep in (0, 1):
        name = f"cal_a{prep}.qasm"
        files[name] = _calibration(n + 1, [n], prep, f"readout calibration of the ancilla q[{n}], prepared {prep}", hdr)
        exp_rows.append({"file": name, "role": "calibration", "expect": {"kind": "calibration", "prepared": str(prep)}})
    derived = {}
    for kind in F.PHASE_KINDS:
        pr = F.predicted(p, kind, dial)
        derived[f"odd_{kind}"] = pr["odd"]
        derived[f"hadamard_{kind}"] = pr["hadamard"]
    c = F.predicted(p, "hit", dial)
    derived.update(hit_count=c["H"], still_count=c["S"], moving_count=c["H"] - c["S"],
                   class_number=float(m / 2 * np.sqrt(F.spectrum(F.field(p, "hit", dial))[m // 2])))
    if with_amplitude:
        for kind in F.AMP_KINDS:
            derived[f"lowbit_{kind}"] = F.odd_weight(F.spectrum(F.amplitude(p, kind, dial), True))
    expected = {"format": "cse-manual-circuits/1", "title": f"Plane {p}, dial {dial}: the 3-6-9 gate on {n} qubits",
                "plane": p, "dial": dial, "date": DATE, "qubits": n + 1, "measured_bits": n, "shots": 4000,
                "simulation_only": p != 17, "layout_from": "spec_class.qasm", "derived": derived, "circuits": exp_rows}
    files["expected.json"] = json.dumps(expected, indent=1) + "\n"
    if outdir is not None:
        outdir.mkdir(parents=True, exist_ok=True)
        for name, txt in files.items():
            (outdir / name).write_text(txt, encoding="utf-8", newline="\n")
    return files


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "circuits"
    fs = plane_set(17, 0, out)
    print(f"wrote {len(fs)} files to {out}")
