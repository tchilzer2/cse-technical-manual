"""Planes and the 3-6-9 gate at one tick.

A plane is (p, dial, base, direction). Its remainder at tick t is r(t) = base^(direction*(t + dial)) mod p, its
period m is the order of base mod p, and its reading is s(t) = p + r(t). The 3-6-9 gate reads s:

    3   Hit           3 divides s                           (decides: admission)
    6   class bit c   on a Hit, c = 1 when 6 divides s      (flips at the half-turn)
    9   trit j        on a Hit, j = p*(s/3) mod 3           (reflects j -> 1 - j about the still value j = 2)
        centered trit u = s/3 + p (mod 3) written as -1, 0, +1 (u = 0 is the still point; the half-turn sends u -> -u)
        joined clock  K' = p*(s/3) mod 6  (K' mod 2 = 1 - c, K' mod 3 = j; the half-turn sends K' -> 1 - K')

The class bit is the convention of the CSE code (Rotational Relationship Lab, part 2): c = 1 when 6 | p + r. The
Capstone Turn writes the 6-level as s mod 2, which on a Hit is 1 - c. Manual: chapter 2.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property, lru_cache

import numpy as np

from .nt import order

ORBITS = {0: "01", 1: "01", 2: "25", 5: "25", 3: "34", 4: "34"}
"""The three orbits of the half-turn K' -> 1 - K' on Z6. "25" is the still pair (trit j = 2)."""


def gate(p: int, s: int) -> dict:
    """The 3-6-9 reading of one reading s of prime p."""
    if s % 3:
        return dict(hit=0, c=None, j=None, u=None, K=None, orbit=None, still=False)
    q = s // 3
    j = p * q % 3
    uu = (q + p) % 3
    K = p * q % 6
    return dict(hit=1, c=int(s % 6 == 0), j=j, u={0: 0, 1: 1, 2: -1}[uu], K=K, orbit=ORBITS[K], still=uu == 0)


def mirror(p: int, s: int) -> int:
    """The reading half a turn later (the half-turn sends r -> p - r, so s -> 3p - s)."""
    return 3 * p - s


@lru_cache(maxsize=256)
def _remainders(p: int, b: int) -> np.ndarray:
    """b^t mod p for t = 0 .. m-1, by doubling (vectorized; exact while p < 3 * 10**9)."""
    m = order(b, p)
    if p >= 3_000_000_000:
        r, out = 1, []
        for _ in range(m):
            out.append(r)
            r = r * b % p
        return np.array(out, dtype=object)
    out = np.array([1], dtype=np.int64)
    while len(out) < m:
        step = pow(b, len(out), p)
        out = np.concatenate([out, out * step % p])
    return out[:m]


@dataclass(frozen=True)
class Plane:
    p: int
    dial: int = 0
    base: int = 10
    direction: int = 1

    @cached_property
    def m(self) -> int:
        return order(self.base, self.p)

    def r(self, t: int) -> int:
        """Remainder at tick t, by direct addressing (one modular power, no enumeration)."""
        return pow(self.base, (self.direction * (t + self.dial)) % self.m, self.p)

    def s(self, t: int) -> int:
        return self.p + self.r(t)

    def read(self, t: int) -> dict:
        d = gate(self.p, self.s(t))
        d["s"] = self.s(t)
        return d

    def readings(self) -> np.ndarray:
        """s(t) for t = 0 .. m-1."""
        r = _remainders(self.p, self.base)
        idx = (self.direction * (np.arange(self.m, dtype=np.int64) + self.dial)) % self.m
        return self.p + r[idx]

    def hit_ticks(self) -> np.ndarray:
        return np.nonzero(self.readings() % 3 == 0)[0]

    def digit(self, t: int) -> int:
        """The digit written on the step into tick t (forward planes): floor(base * r(t-1) / p)."""
        return self.base * self.r(t - 1) // self.p

    def counts(self) -> dict:
        """Over one turn: Hits H, still Hits S, moving Hits with u = +1 and u = -1, and the even-minus-odd Hit
        count delta (the parity readout of one plane, E18)."""
        s = self.readings()
        hit = s % 3 == 0
        q = np.where(hit, s // 3, 0)
        uu = (q + self.p) % 3
        t = np.arange(self.m)
        return dict(m=self.m, H=int(hit.sum()), S=int((hit & (uu == 0)).sum()),
                    up=int((hit & (uu == 1)).sum()), down=int((hit & (uu == 2)).sum()),
                    delta=int(hit[t % 2 == 0].sum() - hit[t % 2 == 1].sum()))


def full_reptend_counts(p: int) -> dict:
    """Closed forms for a full-reptend plane (every non-zero remainder once per turn), manual section 2.6:
    H = #{1 <= r <= p-1 : r = -p (mod 3)} = m/3 if p = 1 (mod 3), (m + 2)/3 if p = 2 (mod 3);
    S = #{1 <= r <= p-1 : r = 5p (mod 9)} = floor((p - 1 - r0)/9) + 1 with r0 = 5p mod 9; moving Hits (H - S)/2 each."""
    m = p - 1
    H = m // 3 if p % 3 == 1 else (m + 2) // 3
    r0 = 5 * p % 9
    S = (p - 1 - r0) // 9 + 1
    return dict(m=m, H=H, S=S, up=(H - S) // 2, down=(H - S) // 2)
