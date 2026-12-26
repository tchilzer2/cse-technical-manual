"""Number theory for the Chilzer State Engine: exact integer arithmetic only.

Manual: chapter 1 (notation) and chapter 4 (the generalized Chinese remainder theorem).
"""
from __future__ import annotations

import math
import random
from functools import lru_cache

_MR_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41)


def v2(n: int) -> int:
    """The exponent of 2 in n (n > 0): the 2-adic level."""
    if n <= 0:
        raise ValueError("v2 needs a positive integer")
    return (n & -n).bit_length() - 1


def lcm(*xs: int) -> int:
    return math.lcm(*xs)


def is_prime(n: int) -> bool:
    """Miller-Rabin with the first 13 prime bases: deterministic for n < 3.3 * 10**24."""
    if n < 2:
        return False
    for q in _MR_BASES:
        if n % q == 0:
            return n == q
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in _MR_BASES:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _rho(n: int) -> int:
    """A non-trivial factor of composite n (Pollard rho, Brent's cycle detection; seeded, so repeatable)."""
    if n % 2 == 0:
        return 2
    rng = random.Random(n)
    while True:
        y, c, m = rng.randrange(1, n), rng.randrange(1, n), 128
        g = r = q = 1
        x = ys = y
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(m, r - k)):
                    y = (y * y + c) % n
                    q = q * abs(x - y) % n
                g = math.gcd(q, n)
                k += m
            r *= 2
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = math.gcd(abs(x - ys), n)
        if g != n:
            return g


def factorize(n: int) -> dict[int, int]:
    """Prime factorization {q: exponent} (trial division by small primes, then Pollard rho)."""
    out: dict[int, int] = {}
    for q in (2, 3, 5, 7, 11, 13):
        while n % q == 0:
            out[q] = out.get(q, 0) + 1
            n //= q
    stack = [n] if n > 1 else []
    while stack:
        x = stack.pop()
        if x == 1:
            continue
        if is_prime(x):
            out[x] = out.get(x, 0) + 1
            continue
        f = _rho(x)
        stack += [f, x // f]
    return dict(sorted(out.items()))


@lru_cache(maxsize=None)
def order(b: int, p: int) -> int:
    """Multiplicative order of b modulo the prime p: the period m of the plane."""
    if b % p == 0:
        raise ValueError("the base must not be divisible by p")
    m = p - 1
    for q in factorize(p - 1):
        while m % q == 0 and pow(b, m // q, p) == 1:
            m //= q
    return m


def full_reptend(p: int, b: int = 10) -> bool:
    """True when b is a primitive root mod p: the plane's loop visits every non-zero remainder once per turn."""
    return p > 2 and is_prime(p) and b % p != 0 and order(b, p) == p - 1


def merge(a: int, m: int, b: int, n: int):
    """The x mod lcm(m, n) with x = a (mod m) and x = b (mod n), or None when there is none
    (generalized Chinese remainder theorem: a solution exists exactly when a = b mod gcd(m, n))."""
    g = math.gcd(m, n)
    if (b - a) % g:
        return None
    v = n // g
    k = 0 if v == 1 else ((b - a) // g * pow(m // g, -1, v)) % v
    return (a + m * k) % (m // g * n)


def crt(residues, moduli):
    """Fold merge over several congruences; returns (x, modulus) or None."""
    x, mod = 0, 1
    for r, n in zip(residues, moduli):
        x = merge(x, mod, r % n, n)
        if x is None:
            return None
        mod = math.lcm(mod, n)
    return x, mod


def legendre(a: int, p: int) -> int:
    a %= p
    if a == 0:
        return 0
    return 1 if pow(a, (p - 1) // 2, p) == 1 else -1


def class_number(D: int) -> int:
    """h(D) for a negative discriminant D (D = 0 or 1 mod 4): the number of reduced primitive forms
    (a, b, c) with b^2 - 4ac = D, |b| <= a <= c, and b >= 0 when |b| = a or a = c."""
    if D >= 0 or D % 4 not in (0, 1):
        raise ValueError("D must be a negative discriminant")
    h, a = 0, 1
    while 3 * a * a <= -D:
        for b in range(-a + 1, a + 1):
            if (b * b - D) % (4 * a):
                continue
            c = (b * b - D) // (4 * a)
            if c < a or (c == a and b < 0):
                continue
            if math.gcd(math.gcd(a, abs(b)), c) == 1:
                h += 1
        a += 1
    return h
