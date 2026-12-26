"""The Chilzer State Engine (CSE): certified parts coupled by the coupling law, written by direct addressing, read
through two output channels, with the Auxiliary Control choosing the read phase, and (this manual) read at all three
levels of the 3-6-9 gate.

Name, goal and Auxiliary Control: Thomas Michael Chilzer Jr. Theorem 2, on which every role rests, is his
(DOI 10.5281/zenodo.24639104). Reimplemented from lab/cse.py and lab/engine.py of the Rotational Relationship Lab,
part 2 (DOI 10.5281/zenodo.24791734). Manual: chapters 4 to 7.

Everything in `Engine` uses only the parts' data sheets and the CRT:
  base offsets  the coupling law's working offsets for the all-zero write: part 0 at 0, part i at
                k_i = (a_i - X_<i) mod gcd(T_i, L_<i), with a_i its first tick and X_<i the first tick of parts 0..i-1;
  roles         carriers: v2(T_i) = v2(L); pinned: the rest; c0 = the first carrier;
  writes        every part except c0 is written; a write moves only its own part, by h_i = gcd(T_i, lcm others)/2;
  time shifts   Delta_i = CRT(-h_i mod T_i/2; 0 mod T_j/2 for j != i)  (the affine tick law);
  output        X(w) = X(0) + sum w_i Delta_i (mod L/2); the read tick is X(w) + a*L/2 (a = the Auxiliary Control).
`build` recomputes the joint ticks from scratch (CRT of every part's two ticks at its offset), as an independent check.
"""
from __future__ import annotations

import itertools
import math

from .nt import merge, v2
from .part import Part
from .plane import gate, mirror


def couple(states, period, part: Part, o: int):
    """Ticks t mod lcm(period, T) with t in `states` (mod period) and t + o admissible for `part`."""
    out = []
    for a in states:
        for x in part.ticks:
            r = merge(a, period, (x - o) % part.T, part.T)
            if r is not None:
                out.append(r)
    return sorted(out), math.lcm(period, part.T)


