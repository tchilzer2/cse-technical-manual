"""Two-state parts: rosters of planes with exactly two admissible ticks.

A part is a roster of planes (p, dial). A tick t (mod T = lcm of the periods) is admissible when every plane Hits.
Theorem 2 (Thomas Michael Chilzer Jr., DOI 10.5281/zenodo.24639104; extended to any base, dials and directions in
the Rotational Relationship Lab, part 1): every admissible tick t has the partner t + T/2, and half a turn of the part
flips exactly the planes with v2(m) = v2(T). A part is *certified* when it has exactly two admissible ticks.

Reimplemented from the CSE toolkit of the Rotational Relationship Lab, part 2 (lab/core.py joint_ticks, lab/parts.py;
DOI 10.5281/zenodo.24791734). Manual: chapter 3.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path

from .nt import merge, v2
from .plane import Plane, gate, mirror

DATA = Path(__file__).resolve().parents[1] / "data"


def joint_ticks(phase_sets, moduli, limit: int = 2_000_000):
    """Every t mod lcm(moduli) with t mod m_i in phase_sets[i] for every i (generalized CRT, merged plane by plane).
    Raises if an intermediate set grows past `limit` (a loose roster)."""
    states, period = [0], 1
    for ph, n in zip(phase_sets, moduli):
        g = math.gcd(period, n)
        buckets: dict[int, list[int]] = {}
        for x in ph:
            buckets.setdefault(int(x) % g, []).append(int(x))
        states = [merge(a, period, x, n) for a in states for x in buckets.get(a % g, [])]
        period = math.lcm(period, n)
        if len(states) > limit:
            raise ValueError(f"more than {limit} joint ticks so far: not a lock")
        if not states:
            break
    return sorted(states), period


@dataclass
class Part:
    name: str
    planes: list  # [(p, dial)]
    family: str = ""
    source: str = ""
    nodes_used: list = field(default_factory=list)

    @cached_property
    def P(self) -> list[Plane]:
        return [Plane(p, d) for p, d in self.planes]

    @cached_property
    def m(self) -> list[int]:
        return [pl.m for pl in self.P]

    @cached_property
    def T(self) -> int:
        return math.lcm(*self.m)

    @cached_property
    def ticks(self) -> list[int]:
        tk, _ = joint_ticks([pl.hit_ticks() for pl in self.P], self.m)
        return tk

    @property
    def N(self) -> int:
        return len(self.ticks)

    @cached_property
    def flip_set(self) -> list[int]:
        """Planes flipped by half a turn of the part (Theorem 2): v2(m) = v2(T)."""
        return [i for i, m in enumerate(self.m) if v2(m) == v2(self.T)]

    def readings(self, t: int, offset: int = 0) -> list[int]:
        """Every plane's reading at part tick t + offset (direct addressing: one modular power per plane)."""
        return [pl.s(t + offset) for pl in self.P]

    def words(self, t: int, offset: int = 0) -> dict:
        """The 3-6-9 words at a tick: class word (c), trit word (j), joined-clock word (K'), orbit word, still set."""
        g = [gate(p, s) for (p, _), s in zip(self.planes, self.readings(t, offset))]
        if any(x["hit"] == 0 for x in g):
            raise ValueError(f"{self.name}: tick {t + offset} is not admissible")
        return dict(c="".join(str(x["c"]) for x in g), j="".join(str(x["j"]) for x in g),
                    K="".join(str(x["K"]) for x in g), orbit=[x["orbit"] for x in g],
                    still=[i for i, x in enumerate(g) if x["still"]])

    def certify(self, brute_limit: int = 2_000_000) -> dict:
        """The certification checks (manual section 3.4)."""
        tk = self.ticks
        out = dict(two_ticks=len(tk) == 2)
        if len(tk) != 2:
            return out
        a, b = tk
        out["half_turn_apart"] = b - a == self.T // 2
        ra, rb = self.readings(a), self.readings(b)
        out["every_plane_hits"] = all(s % 3 == 0 for s in ra + rb)
        out["flip_set_law"] = all((sb == mirror(p, sa)) == (i in self.flip_set) and (sb in (sa, mirror(p, sa)))
                                  for i, ((p, _), sa, sb) in enumerate(zip(self.planes, ra, rb)))
        if self.T <= brute_limit:
            ok = None
            for pl in self.P:
                hit = set(int(x) for x in pl.hit_ticks())
                cand = [t for t in range(self.T) if t % pl.m in hit] if ok is None else [t for t in ok if t % pl.m in hit]
                ok = cand
            out["brute_force"] = ok == tk
        return out

    def sheet(self) -> dict:
        """The part's data sheet with its 3-6-9 rows (manual section 3.5)."""
        a, b = self.ticks
        wa, wb = self.words(a), self.words(b)
        return dict(name=self.name, family=self.family, source=self.source,
                    planes=[dict(p=p, dial=d, m=m, v2_m=v2(m)) for (p, d), m in zip(self.planes, self.m)],
                    T=self.T, v2_T=v2(self.T), ticks=[a, b], flip_set=self.flip_set,
                    class_words=[wa["c"], wb["c"]], trit_words=[wa["j"], wb["j"]], K_words=[wa["K"], wb["K"]],
                    still=wa["still"], orbits="".join({"01": "A", "25": "S", "34": "B"}[o] for o in wa["orbit"]))


def catalog() -> list[Part]:
    """The 51 certified parts (data/parts.json, from the Rotational Relationship Lab, part 2, results/E31_parts.json)."""
    d = json.loads((DATA / "parts.json").read_text(encoding="utf-8"))
    return [Part(x["name"], [tuple(pl) for pl in x["planes"]], x["family"], x["source"], x.get("nodes_used", []))
            for x in d["parts"]]


def part_by_name(name: str) -> Part:
    for x in catalog():
        if x.name == name:
            return x
    raise KeyError(name)
