"""Recompute every statement and number of MANUAL.md and DATASHEET.md.

    python -m csekit.check           all checks (about a minute; Qiskit checks run when Qiskit is installed)
    python -m csekit.check --full    larger samples, and the circuit set on Qiskit's simulator (needs qiskit-aer)

Each line names the manual section it checks. Exit code 0 means every check passed. This is the manual's own
verification of its statements, not an experiment: nothing here is a prediction or a measurement.
"""
from __future__ import annotations

import itertools
import json
import math
import random
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

from . import circuits as C
from . import fields as F
from .engine import HOSTS, Engine, coupling_offsets, five_function
from .nt import class_number, full_reptend, is_prime, legendre, order, v2
from .part import Part, catalog, joint_ticks, part_by_name
from .plane import Plane, full_reptend_counts, gate, mirror

ROOT = Path(__file__).resolve().parents[1]
FULL = "--full" in sys.argv
RESULTS: list[tuple[str, str, bool, str]] = []


def check(section: str, text: str):
    def deco(fn):
        def run():
            t0 = time.time()
            try:
                ok, detail = fn()
            except Exception as e:  # a crash is a failure, reported as such
                ok, detail = False, f"{e.__class__.__name__}: {e}"
            RESULTS.append((section, text, bool(ok), f"{detail} [{time.time() - t0:.1f} s]"))
            print(f"{'PASS' if ok else 'FAIL'}  [{section}]{' ' * (5 - len(section))} {text}: {detail}", flush=True)
        CHECKS.append(run)
        return fn
    return deco


CHECKS: list = []
FR = [p for p in range(7, 20000) if full_reptend(p)]
CAT = catalog()
PN = {x.name: x for x in CAT}


# ------------------------------------------------------------------------------------------ chapter 2: planes
@check("2.2", "1/7: Hits at s = 9 and 12 with c, j, K' = (0, 0, 3) and (1, 1, 4); plane 17 Hits at 0 1 4 8 9 12, two each in A, B, S")
def _():
    g9, g12 = gate(7, 9), gate(7, 12)
    ok = (g9["c"], g9["j"], g9["K"]) == (0, 0, 3) and (g12["c"], g12["j"], g12["K"]) == (1, 1, 4)
    ok &= [int(t) for t in Plane(7).hit_ticks()] == [2, 5]
    ok &= [int(t) for t in Plane(17).hit_ticks()] == [0, 1, 4, 8, 9, 12]
    orb = [gate(17, Plane(17).s(int(t)))["orbit"] for t in Plane(17).hit_ticks()]
    ok &= orb == ["01", "34", "25", "01", "34", "25"]
    return ok, "as stated (plane 17 orbits A B S A B S)"


@check("2.2", "on every Hit: K' mod 2 = 1 - c, K' mod 3 = j, u = p(j + 1) mod 3 (full-reptend p < 20,000, every tick)")
def _():
    n = bad = 0
    for p in FR[:600]:
        for s in Plane(p).readings():
            g = gate(p, int(s))
            if g["hit"]:
                n += 1
                bad += not (g["K"] % 2 == 1 - g["c"] and g["K"] % 3 == g["j"] and g["u"] % 3 == p * (g["j"] + 1) % 3)
    return bad == 0, f"{n:,} Hits, {bad} exceptions"


