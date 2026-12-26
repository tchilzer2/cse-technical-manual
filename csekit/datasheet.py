"""Writes DATASHEET.md from the engine itself: every table is computed, none is typed.

    python -m csekit.datasheet            (rewrites DATASHEET.md; csekit.check compares it byte for byte)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

from . import __version__
from . import circuits as C
from . import fields as F
from .engine import HOSTS, Engine
from .nt import class_number, factorize, full_reptend, order, v2
from .part import catalog
from .plane import ORBITS, Plane, gate, full_reptend_counts

ROOT = Path(__file__).resolve().parents[1]
REGISTER_N = range(1, 7)


def fnum(x: float, nd: int = 10) -> str:
    if abs(x) < 5e-16:
        return "0"
    s = f"{x:.{nd}f}".rstrip("0").rstrip(".")
    return s


def fint(n: int) -> str:
    """Integer with thousands separators and a true minus sign."""
    return f"{n:,}".replace("-", "\u2212")


def fsign(n: int) -> str:
    """Signed integer (+1, 0, \u22121) with a true minus sign."""
    return "0" if n == 0 else (f"+{n}" if n > 0 else f"\u2212{-n}")


def factored(n: int) -> str:
    return " · ".join(f"{q}" if e == 1 else f"{q}^{e}" for q, e in factorize(n).items())


def table(head: list[str], rows: list[list]) -> str:
    out = ["| " + " | ".join(head) + " |", "|" + "|".join("---" for _ in head) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def register_planes() -> list[tuple[int, int]]:
    """Every prime whose base-10 period is 2^n, n = 1..6 (the prime factors of 10^(2^(n-1)) + 1), and 257, 65537."""
    out = []
    for n in REGISTER_N:
        for q in factorize(10 ** (2 ** (n - 1)) + 1):
            out.append((q, n))
    return out + [(257, 8), (65537, 16)]


def plane_ticks(p: int) -> str:
    pl = Plane(p)
    rows = []
    for t in range(pl.m):
        s = pl.s(t)
        g = gate(p, s)
        d = pl.digit(t)
        if g["hit"]:
            rows.append([t, pl.r(t), s, d, "Hit", g["c"], g["j"], fsign(g["u"]), g["K"],
                         {"01": "A", "25": "S", "34": "B"}[g["orbit"]]])
        else:
            rows.append([t, pl.r(t), s, d, "", "", "", "", "", ""])
    return table(["t", "r", "s = p + r", "digit into t", "3", "6: c", "9: j", "u", "K′", "orbit"], rows)


def section_planes() -> str:
    rows, vals = [], []
    for p, n in register_planes():
        c = Plane(p).counts()
        m, H, S, dl = c["m"], c["H"], c["S"], c["delta"]
        fr = full_reptend(p)
        h = class_number(-3 * p) if fr and p % 4 == 1 else None
        rows.append([fint(p), n, fint(m), "yes" if fr else "no", p % 3, p % 4, p % 9, fint(H), fint(S),
                     fint((H - S) // 2), fint(dl), h if h is not None else "–"])
        vals.append([fint(p), fnum((1 - 2 * H / m) ** 2), fnum((2 * dl / m) ** 2), fnum(H / m),
                     fnum((1 - 2 * S / m) ** 2), fnum(0.75 * (H - S) / m), fnum((1 - 1.5 * (H - S) / m) ** 2),
                     "1 / " + fnum(1 - H / m) + " / 1 / " + fnum(1 - 0.75 * (H - S) / m)])
    a = table(["p", "qubits n", "period m", "full reptend", "p mod 3", "p mod 4", "p mod 9", "Hits H", "still S",
               "moving each sign (H − S)/2", "δ (even − odd Hits)", "h(−3p)"], rows)
    b = table(["p", "Hit field P(0) = (1 − 2H/m)²", "Hit field P(m/2) = (2δ/m)²", "class field odd weight H/m",
               "still field P(0) = (1 − 2S/m)²", "trit field odd weight 3(H − S)/4m", "trit field P(0)",
               "Hadamard ladder 3 / 6 / still / 9"], vals)
    return a + "\n\n" + b


def section_spectra(p: int = 17) -> str:
    cols = {k: F.spectrum(F.field(p, k)) for k in F.PHASE_KINDS}
    cols.update({k: F.spectrum(F.amplitude(p, k), True) for k in F.AMP_KINDS})
    m = p - 1
    rows = [[k] + [fnum(cols[c][k]) for c in cols] for k in range(m)]
    rows.append(["odd total"] + [fnum(F.odd_weight(cols[c])) for c in cols])
    rows.append(["Hadamard P(0)"] + [fnum(F.hadamard_p0(F.field(p, c))) for c in F.PHASE_KINDS] + ["–"] * 3)
    return table(["k", "Hit", "class", "still", "trit", "swap", "still state", "class sign"], rows)


def section_catalog_planes() -> str:
    primes = sorted({p for x in catalog() for p, _ in x.planes})
    rows = []
    for p in primes:
        c = Plane(p).counts()
        fc = full_reptend_counts(p)
        assert full_reptend(p) and (c["H"], c["S"]) == (fc["H"], fc["S"])
        rows.append([fint(p), fint(c["m"]), v2(c["m"]), p % 3, p % 4, p % 9, fint(c["H"]), fint(c["S"]), fint(c["delta"])])
    return table(["p", "m = p − 1", "v2(m)", "p mod 3", "p mod 4", "p mod 9", "H", "S", "δ"], rows)


def section_parts() -> tuple[str, str]:
    ros, st = [], []
    for x in catalog():
        sh = x.sheet()
        ros.append([x.name, x.family, len(x.planes), " ".join(f"{p}:{d}" if d else f"{p}" for p, d in x.planes)])
        st.append([x.name, fint(x.T), v2(x.T), f"{fint(sh['ticks'][0])}, {fint(sh['ticks'][1])}",
                   " ".join(str(x.planes[i][0]) for i in x.flip_set),
                   f"`{sh['class_words'][0]}` `{sh['class_words'][1]}`", f"`{sh['trit_words'][0]}` `{sh['trit_words'][1]}`",
                   f"`{sh['orbits']}`", " ".join(str(x.planes[i][0]) for i in sh["still"]) or "–"])
    a = table(["part", "family", "planes", "roster p:dial (dial 0 not written)"], ros)
    b = table(["part", "T", "v2(T)", "ticks a, a + T/2", "flip set (planes)", "class words at a, a + T/2",
               "trit words at a, a + T/2", "orbit word", "still planes"], st)
    return a, b


def section_hosts() -> str:
    P = {x.name: x for x in catalog()}
    rows = []
    for name, parts in HOSTS.items():
        e = Engine([P[n] for n in parts])
        planes = [(j, i) for j, x in enumerate(e.parts) for i in range(len(x.planes))]
        top = sum(1 for j, x in enumerate(e.parts) if j in e.carriers for i in x.flip_set)
        base = e.base_readings()
        still = sum(1 for j, x in enumerate(e.parts) for i, ((p, _), s) in enumerate(zip(x.planes, base[j]))
                    if gate(p, s)["still"])
        tp = ", ".join(f"{e.parts[i].name} (Δ = {fint(e.delta[i])})" for i in e.time_parts) or "none"
        rows.append([name, len(parts), len(planes), f"{fint(e.L)} = {factored(e.L)}", v2(e.L), fint(e.X0),
                     ", ".join(e.parts[i].name for i in e.carriers), e.parts[e.c0].name, len(e.written), tp, top, still])
    return table(["host", "parts", "planes", "L", "v2(L)", "X(0)", "carriers", "first carrier c0 (free bit)",
                  "written bits", "time-carrying parts", "planes the Auxiliary Control mirrors", "still planes at X(0)"],
                 rows)


def section_hosts_parts() -> str:
    return table(["host", "parts, in coupling order"], [[k, ", ".join(v)] for k, v in HOSTS.items()])


def section_orbits() -> str:
    rows = []
    for K in range(6):
        c, j = 1 - K % 2, K % 3
        rows.append([K, c, j, "yes" if j == 2 else "no", {"01": "A", "25": "S", "34": "B"}[ORBITS[K]], (1 - K) % 6,
                     "–" if j == 2 else (j ^ c)])
    return table(["K′", "class c = 1 − (K′ mod 2)", "trit j = K′ mod 3", "still", "orbit", "half-turn partner 1 − K′",
                  "j XOR c (moving planes)"], rows)


def section_circuits() -> str:
    rows = []
    for f in sorted((ROOT / "circuits").glob("*.qasm")):
        t = f.read_text(encoding="utf-8")
        s = C.simulate(t)
        ops = ", ".join(f"{k} {v}" for k, v in sorted(s["counts"].items()))
        meas = sum(1 for l in t.splitlines() if l.startswith("measure"))
        rows.append([f"`{f.name}`", s["nq"], meas, ops or "–", C.two_qubit_count(t)])
    return table(["file", "qubits", "measured bits", "gates", "two-qubit estimate before routing"], rows)


def build() -> str:
    pa, pb = section_parts()
    parts = [
        "# Data sheet: Chilzer State Engine™ (CSE), 3-6-9 edition",
        "",
        f"Companion to [MANUAL.md](MANUAL.md). Written by `python -m csekit.datasheet` (csekit {__version__}); every "
        "number below is computed by the engine, and `python -m csekit.check` regenerates this file and compares it "
        "byte for byte. Notation: [MANUAL.md, chapter 1](MANUAL.md#1-notation-and-conventions). Decimals are exact "
        "values rounded to 10 places.",
        "",
        "## D1. The 3-6-9 gate on plane 7 and plane 17",
        "",
        "One turn of each plane at dial 0. *digit into t* is the digit written on the step from tick t − 1 to tick t. "
        "Orbit letters: A = K′ ∈ {0, 1}, S = the still pair {2, 5}, B = {3, 4}.",
        "",
        "**Plane 7** (1/7 = 0.142857…):",
        "",
        plane_ticks(7),
        "",
        "**Plane 17** (1/17 = 0.0588235294117647…), the plane of the published hardware runs:",
        "",
        plane_ticks(17),
        "",
        "## D2. The K′ orbits",
        "",
        "The half-turn acts on the joined clock as K′ → 1 − K′. Its three orbits are an invariant of every plane in "
        "every engine (MANUAL.md section 5.9).",
        "",
        section_orbits(),
        "",
        "## D3. Register planes: planes whose period is 2^n",
        "",
        "Such a plane fills an n-qubit register exactly (tick t = basis state |t⟩). For n = 1 to 6 these are all of "
        "them: the prime factors of 10^(2^(n−1)) + 1. 257 and 65537 are the full-reptend Fermat planes of 8 and 16 "
        "qubits. h(−3p) is the class number, counted by reduced forms, shown where E18 applies (full reptend, "
        "p ≡ 1 mod 4: δ = −(3/p)·h(−3p)).",
        "",
        section_planes(),
        "",
        "## D4. Plane 17: the full spectra of the 3-6-9 fields",
        "",
        "P(k) of the spectral readout for every outcome k = 0 … 15 (dial 0; a dial only shifts the field, which leaves "
        "every P(k) unchanged). Phase fields: Hit, class, still, trit. Amplitude states: swap sign, still, class sign.",
        "",
        section_spectra(17),
        "",
        "## D5. The planes of the parts catalog",
        "",
        "Every prime used by the 51 parts. All are full-reptend, so H and S follow the closed forms of MANUAL.md "
        "section 2.6 (checked here against a count over one turn); δ is the even-minus-odd Hit count at dial 0.",
        "",
        section_catalog_planes(),
        "",
        "## D6. The 51 certified parts: rosters",
        "",
        "From the Rotational Relationship Lab, part 2 (results/E31_parts.json, DOI 10.5281/zenodo.24791734); every "
        "part is recomputed here from its roster.",
        "",
        pa,
        "",
        "## D7. The 51 certified parts: the 3-6-9 sheet",
        "",
        "Words list the planes in roster order. Class word: c per plane. Trit word: j per plane. Orbit word: the K′ "
        "orbit of each plane (the same at both ticks). Still planes: planes with j = 2 at both ticks (only flip-set "
        "planes can be still and also change class; a still plane outside the flip set is fixed entirely).",
        "",
        pb,
        "",
        "## D8. The reference hosts",
        "",
        section_hosts_parts(),
        "",
        section_hosts(),
        "",
        "## D9. The plane-17 circuit set (`circuits/`)",
        "",
        "Gate counts are logical, before routing to a chip. The two-qubit estimate counts cx and cz as 1, cu1 as 2 and "
        "ccx as 6.",
        "",
        section_circuits(),
        "",
        "---",
        "",
        "Chilzer State Engine™ is a trademark of Thomas Michael Chilzer Jr. Data sheet: CC BY-NC 4.0 "
        "([LICENSE-DOCS.md](LICENSE-DOCS.md)).",
        "",
    ]
    return "\n".join(parts)


if __name__ == "__main__":
    text = build()
    (ROOT / "DATASHEET.md").write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote DATASHEET.md ({len(text.splitlines())} lines)")
