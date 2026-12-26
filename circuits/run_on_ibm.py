"""Run, check and score the Chilzer State Engine(TM) 3-6-9 circuit set of the User's Technical Manual (chapter 9).

  python run_on_ibm.py local                       every circuit on Qiskit's simulator (no account); PASS/FAIL each
  python run_on_ibm.py plan  [backend]             compile for a real chip on one layout; gate counts and time
                                                   estimate; submits nothing
  python run_on_ibm.py run   [backend] [shots] [--yes] [--force]
                                                   one Sampler job after you confirm; saves record_<backend>_<job>.json
  python run_on_ibm.py score <record.json>         raw and readout-corrected scores, and the 3-6-9 readings

Every circuit of the set runs on ONE physical layout (chosen for the main circuit), so the calibration circuits
describe the same qubits, and readout is corrected by the PHYSICAL qubit each bit was measured on (the method of the
Rotational Relationship Lab, Phase 6, E42 v1.4.0). Uses the IBM account saved on this computer
(QiskitRuntimeService.save_account); this script never asks for, sees or stores your key.

Adapted from the Chilzer Clockworks Studio(TM) runner (DOI 10.5281/zenodo.25214175): the same loading, layout,
calibration and scoring code, with the readings of the 3-6-9 set. Written against qiskit 2.6.3,
qiskit-ibm-runtime 0.52.1, qiskit-aer 0.18.4. Chilzer State Engine: Thomas Michael Chilzer Jr.; code: Claude
(Anthropic), AI contributor.
"""
from __future__ import annotations

import datetime as dt
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SECONDS_PER_SHOT = 54 / (24 * 8192)  # Phase 6 E42: 24 circuits x 8,192 shots used 54 s of quantum time
LOCAL_SHOTS = 20000


def load_set():
    exp = json.loads((HERE / "expected.json").read_text(encoding="utf-8"))
    from qiskit import qasm2

    circuits = {c["file"]: qasm2.loads((HERE / c["file"]).read_text(encoding="utf-8")) for c in exp["circuits"]}
    return exp, circuits


def counts_to_probs(counts: dict, nbits: int) -> np.ndarray:
    p = np.zeros(2 ** nbits)
    for k, v in counts.items():
        p[int(k.replace(" ", ""), 2)] += v
    return p / max(p.sum(), 1)


def measmap(qasm_text: str) -> dict[int, int]:
    """Classical bit -> physical qubit it was measured on, read from the compiled circuit."""
    return {int(c): int(q) for q, c in re.findall(r"measure \$?q?\[?(\d+)\]? -> c\[(\d+)\]", qasm_text)}


def flip_rates(exp: dict, probs: dict, maps: dict) -> tuple[dict, dict]:
    """Per physical qubit: e0 = P(read 1 | prepared 0), e1 = P(read 0 | prepared 1), from the calibration circuits."""
    acc0: dict[int, list] = {}
    acc1: dict[int, list] = {}
    for c in exp["circuits"]:
        if c["role"] != "calibration":
            continue
        prep = c["expect"]["prepared"]
        n = len(prep)
        p = probs[c["file"]]
        for j in range(n):
            q = maps[c["file"]][j]
            want = int(prep[n - 1 - j])
            read1 = float(sum(p[y] for y in range(len(p)) if (y >> j) & 1))
            (acc0 if want == 0 else acc1).setdefault(q, []).append(read1 if want == 0 else 1 - read1)
    return {q: float(np.mean(v)) for q, v in acc0.items()}, {q: float(np.mean(v)) for q, v in acc1.items()}


def mitigate(p: np.ndarray, e0: list, e1: list) -> np.ndarray:
    """Tensored per-bit inverse of the readout confusion (borrowed method; as E42)."""
    n = int(round(math.log2(len(p))))
    t = np.asarray(p, float).reshape((2,) * n)
    for j in range(n):
        minv = np.linalg.inv(np.array([[1 - e0[j], e1[j]], [e0[j], 1 - e1[j]]]))
        t = np.moveaxis(np.tensordot(minv, t, axes=([1], [n - 1 - j])), 0, n - 1 - j)
    return t.reshape(-1)