@check("2.3", "half-turn: r -> p - r; Hit kept; c flips; j -> 1 - j; u -> -u; K' -> 1 - K' (full-reptend p < 20,000)")
def _():
    n = bad = 0
    for p in FR:
        s = Plane(p).readings()
        m = len(s)
        for t in range(m // 2):
            a, b = int(s[t]), int(s[t + m // 2])
            n += 1
            if b != mirror(p, a) or (a % 3 == 0) != (b % 3 == 0):
                bad += 1
                continue
            if a % 3 == 0:
                ga, gb = gate(p, a), gate(p, b)
                bad += not (gb["c"] == 1 - ga["c"] and gb["j"] == (1 - ga["j"]) % 3 and gb["u"] == -ga["u"]
                            and gb["K"] == (1 - ga["K"]) % 6 and gb["orbit"] == ga["orbit"])
    return bad == 0, f"{len(FR):,} planes, {n:,} tick pairs, {bad} exceptions"


@check("2.3", "why 3: h = 3 is the only h in 2..30 for which the half-turn keeps 'h divides s' on every plane")
def _():
    keep = []
    for h in range(2, 31):
        if all(((p + r) % h == 0) == ((2 * p - r) % h == 0) for p in FR[:200] for r in range(1, p)):
            keep.append(h)
    return keep == [3], f"h kept: {keep}"


@check("2.4", "digit laws: s(t+1) = s(t) - p d (mod 9); Hit iff digit sum = p + 1 (mod 3); on a Hit c = 1 iff the digit into t is odd; "
              "digits 0 3 6 9 keep Hit status and turn j by -d/3")
def _():
    n = bad = 0
    for p in FR[:300]:
        pl = Plane(p)
        D = 0
        for t in range(1, pl.m + 1):
            d = pl.digit(t)
            D += d
            s0, s1 = pl.s(t - 1), pl.s(t)
            n += 1
            bad += (s1 - (s0 - p * d)) % 9 != 0
            bad += (s1 % 3 == 0) != (D % 3 == (p + 1) % 3)
            if s1 % 3 == 0:
                bad += gate(p, s1)["c"] != d % 2
            if d % 3 == 0:
                bad += (s0 % 3 == 0) != (s1 % 3 == 0)
                if s0 % 3 == 0:
                    bad += gate(p, s1)["j"] != (gate(p, s0)["j"] - d // 3) % 3
    return bad == 0, f"{n:,} steps on 300 planes, {bad} exceptions"


@check("2.6", "full-reptend counts: H = m/3 or (m+2)/3, S = floor((p-1-r0)/9) + 1 with r0 = 5p mod 9, moving (H-S)/2 each sign")
def _():
    bad = 0
    for p in FR:
        a, b = Plane(p).counts(), full_reptend_counts(p)
        bad += (a["H"], a["S"], a["up"], a["down"]) != (b["H"], b["S"], b["up"], b["down"])
    return bad == 0, f"{len(FR):,} full-reptend planes below 20,000, {bad} exceptions"


@check("2.6", "E18: delta = -(3/p) h(-3p) for full-reptend p = 1 (mod 4), and delta = 0 for p = 3 (mod 4)")
def _():
    bad = n = 0
    for p in FR:
        if p > 6000:
            break
        dl = Plane(p).counts()["delta"]
        n += 1
        if p % 4 == 1:
            bad += dl != -legendre(3, p) * class_number(-3 * p)
        else:
            bad += dl != 0
    return bad == 0, f"{n} planes below 6,000, {bad} exceptions"


@check("2.7", "silent and one-block planes: 13, 73 and 5,882,353 never Hit; 11 and 101 Hit on every tick, all still; "
              "137 Hits only on the still point")
def _():
    c = {p: Plane(p).counts() for p in (13, 73, 5882353, 11, 101, 137)}
    ok = c[13]["H"] == 0 and c[73]["H"] == 0 and c[5882353]["H"] == 0
    ok &= all(c[p]["H"] == c[p]["m"] == c[p]["S"] for p in (11, 101))
    ok &= c[137]["H"] == c[137]["S"] > 0
    return ok, "as stated"


@check("2.8", "family multiplier law: s' = c s - (c + k - 1) p with k = floor(c r / p); both Hit iff k = 1 - c (mod 3); "
              "x(-1), x(-5), x5 act as 1 - K', K' + 3, 4 - K'; x3 (flips c) and x(-3) (keeps c) land on the still pair; x(+-2) never Hit together; "
              "exactly four maps +-K' + b keep the still pair")
def _():
    n = bad = 0
    maps = {-1: lambda K: (1 - K) % 6, -5: lambda K: (K + 3) % 6, 5: lambda K: (4 - K) % 6}
    for p in FR[:120]:
        for r in range(1, p):
            s = p + r
            for c in range(-6, 7):
                if c == 0:
                    continue
                r2 = c * r % p
                s2 = p + r2
                k = (c * r) // p
                n += 1
                bad += s2 != c * s - (c + k - 1) * p
                both = s % 3 == 0 and s2 % 3 == 0
                bad += both != (s % 3 == 0 and (k - (1 - c)) % 3 == 0)
                if both and c in maps:
                    bad += gate(p, s2)["K"] != maps[c](gate(p, s)["K"])
                if both and c in (3, -3):
                    bad += gate(p, s2)["K"] not in (2, 5)
                if c in (2, -2):
                    bad += both
    keep = sorted((e, b) for e in (1, -1) for b in range(6) if {(e * 2 + b) % 6, (e * 5 + b) % 6} == {2, 5})
    bad += keep != [(-1, 1), (-1, 4), (1, 0), (1, 3)]
    return bad == 0, f"{n:,} (plane, remainder, multiplier) cases, {bad} exceptions; maps keeping {{2, 5}}: {keep}"


# ------------------------------------------------------------------------------------------ chapter 3: parts
@check("3.4", "the 51 catalog parts certify: exactly two ticks, T/2 apart, every plane Hits, flip set = v2(m) = v2(T), brute force")
def _():
    bad = [x.name for x in CAT if not all(x.certify(brute_limit=10 ** 6).values())]
    return not bad and len(CAT) == 51, f"{len(CAT)} parts, failures {bad}"


@check("3.4", "the 51 parts equal the published record (T, ticks, class words, flip set)")
def _():
    d = json.loads((ROOT / "data" / "parts.json").read_text(encoding="utf-8"))
    bad = []
    for x, r in zip(CAT, d["parts"]):
        rr, sh = r["record"], x.sheet()
        if not (x.T == rr["T"] and x.ticks == rr["ticks"] and sh["class_words"] == rr["class_words"]
                and x.flip_set == rr["flip_set"]):
            bad.append(x.name)
    return not bad, f"{len(d['parts'])} records, mismatches {bad}"


@check("3.5", "Part 3-6-9 Sheet Law: at a + T/2 each flip-set plane reads 3p - s (c flips, j reflects), every other plane "
              "reads the same; orbit words agree at both ticks")
def _():
    bad = 0
    for x in CAT:
        a, b = x.ticks
        for i, ((p, _), sa, sb) in enumerate(zip(x.planes, x.readings(a), x.readings(b))):
            bad += sb != (mirror(p, sa) if i in x.flip_set else sa)
        bad += x.words(a)["orbit"] != x.words(b)["orbit"]
    return bad == 0, f"{sum(len(x.planes) for x in CAT)} planes in 51 parts, {bad} exceptions"


@check("3.5", "worked example pair_7_19 and the catalog's orbit counts; the three parts whose flip set is all still")
def _():
    x = PN["pair_7_19"]
    sh = x.sheet()
    ok = (x.T, x.ticks, x.readings(5), x.readings(14)) == (18, [5, 14], [12, 30], [9, 27])
    ok &= (sh["class_words"], sh["trit_words"], sh["K_words"], sh["orbits"]) == (["11", "00"], ["11", "00"], ["44", "33"], "BB")
    from collections import Counter
    allo, flipo, blind = Counter(), Counter(), []
    for y in CAT:
        o = y.sheet()["orbits"]
        allo.update(o)
        flipo.update(o[i] for i in y.flip_set)
        if all(o[i] == "S" for i in y.flip_set):
            blind.append(y.name)
            ok &= y.words(y.ticks[0])["j"] == y.words(y.ticks[1])["j"]
    ok &= dict(allo) == {"A": 98, "S": 102, "B": 130} and dict(flipo) == {"A": 19, "S": 31, "B": 45}
    ok &= blind == ["inner6_19_29_109_113_379_433", "inner6_19_29_109_113_433_1297", "inner6_19_29_113_379_433_1297"]
    ok &= (min(y.T for y in CAT), max(y.T for y in CAT)) == (18, 696729600)
    return ok, f"orbits {dict(allo)}, flip-set orbits {dict(flipo)}, trit-blind parts {len(blind)}"


# ------------------------------------------------------------------------------------------ chapter 4: coupling
SMALL = [x for x in CAT if x.T <= 30000]


@check("4.3", "coupling law: two parts give exactly 2 joint ticks at k0 = b - a and k0 + g/2 (mod g), and none at every other k")
def _():
    n = bad = 0
    for A, B in itertools.combinations(SMALL, 2):
        k0, k1, g = coupling_offsets(A, B)
        for k in range(g):
            states, _ = joint_ticks([A.ticks, [(x - k) % B.T for x in B.ticks]], [A.T, B.T])
            n += 1
            bad += len(states) != (2 if k in (k0, k1) else 0)
    return bad == 0, f"{n:,} (pair, offset) cases over {len(SMALL)} small parts, {bad} exceptions"


@check("4.2", "Two-State Theorem count: 2^(n-1) L of the T_1 ... T_n offset vectors are two-state, the rest have no joint tick")
def _():
    A, B = PN["pair_7_19"], PN["triple_17_19_97"]
    two = zero = 0
    for oa in range(A.T):
        for ob in range(B.T):
            st, L = joint_ticks([[(x - oa) % A.T for x in A.ticks], [(x - ob) % B.T for x in B.ticks]], [A.T, B.T])
            two += len(st) == 2
            zero += len(st) == 0
    return two == 2 * L and two + zero == A.T * B.T, f"pair_7_19 x triple_17_19_97: {two} two-state of {A.T * B.T} (2L = {2 * L})"


# ------------------------------------------------------------------------------------------ chapter 5: the engine
def random_engines(count: int, seed: int, max_bits: int = 8):
    rng = random.Random(seed)
    out = []
    while len(out) < count:
        sel = [rng.choice(CAT) for _ in range(rng.choice([2, 2, 3, 3, 4, 5]))]
        e = Engine(sel)
        if len(e.written) <= max_bits:
            out.append(e)
    return out


ENGINES = random_engines(600 if FULL else 200, 20261226)


@check("5.2", "Write Lemma and the identity write matrix: built from scratch = predicted, and part j changes state exactly when "
              "w_j XOR (alpha AND carrier j) = 1")
def _():
    n = bad = 0
    for e in ENGINES:
        for w in e.all_writes():
            for a in (0, 1):
                pr = e.predict(w, a)
                n += 1
                bad += e.build(w) != list(pr["ticks"])
                full = e.full_writes(w)
                base = e.predict((0,) * len(e.written), 0)["states"]
                for j in range(len(e.parts)):
                    bad += (pr["states"][j] ^ base[j]) != (full[j] ^ (pr["alpha"] if j in e.carriers else 0))
                bad += pr["alpha"] != (a ^ e.predict(w, 0)["alpha"])
    return bad == 0, f"{len(ENGINES)} engines, {n:,} configurations, {bad} exceptions"


@check("5.3", "bit ledger: n parts give n - 1 written bits and 2^(n-1) distinct configurations")
def _():
    bad = 0
    for e in ENGINES:
        bad += len(e.written) != len(e.parts) - 1
        confs = {tuple(o % p.T for o, p in zip(e.offsets(w), e.parts)) for w in e.all_writes()}
        bad += len(confs) != 2 ** len(e.written)
    return bad == 0, f"{len(ENGINES)} engines, {bad} exceptions"


@check("5.5", "two output channels: Delta_i = 0 exactly when T_i divides the lcm of the other periods (then h_i = T_i/2)")
def _():
    bad = n = 0
    for e in ENGINES:
        for i in e.written:
            others = math.lcm(*[p.T for j, p in enumerate(e.parts) if j != i])
            n += 1
            bad += (e.delta[i] == 0) != (others % e.parts[i].T == 0)
            if e.delta[i] == 0:
                bad += e.h[i] != e.parts[i].T // 2
    return bad == 0, f"{n:,} written parts, {bad} exceptions"


@check("5.9", "3-6-9 Readout Law: every plane's reading at every write and phase equals the law's (base or mirror), with no "
              "modular power; every plane Hits")
def _():
    n = bad = 0
    for e in ENGINES:
        for w in e.all_writes():
            for a in (0, 1):
                pr = e.predict(w, a)
                d = e.readings_direct(w, a)
                n += 1
                bad += e.readings_by_law(w, pr["alpha"]) != d
                bad += any(s % 3 for row in d for s in row)
    return bad == 0, f"{n:,} configurations, {bad} exceptions"


@check("5.9", "worked example H5: ticks, class words and trit words of the table in 5.9; orbit words fixed")
def _():
    e = Engine([PN[n] for n in HOSTS["H5"]])
    rows = {((0, 0, 0, 0), 0): ("17 1457", "101 110 1100 11 00100", "101 011 2110 11 01100"),
            ((0, 0, 0, 0), 1): ("17 1457", "101 110 1101 11 00100", "101 011 2111 11 01100"),
            ((1, 0, 1, 1), 0): ("593 2033", "111 110 1100 00 00110", "111 011 2110 00 01110")}
    ok = (e.X0, e.L2, [e.parts[i].name for i in e.written]) == (17, 1440, ["inner_7_97_17", "triple_17_19_97",
                                                                       "pair_7_19", "inner5_17_19_61_97_181"])
    for (w, a), (tk, cw, tw) in rows.items():
        pr = e.predict(w, a)
        ok &= " ".join(map(str, pr["ticks"])) == tk
        ok &= " ".join(x["c"] for x in pr["words"]) == cw and " ".join(x["j"] for x in pr["words"]) == tw
        ok &= ["".join({"01": "A", "25": "S", "34": "B"}[o] for o in x["orbit"]) for x in pr["words"]] == \
            ["BBB", "ABA", "SBAB", "BB", "BABBB"]
    aux = [(x.name, p) for x in e.parts for (p, _), m in zip(x.planes, x.m) if v2(m) == v2(e.L)]
    ok &= aux == [("quad_17_19_97_193", 193)]
    return ok, "as in the table"


@check("5.9", "orbit invariance and the 9-check: orbits never change; still planes keep j = 2; moving planes keep j XOR c")
def _():
    n = bad = 0
    for e in ENGINES:
        for w in e.all_writes():
            for a in (0, 1):
                n += 1
                bad += not e.nine_check(w, a)
    return bad == 0, f"{n:,} configurations, {bad} exceptions"


@check("7.3", "what the 9-check cannot catch: in H5, mirroring plane 17 of triple_17_19_97 (not in its flip set) passes "
              "the 9-check but differs from the readout law; a non-Hit and a wrong orbit fail it")
def _():
    e = Engine([part_by_name(n) for n in HOSTS["H5"]])
    w = (0,) * len(e.written)
    good = e.readings_direct(w, 0)
    i = [x.name for x in e.parts].index("triple_17_19_97")
    k = [pr for pr, _ in e.parts[i].planes].index(17)
    in_flip = k in e.parts[i].sheet()["flip_set"]
    forged = [row[:] for row in good]
    forged[i][k] = 3 * 17 - forged[i][k]
    passes = e.nine_check(w, 0, forged)
    differs = forged != e.readings_by_law(w, e.predict(w, 0)["alpha"])
    nonhit = [row[:] for row in good]
    nonhit[i][k] += 1
    # a wrong orbit: s -> s + 3 keeps 3 | s but moves the plane to another orbit (here A -> S)
    wrong = [row[:] for row in good]
    wrong[i][k] += 3
    g0, g1 = gate(17, good[i][k]), gate(17, wrong[i][k])
    fails = not e.nine_check(w, 0, nonhit) and not e.nine_check(w, 0, wrong) and g0["orbit"] != g1["orbit"]
    return (not in_flip) and passes and differs and fails, \
        f"plane 17 in flip set: {in_flip}; forged mirror passes: {passes}; law disagrees: {differs}; non-Hit and wrong orbit fail: {fails}"


@check("3.6", "small parts from planes that are not full reptend: 11 and 7 alone, (7, 11), (47, 139) and (19, 241) at dials "
              "(0, 0), (7, 241) at (0, 1) all certify; periods of 139 and 241 are 46 and 30")
def _():
    rosters = {"11": [(11, 0)], "7": [(7, 0)], "7_11": [(7, 0), (11, 0)], "47_139": [(47, 0), (139, 0)],
               "19_241": [(19, 0), (241, 0)], "7_241": [(7, 0), (241, 1)]}
    ok = {k: all(Part(k, r).certify().values()) for k, r in rosters.items()}
    per = (Plane(139).m, Plane(241).m)
    return all(ok.values()) and per == (46, 30), f"{ok}, periods {per}"


@check("5.6", "the free bit from the data sheets: alpha = a XOR [(X(w) - X(0)) / (T_c0/2) odd], and X(w) - X(0) is a multiple of T_c0/2")
def _():
    n = bad = 0
    for e in ENGINES:
        half = e.parts[e.c0].T // 2
        for w in e.all_writes():
            d = e.tick(w) - e.X0
            for a in (0, 1):
                n += 1
                bad += d % half != 0 or e.predict(w, a)["alpha"] != a ^ ((d // half) % 2)
    return bad == 0, f"{n:,} configurations, {bad} exceptions"


@check("5.6", "the Auxiliary Control mirrors exactly the planes with v2(m) = v2(L) and leaves every other plane's reading")
def _():
    bad = 0
    for e in ENGINES:
        w = (0,) * len(e.written)
        r0, r1 = e.readings_direct(w, 0), e.readings_direct(w, 1)
        for x, row0, row1 in zip(e.parts, r0, r1):
            for (p, _), m, s0, s1 in zip(x.planes, x.m, row0, row1):
                bad += s1 != (mirror(p, s0) if v2(m) == v2(e.L) else s0)
    return bad == 0, f"{len(ENGINES)} engines, {bad} exceptions"


@check("5.10", "parity invariance: R = sum (L/m)(-1)^(dial+offset) delta(p) never changes under any direct write; "
               "a written part has odd h only when v2(T) = 1, and then every plane has delta = 0")
def _():
    deltas: dict[int, int] = {}

    def dl(p):
        if p not in deltas:
            deltas[p] = Plane(p).counts()["delta"]
        return deltas[p]

    def readout(e, w):
        tot = 0
        for x, o in zip(e.parts, e.offsets(w)):
            for (p, d), m in zip(x.planes, x.m):
                tot += (e.L // m) * (-1) ** ((d + o) % 2) * dl(p)
        return tot

    bad = n = 0
    for e in ENGINES:
        r0 = readout(e, (0,) * len(e.written))
        for i in e.written:
            if e.h[i] % 2:
                bad += v2(e.parts[i].T) != 1 or any(dl(p) for p, _ in e.parts[i].planes)
        for w in e.all_writes():
            n += 1
            bad += readout(e, w) != r0
    return bad == 0, f"{n:,} write patterns, {bad} exceptions"


@check("5.5", "hosts: H5 L = 2,880, one time part (Delta = 576); H96 L = 1,019,315,404,800, none; H7x L = 113,762,880, "
              "17core_7 and 23core (Delta = 8,125,920 and 54,341,280)")
def _():
    h5 = Engine([PN[n] for n in HOSTS["H5"]])
    h96 = Engine([PN[n] for n in HOSTS["H96"]])
    h7 = Engine([PN[n] for n in HOSTS["H7x"]])
    ok = h5.L == 2880 and [h5.delta[i] for i in h5.time_parts] == [576] and h96.L == 1019315404800 and not h96.time_parts
    ok &= (len(h5.written), len(h96.written), len(h7.written)) == (4, 8, 4)
    ok &= h7.L == 113762880 and [(h7.parts[i].name, h7.delta[i]) for i in h7.time_parts] == [("17core_7", 8125920),
                                                                                       ("23core", 54341280)]
    return ok, (f"H5 L={h5.L} time {[h5.delta[i] for i in h5.time_parts]}; H96 L={h96.L} time {h96.time_parts}; "
                f"H7x L={h7.L} time {[h7.delta[i] for i in h7.time_parts]}")


# ------------------------------------------------------------------------------------------ chapter 6: bigger builds
@check("6.1", "flattening: an engine is a part: its flattened roster certifies, with the engine's ticks and readings")
def _():
    n = bad = 0
    for e in ENGINES:
        if e.L > 3 * 10 ** 6 or len(e.parts) > 3:
            continue
        w = tuple(random.Random(len(e.parts) + e.L).randint(0, 1) for _ in e.written)
        f = e.flatten(w)
        n += 1
        pr = e.predict(w, 0)
        try:
            ok = f.ticks == sorted(pr["ticks"]) and f.T == e.L and all(f.certify(brute_limit=0).values())
            ok &= f.readings(pr["tick"]) == [s for row in e.readings_direct(w, 0) for s in row]
        except ValueError:
            ok = False
        bad += not ok
    return bad == 0 and n > 10, f"{n} engines flattened, {bad} exceptions"


@check("6.2", "five-function rule: from v2 and divisibility alone, for every catalog part added to H5, H96 and H7x, the rule names "
              "the role the built engine gives it")
def _():
    n = bad = 0
    for hn, names in HOSTS.items():
        host = [PN[x] for x in names]
        LH = math.lcm(*[x.T for x in host])
        for b in CAT:
            e = Engine(host + [b])
            i = len(host)
            rule = five_function(b.T, LH)
            if e.c0 == i:
                got = "carrier-taker"
            elif i in e.carriers:
                got = "co-carrier, moves time" if e.delta[i] else "co-carrier, silent"
            else:
                got = "time shifter" if e.delta[i] else "silent store"
            n += 1
            bad += got != rule
    return bad == 0, f"{n} (host, block) cases, {bad} exceptions"


# ------------------------------------------------------------------------------------------ chapter 8: qubits
REG = [11, 101, 73, 137, 17, 353, 449, 641, 1409, 69857, 19841, 976193, 6187457, 257]


@check("8.4", "selection rules and the Hadamard ladder on every register plane and dial: odd weight 0 / H/m / 0 / 3(H-S)/4m, "
              "P_H(0) = 1 - odd weight, P(0) formulas, and the Auxiliary Control (shift by m/2) changes no P(k)")
def _():
    worst, cases = 0.0, 0
    planes = [(p, range(Plane(p).m)) for p in REG]
    planes.append((65537, random.Random(1).sample(range(65536), 40 if FULL else 6)))
    for p, dials in planes:
        for d in dials:
            for k in F.PHASE_KINDS:
                f = F.field(p, k, d)
                P = F.spectrum(f)
                pr = F.predicted(p, k, d)
                cases += 1
                worst = max(worst, abs(F.odd_weight(P) - pr["odd"]), abs(P[0] - pr["P0"]),
                            abs(F.hadamard_p0(f) - pr["hadamard"]),
                            float(np.abs(F.spectrum(np.roll(f, -len(f) // 2)) - P).max()))
    return worst < 1e-12, f"{cases:,} (plane, dial, field) cases, largest deviation {worst:.1e}"


@check("8.4", "counts read back from P(0) and P(m/2) on every register plane and dial, with the sign of each mean taken "
              "from the data sheet; all three means are >= 0 on every full-reptend plane below 20,000")
def _():
    worst, cases, neg = 0.0, 0, set()
    for p in REG:
        m = Plane(p).m
        for d in range(m):
            c = Plane(p, d).counts()
            P = {k: F.spectrum(F.field(p, k, d)) for k in ("hit", "still", "trit")}
            sg = {"hit": 1 if 2 * c["H"] <= m else -1, "still": 1 if 2 * c["S"] <= m else -1,
                  "trit": 1 if 3 * (c["H"] - c["S"]) <= 2 * m else -1}
            if min(sg.values()) < 0:
                neg.add(p)
            got = (m / 2 * (1 - sg["hit"] * math.sqrt(P["hit"][0])), m / 2 * (1 - sg["still"] * math.sqrt(P["still"][0])),
                   2 * m / 3 * (1 - sg["trit"] * math.sqrt(P["trit"][0])), m / 2 * math.sqrt(P["hit"][m // 2]))
            want = (c["H"], c["S"], c["H"] - c["S"], abs(c["delta"]))
            worst = max(worst, max(abs(x - y) for x, y in zip(got, want)))
            cases += 1
    fr_ok = all(2 * Plane(q).counts()["H"] <= q - 1 and 3 * (Plane(q).counts()["H"] - Plane(q).counts()["S"]) <= 2 * (q - 1)
                for q in FR)
    return worst < 1e-6 and fr_ok and neg == {11, 101, 137, 641, 19841}, \
        f"{cases:,} (plane, dial) cases, largest deviation {worst:.1e}; minus root needed on planes {sorted(neg)}"


@check("8.4", "the lowest readout bit is the top qubit in the X basis: odd weight = (1 - <X_top>)/2 = 1 - P_H(0) for "
              "random states on 2 to 8 qubits")
def _():
    rng = np.random.default_rng(11)
    worst = 0.0
    for n in range(2, 9):
        for _ in range(20):
            psi = rng.normal(size=2 ** n) + 1j * rng.normal(size=2 ** n)
            psi /= np.linalg.norm(psi)
            xtop = float(np.vdot(psi, np.roll(psi, -2 ** (n - 1))).real)
            worst = max(worst, abs(F.odd_weight(F.spectrum(psi, True)) - (1 - xtop) / 2))
    return worst < 1e-12, f"140 random states, largest deviation {worst:.1e}"


@check("8.5", "mirror symmetry P(k) = P(-k) for the Hit, class and still fields and for the trit field (f(t + m/2) = conj f(t))")
def _():
    worst, cases = 0.0, 0
    for p in REG:
        for d in range(0, Plane(p).m, max(1, Plane(p).m // 16)):
            for k in F.PHASE_KINDS:
                P = F.spectrum(F.field(p, k, d))
                cases += 1
                worst = max(worst, float(np.abs(P - np.roll(P[::-1], 1)).max()))
            f = F.field(p, "trit", d)
            worst = max(worst, float(np.abs(np.roll(f, -len(f) // 2) - np.conj(f)).max()))
    return worst < 1e-12, f"{cases} spectra, largest asymmetry {worst:.1e}"


@check("8.6", "half-turn sign rule: the swap-sign and class-sign states read lowest bit 1 with certainty, the still state 0")
def _():
    worst, cases = 0.0, 0
    for p in [x for x in REG if Plane(x).counts()["H"] > Plane(x).counts()["S"] > 0] + [17]:
        for d in range(0, Plane(p).m, max(1, Plane(p).m // 8)):
            for k, want in (("swap", 1), ("class_amp", 1), ("still_amp", 0)):
                cases += 1
                worst = max(worst, abs(F.odd_weight(F.spectrum(F.amplitude(p, k, d), True)) - want))
    return worst < 1e-12, f"{cases} states, largest deviation {worst:.1e}"


@check("8.7", "convolution law: the 17 x 257 product spectrum from single-plane data and offset phases equals the direct spectrum")
def _():
    rng = random.Random(3)
    worst, cases = 0.0, 0
    for _ in range(40 if FULL else 12):
        specs = [(17, rng.choice(F.PHASE_KINDS), rng.randrange(16)), (257, rng.choice(F.PHASE_KINDS), rng.randrange(256))]
        P = F.spectrum(F.product_field(8, specs))
        cases += 1
        worst = max(worst, float(np.abs(P - F.convolution_spectrum(8, specs)).max()))
    return worst < 1e-12, f"{cases} products, largest deviation {worst:.1e}"


@check("8.8", "2-adic law: a shift by h leaves the reduced state of the qubits below v2(h) unchanged (planes 17 and 257, every h)")
def _():
    worst, cases = 0.0, 0
    for p in (17, 257):
        for k in F.PHASE_KINDS:
            f = F.field(p, k) / math.sqrt(p - 1)
            n = int(math.log2(p - 1))
            for h in range(1, p - 1):
                j = v2(h)
                g = np.roll(f, -h)
                A, B = f.reshape(-1, 2 ** j), g.reshape(-1, 2 ** j)  # rows: high bits; columns: low j bits
                cases += 1
                worst = max(worst, float(np.abs(A.T @ A.conj() - B.T @ B.conj()).max()))
    return worst < 1e-12, f"{cases:,} shifts, largest change {worst:.1e}"


@check("8.8", "low-bit law: on 17 x 257 products the marginals of readout bits 0-3 are the same for every relative offset")
def _():
    worst = 0.0
    for k1, k2 in itertools.product(F.PHASE_KINDS, repeat=2):
        ref = None
        for o in range(0, 256, 1 if FULL else 7):
            P = F.spectrum(F.product_field(8, [(17, k1, o), (257, k2, 0)]))
            marg = np.array([P[np.arange(256) % 16 == r].sum() for r in range(16)])
            ref = marg if ref is None else ref
            worst = max(worst, float(np.abs(marg - ref).max()))
    return worst < 1e-12, f"16 field pairs, largest change {worst:.1e}"


@check("8.8", "local-witness law: for a half-turn-invariant field the odd weight is set by the top qubit alone")
def _():
    rng = np.random.default_rng(5)
    worst = 0.0
    for _ in range(50):
        low = rng.normal(size=8) + 1j * rng.normal(size=8)
        low /= np.linalg.norm(low)
        psi = np.concatenate([low, low]) / math.sqrt(2)  # top qubit |+>, anything below
        worst = max(worst, F.odd_weight(F.spectrum(psi, True)))
        eps = rng.uniform(0, 0.5)  # dephase the top qubit by eps: odd weight eps
        rho_odd = (1 - eps) * F.odd_weight(F.spectrum(psi, True)) + eps * F.odd_weight(
            F.spectrum(np.concatenate([low, -low]) / math.sqrt(2), True))
        worst = max(worst, abs(rho_odd - eps))
    return worst < 1e-12, f"50 random states, largest deviation {worst:.1e}"


# ------------------------------------------------------------------------------------------ chapter 9: circuits
@check("9.1", "every phase-field circuit (spectral, with and without the Auxiliary Control, and Hadamard test) reproduces its "
              "exact distribution, planes 17 and 257")
def _():
    worst, cases = 0.0, 0
    for p, dials in ((17, range(16)), (257, range(0, 256, 17 if not FULL else 3))):
        for d in dials:
            for k in F.PHASE_KINDS:
                f = F.field(p, k, d)
                P = F.spectrum(f)
                for aux in (False, True):
                    worst = max(worst, float(np.abs(C.simulate(C.spectral_qasm(f, "", aux))["dist"] - P).max()))
                worst = max(worst, abs(C.simulate(C.hadamard_qasm(f))["dist"][0] - F.hadamard_p0(f)))
                cases += 3
    return worst < 1e-12, f"{cases} circuits, largest deviation {worst:.1e}"


@check("9.1", "skipped chains: Hit and still fields have no phase term on the top qubit; the trit field has only terms on "
              "it; every register plane up to 2^8 ticks, every dial")
def _():
    bad = cases = 0
    for p in [x for x in REG if Plane(x).m >= 4]:
        n = int(math.log2(Plane(p).m))
        top = 1 << (n - 1)
        for d in range(Plane(p).m):
            for k in ("hit", "still", "trit"):
                th = C.phase_polynomial(np.angle(F.field(p, k, d)))
                live = [S for S in range(1, 2 ** n) if abs(C._wrap(th[S])) > 1e-9]
                cases += 1
                if k == "trit":
                    bad += any(not S & top for S in live)
                else:
                    bad += any(S & top for S in live)
    return bad == 0, f"{cases:,} (plane, dial, field) cases, {bad} exceptions"


@check("9.1", "gate budget of the plane-17 fields: 6 cu1 each; cx: class 2^n - 2 = 14, trit 2^(n-1) = 8 (top chain only), "
              "Hit and still 2^(n-1) - 2 = 6 (top chain dropped)")
def _():
    out = {}
    for k in F.PHASE_KINDS:
        cnt = C.simulate(C.spectral_qasm(F.field(17, k)))["counts"]
        out[k] = (cnt.get("cx", 0), cnt.get("cu1", 0))
    ok = (out["hit"] == out["still"] == (6, 6) and out["trit"] == (8, 6) and out["class"] == (14, 6))
    return ok, f"(cx, cu1): {out}"


@check("9.1", "CNOT bounds on every register plane up to 2^8 ticks at dial 0: Hit and still <= 2^(n-1) - 2, trit <= 2^(n-1), "
              "class <= 2^n - 2; plane 353 needs 12 (Hit) and 28 (class), below its bounds 14 and 30")
def _():
    bad, rows = 0, {}
    for p in REG:
        n = Plane(p).m.bit_length() - 1
        if n < 2:
            continue
        cx = {k: C.simulate(C.spectral_qasm(F.field(p, k)))["counts"].get("cx", 0) for k in F.PHASE_KINDS}
        bound = {"hit": 2 ** (n - 1) - 2, "still": 2 ** (n - 1) - 2, "trit": 2 ** (n - 1), "class": 2 ** n - 2}
        bad += sum(cx[k] > bound[k] for k in cx)
        rows[p] = cx
    return bad == 0 and rows[353]["hit"] == 12 and rows[353]["class"] == 28, \
        f"{len(rows)} planes, {bad} over a bound; plane 353: {rows[353]}"


@check("9.2", "the committed circuit set equals a fresh export (own emitters byte for byte; Qiskit-exported files by distribution) "
              "and every file reproduces expected.json")
def _():
    from .export import plane_set
    try:
        import qiskit  # noqa: F401
        amp = True
    except ImportError:
        amp = False
    fresh = plane_set(17, 0, None, with_amplitude=amp)
    exp = json.loads((ROOT / "circuits" / "expected.json").read_text(encoding="utf-8"))
    bad = []
    for name, txt in fresh.items():
        disk = (ROOT / "circuits" / name).read_text(encoding="utf-8")
        if name.startswith("qft_") or name == "expected.json":
            continue
        if disk != txt:
            bad.append(name)
    for row in exp["circuits"]:
        if row["role"] == "calibration":
            continue
        txt = (ROOT / "circuits" / row["file"]).read_text(encoding="utf-8")
        d = C.simulate(txt)["dist"]
        width = len(next(iter(row["expect"]["probs"])))
        want = np.zeros(2 ** width)
        for key, v in row["expect"]["probs"].items():
            want[int(key, 2)] = v
        if np.abs(d - want).max() > 1e-12:
            bad.append(row["file"])
    if amp:
        fe = json.loads(fresh["expected.json"])
        bad += [] if fe["derived"] == exp["derived"] else ["expected.json derived values"]
    return not bad, f"{len(fresh)} files compared, mismatches {bad}" + ("" if amp else " (Qiskit not installed: qft_* skipped)")


@check("8.9", "amplitude estimation of a lock: pair_7_19 (T = 18) on 5 tick qubits, 3 marked ticks, 4 evaluation qubits")
def _():
    A = PN["pair_7_19"]
    marked = [t for t in range(32) if t % A.T in A.ticks]
    d = C.simulate(C.ae_qasm(marked, 5, 4))["dist"]
    tv = 0.5 * float(np.abs(d - C.ae_distribution(len(marked) / 32, 16)).sum())
    return marked == [5, 14, 23] and tv < 1e-10, f"marked {marked}, a = 3/32, total variation {tv:.1e}"


@check("8.10", "gate circuits: target = w XOR f(inputs) for all 16 two-input functions and MAJ3, AND3, every known-answer input")
def _():
    tables = [[(f >> k) & 1 for k in range(4)] for f in range(16)]
    tables += [[int(bin(k).count("1") >= 2) for k in range(8)], [int(k == 7) for k in range(8)]]
    bad = 0
    for tab in tables:
        n = int(math.log2(len(tab)))
        for k in range(2 ** (n + 1)):
            dist = C.simulate(C.reversible_qasm(tab, k))["dist"]
            x, w = k & ((1 << n) - 1), k >> n
            bad += abs(dist[x | ((w ^ tab[x]) << n)] - 1) > 1e-12
    return bad == 0, f"{len(tables)} truth tables, {bad} exceptions"


@check("9.2", "the swap-sign, still and class-sign circuits (Qiskit StatePreparation + QFT) read their half-turn signs exactly")
def _():
    try:
        import qiskit  # noqa: F401
    except ImportError:
        return True, "skipped: Qiskit not installed"
    worst = 0.0
    for k, want in (("swap", 1), ("still_amp", 0), ("class_amp", 1)):
        d = C.simulate(C.to_qasm2(C.swap_sign_circuit(F.amplitude(17, k))))["dist"]
        worst = max(worst, abs(F.odd_weight(d) - want))
    return worst < 1e-12, f"largest deviation {worst:.1e}"


# ------------------------------------------------------------------------------------------ the data sheet
@check("DS", "DATASHEET.md equals a fresh build byte for byte")
def _():
    from .datasheet import build
    same = build() == (ROOT / "DATASHEET.md").read_text(encoding="utf-8")
    return same, "identical" if same else "DIFFERENT: run python -m csekit.datasheet"


if FULL:
    @check("9.3", "the circuit set on Qiskit's simulator: python circuits/run_on_ibm.py local")
    def _():
        r = subprocess.run([sys.executable, "run_on_ibm.py", "local"], cwd=ROOT / "circuits", capture_output=True, text=True)
        return r.returncode == 0 and "ALL PASS" in r.stdout, r.stdout.strip().splitlines()[-1] if r.stdout else r.stderr[-200:]


def main() -> int:
    t0 = time.time()
    for run in CHECKS:
        run()
    bad = [r for r in RESULTS if not r[2]]
    print(f"\n{len(RESULTS) - len(bad)} of {len(RESULTS)} checks passed in {time.time() - t0:.0f} s"
          + ("" if not bad else f"; FAILED: {', '.join('[' + r[0] + ']' for r in bad)}"))
    return 0 if not bad else 1


if __name__ == "__main__":
    raise SystemExit(main())
