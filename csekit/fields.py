"""Fields of a plane on a qubit register, and their exact spectra (manual chapter 8).

A plane whose period is m = 2^n fills an n-qubit register exactly: tick t is the basis state |t>, tick bit j is
qubit j (the Phase 6 bridge of the Rotational Relationship Lab, part 2). Two kinds of field:

* phase fields, |f(t)| = 1, prepared by H on every qubit and a diagonal phase oracle:
    hit    f = -1 on Hits                     (the 3)
    class  f = -1 on Hits with c = 1          (the 6)
    still  f = -1 on still Hits (u = 0)       (the 9, its fixed point)
    trit   f = w^u on Hits, 1 elsewhere, w = exp(2 pi i / 3)   (the 9, its reflection)
* amplitude fields, prepared by state preparation (Capstone Turn, Law 13):
    swap        u(t) on moving Hits, 0 elsewhere
    still_amp   1 on still Hits, 0 elsewhere
    class_amp   (-1)^c on Hits, 0 elsewhere
Spectral readout: inverse QFT then measure; P(k) = |F(k)|^2 with F(k) = (1/m) sum_t f(t) e^{-2 pi i k t/m} for a phase
field (the circuits' convention), and F(k) = m^{-1/2} sum_t psi(t) e^{-2 pi i k t/m} for a normalized amplitude field psi.
"""
from __future__ import annotations

import math

import numpy as np

from .plane import Plane

OMEGA = np.exp(2j * np.pi / 3)
PHASE_KINDS = ("hit", "class", "still", "trit")
AMP_KINDS = ("swap", "still_amp", "class_amp")


def _gate_arrays(p: int, dial: int):
    pl = Plane(p, dial)
    s = pl.readings().astype(np.int64)
    hit = s % 3 == 0
    q = np.where(hit, s // 3, 0)
    uu = (q + p) % 3
    u = np.where(uu == 2, -1, uu)
    c = hit & (s % 6 == 0)
    return pl.m, hit, c, u, hit & (uu == 0)


def field(p: int, kind: str, dial: int = 0) -> np.ndarray:
    """A phase field over one turn of plane (p, dial)."""
    m, hit, c, u, still = _gate_arrays(p, dial)
    if kind == "hit":
        return np.where(hit, -1, 1).astype(complex)
    if kind == "class":
        return np.where(c, -1, 1).astype(complex)
    if kind == "still":
        return np.where(still, -1, 1).astype(complex)
    if kind == "trit":
        return np.where(hit, OMEGA ** u, 1).astype(complex)
    raise ValueError(kind)


def amplitude(p: int, kind: str, dial: int = 0) -> np.ndarray:
    """A normalized amplitude field over one turn of plane (p, dial)."""
    m, hit, c, u, still = _gate_arrays(p, dial)
    if kind == "swap":
        g = np.where(hit, u, 0).astype(float)
    elif kind == "still_amp":
        g = still.astype(float)
    elif kind == "class_amp":
        g = np.where(hit, np.where(c, -1.0, 1.0), 0.0)
    else:
        raise ValueError(kind)
    return g / np.linalg.norm(g)


def spectrum(f: np.ndarray, amplitude_field: bool = False) -> np.ndarray:
    """P(k), k = 0 .. m-1, of the spectral readout (inverse QFT, then measure)."""
    m = len(f)
    F = np.fft.fft(f) / (math.sqrt(m) if amplitude_field else m)
    return np.abs(F) ** 2


def odd_weight(P: np.ndarray) -> float:
    """Total probability of the odd outcomes k (the lowest readout bit = 1)."""
    return float(P[1::2].sum())


def hadamard_p0(f: np.ndarray) -> float:
    """P(ancilla 0) of the Hadamard test of the Auxiliary Control (controlled X on the top qubit) on the phase field
    f: (1 + Re <psi| X_top |psi>)/2, where X_top shifts the tick by m/2."""
    m = len(f)
    return float((1 + (np.vdot(f, np.roll(f, -m // 2)) / m).real) / 2)


def predicted(p: int, kind: str, dial: int = 0) -> dict:
    """The exact readout values of a phase field from the plane's counts (manual section 8.4):
    odd-frequency weight, P(0) and the Hadamard-test value P_H(0) = 1 - odd."""
    c = Plane(p, dial).counts()
    m, H, S = c["m"], c["H"], c["S"]
    odd = {"hit": 0.0, "class": H / m, "still": 0.0, "trit": 0.75 * (H - S) / m}[kind]
    if kind == "hit":
        p0 = (1 - 2 * H / m) ** 2
    elif kind == "still":
        p0 = (1 - 2 * S / m) ** 2
    elif kind == "trit":
        p0 = (1 - 1.5 * (H - S) / m) ** 2
    else:
        nc = int(np.count_nonzero(field(p, "class", dial).real < 0))
        p0 = (1 - 2 * nc / m) ** 2
    return dict(m=m, H=H, S=S, odd=odd, P0=p0, hadamard=1 - odd)


def product_field(n: int, specs) -> np.ndarray:
    """f(t) = prod_i f_i(t + o_i) on the 2^n-tick register; specs = [(p, kind, offset)], each period dividing 2^n."""
    N = 2 ** n
    t = np.arange(N)
    f = np.ones(N, complex)
    for p, kind, o in specs:
        g = field(p, kind)
        if N % len(g):
            raise ValueError(f"the period of {p} does not divide 2^{n}")
        f = f * g[(t + o) % len(g)]
    return f


def convolution_spectrum(n: int, specs) -> np.ndarray:
    """The spectrum of a product field from the single-plane spectra alone, with the offsets entering as phases
    (the convolution law of Phase 6, E38b): F(K) = sum over (k_i) with sum k_i N/m_i = K (mod N) of
    prod_i G_i(k_i) exp(2 pi i k_i o_i / m_i)."""
    N = 2 ** n
    A = np.zeros(N, complex)
    A[0] = 1
    for p, kind, o in specs:
        g = field(p, kind)
        m = len(g)
        G = np.fft.fft(g) / m
        new = np.zeros(N, complex)
        for k in range(m):
            coef = G[k] * np.exp(2j * np.pi * k * o / m)
            if abs(coef) < 1e-15:
                continue
            new += coef * np.roll(A, k * (N // m))
        A = new
    return np.abs(A) ** 2