def exact_vector(expect: dict, nbits: int) -> np.ndarray:
    v = np.zeros(2 ** nbits)
    if expect["kind"] == "bitstring":
        v[int(expect["bits"], 2)] = 1
    elif expect["kind"] == "calibration":
        v[int(expect["prepared"], 2)] = 1
    else:
        for k, x in expect["probs"].items():
            v[int(k, 2)] = x
    return v


def tv(a, b) -> float:
    return 0.5 * float(np.abs(np.asarray(a) - np.asarray(b)).sum())


def width(expect: dict) -> int:
    if expect["kind"] == "bitstring":
        return len(expect["bits"])
    if expect["kind"] == "calibration":
        return len(expect["prepared"])
    return len(next(iter(expect["probs"])))


def derived_from(probs: dict, exact: dict | None = None) -> dict:
    """The 3-6-9 readings of the set's plane (manual section 8.4), for any register plane (m = 2^n ticks): counts from
    the zero lines, the class number (|delta|) from the middle line, the odd-frequency weights, the Hadamard ladder and
    the half-turn signs of the amplitude states. For plane 17, m/2 = 8.
    P(0) is the square of 1 - 2H/m (Hit), 1 - 2S/m (still) and 1 - 3(H - S)/2m (trit). Each is >= 0 on every
    full-reptend plane; on a plane where one is negative (641: 2H > m) the sign is taken from the plane's data sheet
    (`exact`, the derived values of expected.json), never from the measurement."""
    sp = {k: probs[f"spec_{k}.qasm"] for k in ("hit", "class", "still", "trit")}
    m = len(sp["hit"])
    ex = exact or {}
    sg = {"hit": 1 if 2 * ex.get("hit_count", 0) <= m else -1,
          "still": 1 if 2 * ex.get("still_count", 0) <= m else -1,
          "trit": 1 if 3 * ex.get("moving_count", 0) <= 2 * m else -1}
    out = {
        "class_number": m / 2 * math.sqrt(max(sp["hit"][m // 2], 0)),
        "hit_count": m / 2 * (1 - sg["hit"] * math.sqrt(max(sp["hit"][0], 0))),
        "still_count": m / 2 * (1 - sg["still"] * math.sqrt(max(sp["still"][0], 0))),
        "moving_count": 2 * m / 3 * (1 - sg["trit"] * math.sqrt(max(sp["trit"][0], 0))),
    }
    for k, v in sp.items():
        out[f"odd_{k}"] = float(sum(v[1::2]))
        out[f"hadamard_{k}"] = float(probs[f"had_{k}.qasm"][0])
    for k in ("swap", "still_amp", "class_amp"):
        if f"qft_{k}.qasm" in probs:
            out[f"lowbit_{k}"] = float(sum(probs[f"qft_{k}.qasm"][1::2]))
    return out


def score(exp: dict, counts: dict, compiled: dict, verbose_label: str) -> tuple[bool, dict]:
    """Prints a table and returns (all PASS, report). PASS: a known answer read with P >= 0.999 (simulator) /
    reported only (hardware); a distribution within total-variation distance 0.02 (simulator) / reported (hardware)."""
    maps = {name: measmap(text) for name, text in compiled.items()}
    probs = {c["file"]: counts_to_probs(counts[c["file"]], width(c["expect"])) for c in exp["circuits"]}
    e0, e1 = flip_rates(exp, probs, maps)
    corrected = {}
    for c in exp["circuits"]:
        n = width(c["expect"])
        qs = [maps[c["file"]].get(j) for j in range(n)]
        if all(q in e0 and q in e1 for q in qs):
            corrected[c["file"]] = mitigate(probs[c["file"]], [e0[q] for q in qs], [e1[q] for q in qs])
        else:
            corrected[c["file"]] = probs[c["file"]]
    hardware = verbose_label != "simulator"
    ok_all, rows = True, []
    print(f"\n{exp['title']} ({verbose_label})")
    for c in exp["circuits"]:
        if c["role"] == "calibration":
            continue
        n = width(c["expect"])
        ex = exact_vector(c["expect"], n)
        raw, cor = probs[c["file"]], corrected[c["file"]]
        if c["expect"]["kind"] == "bitstring":
            k = int(c["expect"]["bits"], 2)
            ok = raw[k] >= 0.999
            line = f"  {c['file']:<26} P(exact answer) raw {raw[k]:.3f}  corrected {cor[k]:.3f}"
        else:
            ok = tv(raw, ex) <= 0.02
            line = f"  {c['file']:<26} distance from exact raw {tv(raw, ex):.3f}  corrected {tv(cor, ex):.3f}"
        if not hardware:
            line += "  PASS" if ok else "  FAIL"
            ok_all &= ok
        print(line)
        rows.append({"file": c["file"], "raw": raw.tolist(), "corrected": cor.tolist()})
    report = {"rows": rows, "readout_e0": e0, "readout_e1": e1}
    if exp.get("derived"):
        got = derived_from(corrected, exp["derived"])
        print("  3-6-9 readings (corrected) vs exact:")
        for k, v in exp["derived"].items():
            print(f"    {k:<16} {got[k]:.3f}   exact {v:.3f}")
            if not hardware and abs(got[k] - v) > (0.5 if k.endswith(("_number", "_count")) else 0.03):
                ok_all = False
        report["derived"] = got
    if not hardware:
        print("ALL PASS" if ok_all else "SOME FAILED")
    return ok_all, report


def local() -> int:
    from qiskit import qasm2, transpile
    from qiskit_aer import AerSimulator

    exp, circuits = load_set()
    sim = AerSimulator(seed_simulator=1)
    counts, compiled = {}, {}
    for name, qc in circuits.items():
        t = transpile(qc, sim, optimization_level=0, seed_transpiler=1)
        counts[name] = sim.run(t, shots=LOCAL_SHOTS).result().get_counts()
        compiled[name] = qasm2.dumps(qc)
    ok, _ = score(exp, counts, compiled, "simulator")
    return 0 if ok else 1


def service():
    try:
        from qiskit_ibm_runtime import QiskitRuntimeService

        return QiskitRuntimeService()
    except Exception as e:  # no saved account, or no network
        print(f"No saved IBM account could be used ({e.__class__.__name__}). See circuits/README.md to save one. Nothing was submitted.")
        raise SystemExit(2)


def compile_all(backend, exp, circuits):
    """Transpile the main circuit (expected.json layout_from) for a good layout, then every circuit on that same layout."""
    from qiskit import qasm2, transpile

    big = circuits[exp["layout_from"]]
    best = None
    for seed in range(8):
        t = transpile(big, backend, optimization_level=3, seed_transpiler=seed)
        n2 = sum(v for k, v in t.count_ops().items() if k in ("cz", "ecr", "cx"))
        if best is None or n2 < best[0]:
            best = (n2, seed, t)
    phys = list(best[2].layout.initial_index_layout(filter_ancillas=True)[: big.num_qubits])
    need = max(qc.num_qubits for qc in circuits.values())
    cmap = backend.coupling_map
    while len(phys) < need:  # as E42: an extra qubit (the Hadamard-test control) beside the top register qubit
        near = [q for a in (phys[big.num_qubits - 1], *phys) for q in cmap.neighbors(a) if q not in phys]
        phys.append(near[0])
    out = {}
    for name, qc in circuits.items():
        out[name] = transpile(qc, backend, optimization_level=3, initial_layout=phys[: qc.num_qubits], seed_transpiler=best[1])
    return out, phys, {n: qasm2.dumps(t) for n, t in out.items()}


def pick_backend(svc, exp, name):
    return svc.backend(name) if name else svc.least_busy(min_num_qubits=exp["qubits"], operational=True, simulator=False)


def plan(args) -> int:
    exp, circuits = load_set()
    backend = pick_backend(service(), exp, args[0] if args else None)
    out, phys, _ = compile_all(backend, exp, circuits)
    print(f"{exp['title']} on {backend.name}, physical qubits {phys}")
    for n, t in out.items():
        two = sum(v for k, v in t.count_ops().items() if k in ("cz", "ecr", "cx"))
        print(f"  {n:<26} two-qubit gates {two}")
    shots = exp["shots"]
    print(f"Estimated quantum time: about {len(out) * shots * SECONDS_PER_SHOT + 2:.0f} s for {len(out)} circuits x {shots} shots"
          " (estimate from the Phase 6 runs). Nothing was submitted.")
    return 0


def snapshot(backend, phys) -> dict:
    snap = {"backend": backend.name, "physical_qubits": list(phys)}
    try:
        t = backend.target
        snap["readout_error"] = {q: t["measure"][(q,)].error for q in phys}
        snap["t1_us"] = {q: backend.qubit_properties(q).t1 * 1e6 for q in phys}
        snap["t2_us"] = {q: backend.qubit_properties(q).t2 * 1e6 for q in phys}
    except Exception as e:  # calibration data is a record, not a requirement
        snap["note"] = f"calibration snapshot incomplete: {e.__class__.__name__}"
    return snap


def run(args) -> int:
    exp, circuits = load_set()
    flags = {a for a in args if a.startswith("--")}
    pos = [a for a in args if not a.startswith("--")]
    if exp["simulation_only"] and "--force" not in flags:
        print("This set is marked simulation only (see README.md). Nothing was submitted. Add --force to send it anyway.")
        return 3
    from qiskit_ibm_runtime import SamplerV2

    backend = pick_backend(service(), exp, pos[0] if pos else None)
    shots = int(pos[1]) if len(pos) > 1 else exp["shots"]
    out, phys, texts = compile_all(backend, exp, circuits)
    est = len(out) * shots * SECONDS_PER_SHOT + 2
    print(f"About to submit {len(out)} circuits x {shots} shots to {backend.name} (about {est:.0f} s of your quantum time).")
    if "--yes" not in flags and input("Continue? [y/N] ").strip().lower() != "y":
        print("Nothing was submitted.")
        return 0
    names = list(out)
    job = SamplerV2(mode=backend).run([out[n] for n in names], shots=shots)
    print(f"Submitted job {job.job_id()}; waiting for the result...")
    res = job.result()
    counts = {n: res[i].data.c.get_counts() for i, n in enumerate(names)}
    record = {"format": "cse-manual-run/1", "title": exp["title"], "backend": backend.name, "job_id": job.job_id(), "shots": shots,
              "created": dt.datetime.now(dt.timezone.utc).isoformat(), "layout": list(phys), "qasm": texts, "counts": counts,
              "calibration": snapshot(backend, phys)}
    path = HERE / f"record_{backend.name}_{job.job_id()}.json"
    path.write_text(json.dumps(record, indent=1), encoding="utf-8")
    print(f"Saved {path.name}")
    score(exp, counts, texts, backend.name)
    return 0


def score_cmd(args) -> int:
    if not args:
        print("Give the record file: python run_on_ibm.py score record_<backend>_<job>.json")
        return 2
    exp, _ = load_set()
    rec = json.loads(Path(args[0]).read_text(encoding="utf-8"))
    _, report = score(exp, rec["counts"], rec["qasm"], rec["backend"])
    out = Path(args[0]).with_name("score_" + Path(args[0]).name)
    out.write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(f"Saved {out.name}")
    return 0


def main(argv: list[str]) -> int:
    if not argv or argv[0] not in ("local", "plan", "run", "score"):
        print(__doc__)
        return 2
    cmd, rest = argv[0], argv[1:]
    return {"local": lambda: local(), "plan": lambda: plan(rest), "run": lambda: run(rest), "score": lambda: score_cmd(rest)}[cmd]()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