def coupling_offsets(A: Part, B: Part) -> tuple[int, int, int]:
    """Coupling law (Rotational Relationship Lab, part 1, Phase 4): with A at offset 0, B at offset k gives exactly
    two joint ticks when k = b - a or b - a + g/2 (mod g), g = gcd(T_A, T_B), a and b the first ticks; every other k
    gives none. Returns (k0, k0 + g/2, g)."""
    g = math.gcd(A.T, B.T)
    k0 = (B.ticks[0] - A.ticks[0]) % g
    return k0, (k0 + g // 2) % g, g


class Engine:
    def __init__(self, parts: list[Part]):
        if not parts:
            raise ValueError("an engine needs at least one part")
        self.parts = list(parts)
        Ts = [p.T for p in self.parts]
        self.L = math.lcm(*Ts)
        self.L2 = self.L // 2
        states, period, offs = list(self.parts[0].ticks), self.parts[0].T, [0]
        for p in self.parts[1:]:
            g = math.gcd(p.T, period)
            o = (p.ticks[0] - states[0]) % g
            states, period = couple(states, period, p, o)
            offs.append(o)
        if len(states) != 2:
            raise ValueError("coupling did not close on two ticks")
        self.base = offs
        self.X0 = states[0]
        top = v2(self.L)
        self.carriers = [i for i, T in enumerate(Ts) if v2(T) == top]
        self.pinned = [i for i in range(len(Ts)) if i not in self.carriers]
        self.c0 = self.carriers[0]
        self.written = [i for i in range(len(Ts)) if i != self.c0]
        self.h = [math.gcd(T, math.lcm(*[U for j, U in enumerate(Ts) if j != i])) // 2 if len(Ts) > 1 else T // 2
                  for i, T in enumerate(Ts)]
        self.delta = {i: self._delta(i) for i in self.written}
        self.time_parts = [i for i in self.written if self.delta[i] != 0]
        self._base_states = self.states_at(self.X0, self.base)

    # ------------------------------------------------------------------ data-sheet arithmetic
    def _delta(self, i: int) -> int:
        a, mod = 0, 1
        for j, p in enumerate(self.parts):
            r = (-self.h[i]) % (p.T // 2) if j == i else 0
            a = merge(a, mod, r, p.T // 2)
            if a is None:
                raise ArithmeticError("no time shift: the parts' periods are inconsistent")
            mod = math.lcm(mod, p.T // 2)
        return a % mod

    def full_writes(self, w) -> list[int]:
        """One bit per part (c0 gets 0) from one bit per written part."""
        w = tuple(w)
        if len(w) != len(self.written):
            raise ValueError(f"expected {len(self.written)} write bits")
        full = [0] * len(self.parts)
        for i, s in zip(self.written, w):
            full[i] = s
        return full

    def offsets(self, w) -> list[int]:
        return [o + s * h for o, s, h in zip(self.base, self.full_writes(w), self.h)]

    def tick(self, w) -> int:
        """The affine tick law: X(w) = X(0) + sum w_i Delta_i (mod L/2)."""
        return (self.X0 + sum(s * self.delta[i] for i, s in zip(self.written, w))) % self.L2

    def states_at(self, t: int, offs) -> list[int]:
        """Each part's state at engine tick t: 0 at its first tick, 1 at the other (half a part-turn later)."""
        out = []
        for p, o in zip(self.parts, offs):
            x = (t + o) % p.T
            if x not in p.ticks:
                raise ValueError(f"part {p.name} is not admissible at tick {t}")
            out.append(p.ticks.index(x))
        return out

    def predict(self, w, a: int = 0) -> dict:
        """Everything the engine outputs for write bits w (one per written part, in order) and Auxiliary Control a,
        from the data sheets alone. alpha is the first carrier's state relative to the all-zero build at a = 0: the
        free bit, which the Auxiliary Control flips."""
        X = self.tick(w)
        offs = self.offsets(w)
        t = X + a * self.L2
        st = self.states_at(t, offs)
        words = [p.words(t, o) for p, o in zip(self.parts, offs)]
        return dict(ticks=(X, X + self.L2), tick=t, offsets=offs, states=st,
                    alpha=st[self.c0] ^ self._base_states[self.c0], words=words)

    # ------------------------------------------------------------------ independent rebuild
    def build(self, w) -> list[int]:
        """Joint ticks recomputed from scratch for write pattern w: the CRT of every part's two ticks at its offset."""
        offs = self.offsets(w)
        p0 = self.parts[0]
        states, period = sorted((x - offs[0]) % p0.T for x in p0.ticks), p0.T
        for p, o in zip(self.parts[1:], offs[1:]):
            states, period = couple(states, period, p, o)
        return states

    # ------------------------------------------------------------------ the 3-6-9 readout law (manual section 5.9)
    def base_readings(self) -> list[list[int]]:
        """Every plane's reading at the all-zero build, phase a = 0 (tick X(0))."""
        return [p.readings(self.X0, o) for p, o in zip(self.parts, self.base)]

    def readings_by_law(self, w, alpha: int) -> list[list[int]]:
        """The 3-6-9 Readout Law: part j is half-turned relative to the all-zero build exactly when
        w_j XOR (alpha AND [j is a carrier]) = 1; then its flip-set planes read the mirror 3p - s, and every other
        plane reads as in the all-zero build. No modular power is taken."""
        full = self.full_writes(w)
        out = []
        for j, (p, base) in enumerate(zip(self.parts, self.base_readings())):
            ht = full[j] ^ (alpha if j in self.carriers else 0)
            out.append([mirror(pr, s) if ht and i in p.flip_set else s
                        for i, ((pr, _), s) in enumerate(zip(p.planes, base))])
        return out

    def readings_direct(self, w, a: int) -> list[list[int]]:
        pr = self.predict(w, a)
        return [p.readings(pr["tick"], o) for p, o in zip(self.parts, pr["offsets"])]

    def nine_check(self, w, a: int, readings=None) -> bool:
        """The 9-check: every plane is a Hit in its all-zero-build orbit; still planes (orbit S) read j = 2; moving
        planes (orbit A or B) keep their all-zero-build value of j XOR c. It needs only the build, not the input.
        readings: the readings to check (one list per part); default, the engine's own at write w and phase a.
        It catches non-Hits and wrong orbits, not a mirror the build does not allow (MANUAL.md 7.3)."""
        base = self.base_readings()
        now = self.readings_direct(w, a) if readings is None else readings
        for p, b_row, n_row in zip(self.parts, base, now):
            for (pr, _), sb, sn in zip(p.planes, b_row, n_row):
                gb, gn = gate(pr, sb), gate(pr, sn)
                if gn["hit"] != 1 or gb["orbit"] != gn["orbit"]:
                    return False
                if gb["still"]:
                    if gn["j"] != 2:
                        return False
                elif (gb["j"] ^ gb["c"]) != (gn["j"] ^ gn["c"]):
                    return False
        return True

    # ------------------------------------------------------------------ bigger builds
    def flatten(self, w=None, name: str = "flat") -> Part:
        """The engine as one roster: every plane with its dial raised by its part's offset (manual section 6.1)."""
        offs = self.offsets(w if w is not None else (0,) * len(self.written))
        planes = [(pr, d + o) for p, o in zip(self.parts, offs) for pr, d in p.planes]
        return Part(name, planes, "flattened", "engine of " + ", ".join(p.name for p in self.parts))

    def all_writes(self):
        return itertools.product((0, 1), repeat=len(self.written))


def five_function(L_block: int, L_host: int) -> str:
    """CQBlocks five-function rule (DOI 10.5281/zenodo.24908937): what a block of period L_block does when it is
    added to a host of period L_host, from two numbers on the data sheets."""
    vb, vh = v2(L_block), v2(L_host)
    divides = L_host % L_block == 0
    if vb > vh:
        return "carrier-taker"
    if vb == vh:
        return "co-carrier, silent" if divides else "co-carrier, moves time"
    return "silent store" if divides else "time shifter"


HOSTS = {
    "H5": ["inner_7_97_17", "triple_17_19_97", "quad_17_19_97_193", "pair_7_19", "inner5_17_19_61_97_181"],
    "H96": ["7core", "17core", "23core", "7extended", "17extended", "23extended", "7core_7", "17core_7", "23shared_7"],
    "H7x": ["triple_17_19_97", "quad_17_19_97_193", "inner5_17_19_61_97_181", "17core_7", "23core"],
}
"""The reference hosts of CQBlocks (cqb/hosts.py): H5 is part 2's engine C5, H96 the 96-plane engine C96 (the nine
certified nodes), H7x a host without plane 7."""
