# Chilzer State Engine™ (CSE): User's Technical Manual

**3-6-9 edition · version 1.0.1 · 2026-12-26 · DOI [10.5281/zenodo.25666619](https://doi.org/10.5281/zenodo.25666619)**

**Author:** Thomas Michael Chilzer Jr. He created the Chilzer State Engine, its goal, the 3-6-9 gate, the planes, Hits
and dials, Theorem 2 and the Auxiliary Control.
**Written with:** Claude (Anthropic, Claude Opus 5.5), AI contributor. Claude wrote the text, the `csekit` code and
the checks, directed and reviewed by the author.
**Companions:** [DATASHEET.md](DATASHEET.md) has every table of numbers, [PROOFS.md](PROOFS.md) the proofs of what
is new here, [SOURCES.md](SOURCES.md) where every result comes from, and [GLOSSARY.md](GLOSSARY.md) every term.

This manual tells you how to build with the CSE and why each step works, from one plane to quantum circuits. It runs
no experiments. Every rule is proved, here or in a cited source, or computed exactly by `csekit`, the toolkit in this
repository, and `python -m csekit.check` recomputes them. A few statements report what earlier works found by search,
by sampling or on hardware. Each of these names its source and says so: the searches of 3.6, the samples of 5.7, 6.4
and 6.5, and the hardware rules of 9.4. Those cannot be recomputed here.

---

## Contents

0. [How to use this manual](#0-how-to-use-this-manual)
1. [Notation and conventions](#1-notation-and-conventions)
2. [Planes and the 3-6-9 gate](#2-planes-and-the-3-6-9-gate)
3. [Parts](#3-parts)
4. [Coupling](#4-coupling)
5. [The engine](#5-the-engine)
6. [Bigger builds](#6-bigger-builds)
7. [Reading and checking a build](#7-reading-and-checking-a-build)
8. [The engine on qubits](#8-the-engine-on-qubits)
9. [Building and running circuits](#9-building-and-running-circuits)
10. [Recipes](#10-recipes)
11. [Limits and open questions](#11-limits-and-open-questions)

---

## 0. How to use this manual

### 0.1 What the CSE is

The Chilzer State Engine is a deterministic machine built from the repeating decimals of primes.
- A **plane** is one prime's repeating decimal, read as a clock.
- The **3-6-9 gate** reads each tick of a plane at three levels: the 3 decides whether the tick counts (a **Hit**),
  the 6 gives a bit, and the 9 gives a trit.
- A **part** is a set of planes that all Hit together on exactly two ticks of their joint cycle, half a cycle apart.
- **Coupling** parts by a formula gives an **engine**, which still has exactly two ticks.
- **Writes** set the engine's bits. One free bit, chosen by the **Auxiliary Control**, picks which of the two ticks
  is read.

Every number an engine produces can be computed from the parts' data sheets, without building the engine and without
searching. The same structures map onto qubits, where they give circuits whose exact output is known in advance.

### 0.2 The 3-6-9 gate at every layer

This table is the whole manual in one view. Each cell names the section that explains it.

| layer | 3: the Hit | 6: the class bit | 9: the trit |
|---|---|---|---|
| one tick of a plane (2.2) | admits the tick: 3 divides s | c = 1 when 6 divides s | j = p·(s/3) mod 3; still when j = 2 |
| half a plane turn (2.3) | kept | flips | reflects j → 1 − j; still stays still |
| a part (3.2–3.5) | exactly two admissible ticks, T/2 apart | class words differ exactly on the flip set | trit words differ on the moving planes of the flip set; the orbit word never changes |
| coupling (4.3) | 0 or 2 joint ticks; two working offsets | each part shows one of its two class words | each part shows one of its two trit words |
| a write (5.2, 5.9) | still two ticks | part j switches words when w_j ⊕ α·[j is a carrier] = 1 | the same switch; orbits never change |
| the Auxiliary Control (5.6) | both ticks admissible | flips the planes with v2(m) = v2(L) | reflects the same planes' trits |
| checks (7) | two-state check | parity readout δ | the 9-check (orbit invariance) |
| qubits (8.4) | Hit field: odd weight 0 | class field: odd weight H/m | still field: odd weight 0; trit field: odd weight 3(H − S)/(4m) |

**What the 9 adds.** The CSE was built on the 3 and the 6. The 9 adds a third reading at every layer, as the right
column shows. It adds **no states and no bits**: an engine of n parts still holds n − 1 written bits and one free bit
(5.3). On a moving plane the trit equals the class bit or its complement, fixed by the plane's orbit, so the trit word
carries the same input as the class word (5.9). What the 9 does add:
- a check that needs no knowledge of the input: the orbit word of every part is fixed by the build alone, so the
  9-check catches any reading that is not a Hit or is in the wrong orbit (5.9; its limits are in 7.3);
- readings that the half-turn cannot change: the still planes (2.5);
- two more exactly known quantities on qubits, the still count S and the moving count H − S, with two more rungs on
  the calibration ladder (8.4);
- the swap-sign readout on qubits, which reads the half-turn sign through the 9 alone (8.6).

### 0.3 Reading paths

- **To build classical engines:** chapters 1–5, then 7 and recipes R1–R4 (10).
- **To build bigger machines (blocks, nested engines, gates):** add chapter 6 and recipes R5–R6.
- **To make quantum circuits:** chapters 1–2, 8 and 9, and recipes R7–R9. Chapters 3–5 explain where the parts and
  engines on qubits come from.
- **To check any statement:** the section number in each check line of `python -m csekit.check` is the section of
  this manual it checks.

### 0.4 The toolkit

`csekit` (Python 3.10+, NumPy; Qiskit only for the amplitude-state circuits and for running on hardware):

| module | what it does | chapter |
|---|---|---|
| `csekit.nt` | primes, orders, the generalized CRT, Legendre symbols, class numbers | 1 |
| `csekit.plane` | planes, the 3-6-9 gate, counts over a turn | 2 |
| `csekit.part` | parts, certification, 3-6-9 sheets, the catalog of 51 parts | 3 |
| `csekit.engine` | coupling, the engine, writes, the 3-6-9 Readout Law, hosts, the five-function rule | 4–6 |
| `csekit.fields` | fields of a plane on qubits, exact spectra, the predicted readout values | 8 |
| `csekit.circuits` | OpenQASM 2.0 circuits, an exact statevector simulator, amplitude estimation, gate circuits | 8–9 |
| `csekit.export` | writes the plane-17 circuit set and its exact answers to `circuits/` | 9 |
| `csekit.datasheet` | writes DATASHEET.md | all |
| `csekit.check` | recomputes every statement of this manual | all |

```
pip install -r requirements.txt
python -m csekit.check            # every statement, about 20 s
python -m csekit.check --full     # larger samples, plus the circuit set on Qiskit's simulator
```

---

## 1. Notation and conventions

| symbol | meaning |
|---|---|
| p | a prime with p ≠ 3 that does not divide the base (in base 10: not 2, 3 or 5) |
| b | the base, 10 unless stated |
| m | the period of a plane: the order of b mod p, the least m > 0 with b^m ≡ 1 (mod p) |
| t | a tick, an integer counted mod the period in use |
| d | a dial: the plane's starting position |
| r(t) | the remainder at tick t |
| s(t) | the reading, s = p + r |
| H, S | over one turn of a plane: the number of Hits, and of still Hits |
| T | the period of a part: the lcm of its planes' periods |
| L | the period of an engine: the lcm of its parts' periods |
| v2(x) | the exponent of 2 in x (v2(48) = 4) |
| g_ij | gcd(T_i, T_j) |
| ⊕ | exclusive or (XOR), position by position on 0/1 words |
| [P] | 1 if the statement P is true, 0 if not |
| (a/p) | the Legendre symbol |
| h(D) | the class number of discriminant D |

**Conventions.**
- **Ticks start at 0.** At dial 0, r(0) = 1.
- **The class bit** is c = 1 when 6 divides s. This is the convention of the CSE code from its start (Rotational
  Relationship Lab, part 2). The Capstone Turn study writes the 6-level as s mod 2, which on a Hit is 1 − c.
- **Words** list one symbol per plane, in roster order. A class word is written in 0 and 1, a trit word in 0, 1 and 2,
  and an orbit word in the letters A, S and B (2.2).
- **Qubits** are little-endian: tick t is the basis state |t⟩, and bit j of t is qubit j. Qubit 0 is the lowest bit,
  and the top qubit is qubit n − 1. OpenQASM and Qiskit print outcome strings with qubit 0 on the right.
- **New and borrowed.** Results first shown in this manual are marked *(new here)*. Their proofs are in PROOFS.md.
  Everything else names its source, listed in SOURCES.md.
- **Coined terms.** Terms that are this project's own, and not standard in mathematics or physics, are marked † on
  first use. GLOSSARY.md lists them all.

---

## 2. Planes and the 3-6-9 gate

### 2.1 The plane

A **plane**† is one prime read as a clock (Thomas Michael Chilzer Jr., node research, DOI 10.5281/zenodo.24639104).
Its four settings are the prime p, the **dial**† d, the base b and the direction (+1 forward, −1 reverse):

  r(t) = b^(direction · (t + d)) mod p,  s(t) = p + r(t).

- r(t) is the remainder of 1/p after t + d digits: the long division of 1/p in base b, one digit per tick.
- The period m is the order of b mod p, so m divides p − 1. When m = p − 1 the prime is **full reptend** in base b,
  and each non-zero remainder appears exactly once per turn.
- **Direct addressing.** The reading at any tick is one modular power. No digits are listed and no state is carried
  from tick to tick, so far ticks of huge primes are cheap: position 10^200 of a 1,024-bit prime takes about a
  millisecond (Rotational Relationship Lab, part 1). Every `csekit` function works this way.
- **The dial** turns the whole clock: plane (p, d) at tick t reads what plane (p, 0) reads at tick t + d. Turning the
  dials of several planes is the **combination lock**† (Thomas's idea, Rotational Relationship Lab, part 1).

`Plane(p, dial, base, direction)` in `csekit.plane`: `.m`, `.r(t)`, `.s(t)`, `.read(t)`, `.readings()`,
`.hit_ticks()`, `.digit(t)`, `.counts()`.

### 2.2 The 3-6-9 gate

The gate reads one reading s at three levels (Thomas Michael Chilzer Jr.; the 9-level was worked out in the Capstone
Turn study, DOI 10.5281/zenodo.25583196, Laws 2 and 6).

| level | name | rule | values |
|---|---|---|---|
| 3 | **Hit**† | 3 divides s | Hit or not |
| 6 | **class bit**† | on a Hit, c = [6 divides s] | 0, 1 |
| 9 | **trit**† | on a Hit, j = p · (s/3) mod 3 | 0, 1, 2 |
| 9 | **centered trit**† | on a Hit, u = (s/3 + p) mod 3, written as −1, 0, +1 | −1, 0, +1 |
| 6 joined with 9 | **joined clock**† | on a Hit, K′ = p · (s/3) mod 6 | 0 … 5 |

How the readings fit together on a Hit (with p ≠ 3, so p² ≡ 1 mod 3):
- **K′ holds both other levels:** K′ mod 2 = 1 − c and K′ mod 3 = j. Since 2 and 3 are coprime, (c, j) and K′
  determine each other (Chinese remainder theorem).
- **u and j are two names for the 9:** u ≡ p · (j + 1) (mod 3), so u = 0 exactly when j = 2.
- **The still point**†: a Hit with j = 2 (equivalently u = 0, or s ≡ 6p mod 9) is **still**. Section 2.5 says why.
- **Orbits**†: the six values of K′ fall into three pairs, the orbits of the half-turn (2.3):

| orbit letter | K′ | (c, j) | relation |
|---|---|---|---|
| A | 0, 1 | (1, 0), (0, 1) | j = 1 − c |
| S | 2, 5 | (1, 2), (0, 2) | still: j = 2 |
| B | 3, 4 | (0, 0), (1, 1) | j = c |

So a plane in orbit A or B is a **moving plane**†: its trit is its class bit (B) or the complement (A). A plane in
orbit S is still: its trit is 2 whatever its class bit.

**Worked example: plane 7.** 1/7 = 0.142857…, period 6, dial 0. The remainders are 1, 3, 2, 6, 4, 5 and the readings
8, 10, 9, 13, 11, 12. The Hits are at t = 2 (s = 9) and t = 5 (s = 12):
- s = 9: c = 0 (6 does not divide 9); s/3 = 3, j = 7 · 3 mod 3 = 0; u = (3 + 7) mod 3 = 1, so u = +1; K′ = 21 mod 6 = 3;
  orbit B.
- s = 12: c = 1; s/3 = 4, j = 28 mod 3 = 1; u = 11 mod 3 = 2, so u = −1; K′ = 28 mod 6 = 4; orbit B.

**Plane 17** (period 16) Hits at t = 0, 1, 4, 8, 9, 12: two Hits in orbit A, two in B and two still (t = 4 and 12).
DATASHEET.md D1 lists both planes tick by tick.

`gate(p, s)` in `csekit.plane` returns `hit, c, j, u, K, orbit, still`.

### 2.3 The half-turn

When the period m is even, b^(m/2) ≡ −1 (mod p), so half a turn later the remainder is p − r (Midy's theorem, 1836).
The reading becomes

  s → 3p − s  (the **mirror**).

What the mirror does to each level (Capstone Turn, Laws 2 and 6):
- **The 3 is kept:** 3 divides s exactly when it divides 3p − s.
- **The 6 flips:** 3p is odd, so s and 3p − s have opposite parity. On a Hit, c → 1 − c.
- **The 9 reflects:** (3p − s)/3 = p − s/3, so j → p · (p − s/3) = p² − j ≡ 1 − j (mod 3), and u → −u.
- **The joined clock:** K′ → 1 − K′ (mod 6). Its orbits are {0, 1}, {2, 5} and {3, 4}, the A, S and B of 2.2.
  **The orbit never changes at the half-turn.**
- **The still point stays still:** 1 − 2 ≡ 2 (mod 3), so j = 2 is the only fixed value of j → 1 − j, and u = 0 the
  only fixed value of u → −u.

**Why the gate uses 3.** The admission rule must survive the half-turn, or Theorem 2 (3.2) fails. If h divides s,
it divides the mirror 3p − s only when h divides 3p. For the rule to survive on every plane, h must divide 3p for
every prime p, so h = 3. (`csekit.check` confirms that among h = 2 … 30 only 3 survives on the first 200
full-reptend primes; part 1 found the same for h = 2 … 12 and showed that other moduli allow single-state rosters.)
So every Hit has a partner half a turn away, and the 3 is the gate. The 9 cannot be the gate: s ≡ 0 (mod 9) becomes 3p − s ≡ 3p
(mod 9), which is not 0. The 9 is a reading inside the Hit, not an admission rule.

`mirror(p, s)` returns 3p − s.

### 2.4 The digit laws

The reading follows the digits of 1/p (Capstone Turn, Laws 3 and 4; casting out nines is classical). Let d(t) be the
digit written on the step from tick t − 1 to tick t, d(t) = ⌊b · r(t − 1)/p⌋ (`Plane.digit(t)`). In base 10:
- **Digit-sum law:** s(t) ≡ s(t − 1) − p · d(t) (mod 9). Summed: s(t) ≡ s(0) − p · (d(1) + … + d(t)) (mod 9).
- **Hit by digit sum (dial 0):** tick t is a Hit exactly when d(1) + … + d(t) ≡ p + 1 (mod 3).
- **The class bit is a digit's parity:** on a Hit, c = 1 exactly when the digit written into the tick, d(t), is odd.
  (s(t) = b · r(t − 1) + (1 − d(t)) · p; b = 10 is even and p is odd, so s(t) is even exactly when d(t) is odd.)
- **Hold digits:** the digits 0, 3, 6 and 9 never change whether a tick is a Hit. When tick t − 1 is a Hit and d(t)
  is a hold digit, tick t is a Hit with trit j(t − 1) − d(t)/3 (mod 3): 3 and 6 turn the trit, 0 and 9 hold it.

In base b the digit-sum law holds mod b − 1, so the levels that follow digit sums are the divisors of b − 1. In
base 10 those are 3 and 9 (Capstone Turn, Law 7).

### 2.5 The still point

A Hit is still when s ≡ 6p (mod 9), that is, r ≡ 5p (mod 9). At the still point:
- the trit is j = 2 (u = 0), and the half-turn leaves it there, while the class bit still flips;
- K′ is 2 or 5 (orbit S);
- the 6 sees the half-turn and the 9 does not.

So a still plane is **blind to the half-turn at the 9-level**: reading its trit cannot tell its two half-turn
positions apart. Its class bit can. This matters when a state is to be read by trits alone (3.5).

### 2.6 Counting over one turn

`Plane.counts()` gives, over one turn: m, H, S, the moving Hits with u = +1 and u = −1, and δ.
- **Moving Hits come in mirror pairs.** The half-turn pairs every moving Hit with u = +1 with one with u = −1, so each
  sign has (H − S)/2. (For odd m there is no half-turn; every plane in a part has even m, 3.2.)
- **Full-reptend closed forms** *(elementary, stated here)*. Every non-zero remainder occurs once per turn, so
  counting remainders gives:
  - H = m/3 if p ≡ 1 (mod 3), and (m + 2)/3 if p ≡ 2 (mod 3) (a Hit needs r ≡ −p mod 3);
  - S = ⌊(p − 1 − r₀)/9⌋ + 1 with r₀ = 5p mod 9, the least still remainder (a still Hit needs r ≡ 5p mod 9).
  Checked on all 865 full-reptend primes below 20,000. Plane 17: H = 6, S = 2. Plane 257: H = 86, S = 28.
  Plane 65,537: H = 21,846, S = 7,282.
- **The parity readout δ**† = (Hits at even ticks) − (Hits at odd ticks), at dial 0. For a full-reptend p ≡ 1
  (mod 4), δ = −(3/p) · h(−3p). It was found in the Rotational Relationship Lab, part 1 (Phase 3, E18, exact on 1,818
  primes) and proved as the quadratic case of the Capstone Turn's Balance Law (Law 8); the quadratic case is classical
  (Dirichlet's class number formula). When m/2 is odd (for a full-reptend prime, p ≡ 3 mod 4), the half-turn pairs each
  even-tick Hit with an odd-tick Hit, so δ = 0. Plane 17: δ = h(−51) = 2.

### 2.7 Kinds of plane

| kind | definition | examples | use |
|---|---|---|---|
| silent | no Hits (H = 0) | 13, 73, 5,882,353 | cannot be in any part: a part needs every plane to Hit |
| all-still | every tick a still Hit | 11, 101 | never restricts a part; its trit is always 2 |
| full reptend | m = p − 1 | 7, 17, 19, 257, 65,537 | closed forms for H and S (2.6) |
| register plane† | m = 2^n | 17 (n = 4), 257 (n = 8), 65,537 (n = 16) | fills an n-qubit register exactly (8.2) |

Register planes are the prime factors of 10^(2^(n−1)) + 1 (their period is 2^n). For n = 1 … 6 these are 11; 101;
73 and 137; 17 and 5,882,353; 353, 449, 641, 1,409 and 69,857; and 19,841, 976,193, 6,187,457 and
834,427,406,578,561. With 257 and 65,537 (the Fermat primes, periods 256 and 65,536) they are all in DATASHEET.md D3.
Which primes are silent, and why, is the subject of the Capstone Turn's rounds 10 and 11 (Laws 14 to 16).

### 2.8 Two loops of one prime: the family multipliers

Two planes of the same prime whose starting remainders differ by a factor λ (r′ ≡ λ · r mod p at every tick) read

  s′ = λ · s − (λ + k − 1) · p, with k = ⌊λ · r / p⌋ (the **sector**†),

and both Hit exactly when k ≡ 1 − λ (mod 3) (Capstone Turn, Law 12, the Family Multiplier Law, which writes the
factor as c; here λ, so it is not confused with the class bit). λ is the integer of least absolute value with
that residue: ×5 and ×(5 − p) are the same map, but the formula with λ = 5 − p has many sectors. For a full-reptend
prime every factor is a power of the base, so a factor is a dial turn. Only λ = ±1, ±3 and ±5 have a single sector
where both can Hit, so for them one fixed relation ties the two planes at every tick:

| factor | the 6 | the 9 | K′ |
|---|---|---|---|
| ×(−1), the half-turn | flips | reflects | 1 − K′ |
| ×(−5) | flips | holds | K′ + 3 |
| ×5 | holds | reflects | 4 − K′ |
| ×3 and ×(−3) | ×3 flips, ×(−3) holds | lands on the still point | 2 or 5 |
| ×(±2) | the two planes never Hit together | | |

The identity and the first three are exactly the four maps of the form K′ → ±K′ + constant (mod 6) that keep the
still pair {2, 5}: K′, 1 − K′, K′ + 3 and 4 − K′.

### 2.9 Choosing planes

- **Every plane of a part needs an even period** (Theorem 2 needs the half-turn). In base 10 every full-reptend prime
  has m = p − 1, which is even.
- **A plane must be able to Hit:** never use a silent plane in a part.
- **The power of 2 in m decides a plane's role.** In a part, the planes with the largest v2(m) form the flip set
  (3.3); in an engine, the planes with v2(m) = v2(L) are the ones the Auxiliary Control mirrors (5.6).
- **For qubits, use register planes** (m = 2^n), so one turn fills the register with nothing left over (8.2).
- **Still and moving planes:** if a state is to be read by trits, make sure the flip set holds a moving plane (3.5).

---

## 3. Parts

### 3.1 Rosters and admissible ticks

A **roster**† is a list of planes (p_i, d_i) ticking together. Its period is T = lcm(m_i). A tick t (mod T) is
**admissible**† when every plane Hits. N(R) is the number of admissible ticks per period.

Admissible ticks are found with the generalized Chinese remainder theorem (Ore's theorem, 4.1): each plane's Hit ticks are
residues mod m_i, and the admissible ticks are the residues mod T that agree with one Hit tick of every plane.
`joint_ticks` merges plane by plane and stops if the set grows past a limit (a roster that loose is not a lock).

### 3.2 Theorem 2: no tick is alone

**Theorem 2** (no singleton under Hit-only filtering; Thomas Michael Chilzer Jr., node research, DOI
10.5281/zenodo.24639104). For a nonempty node of full-reptend odd primes, with any fixed offsets, each admissible tick
t has a distinct admissible partner t + T/2 modulo T. Their class words differ in at least one position.
(In this manual's words, a node is a roster, 3.1, and its offsets are the dials.)

**Theorem 2 extended** (Rotational Relationship Lab, part 1, DOI 10.5281/zenodo.24737534; proved there). The partner
exists for any roster of planes, with any bases, any dials and any mix of forward and reverse directions, as long as
at least one period m_i is even: if t is admissible, so is t + T/2. At t + T/2 exactly the planes with
v2(m_i) = v2(T) read the mirror 3p − s, and every other plane reads the same. So N(R) is even: no roster has exactly
one admissible tick.

*Why:* T/2 is an odd multiple of m_i/2 when v2(m_i) = v2(T), so it is a half-turn of that plane; otherwise T/2 is a
multiple of m_i, a whole number of turns. The mirror keeps every Hit (2.3).

Every role in the engine rests on this theorem.

### 3.3 The flip set

The **flip set**† of a part is the set of its planes with v2(m) = v2(T): the planes that change at the half-turn of
the part. It is never empty, because some plane carries the top power of 2 in T.

### 3.4 Certified parts and the catalog

A part is **certified**† when N = 2. Its two ticks are then a and a + T/2 (Theorem 2). `Part.certify()` checks:
1. exactly two admissible ticks;
2. they are T/2 apart;
3. every plane Hits at both;
4. the flip-set law: at the second tick the flip-set planes read the mirror and the others read the same;
5. for T up to a limit (10^6 in the checks), a brute-force count over every tick agrees.

**The catalog** (`data/parts.json`, `catalog()`) holds the 51 certified parts of the Rotational Relationship Lab,
part 2 (E31), with periods from 18 to 696,729,600 and 2 to 14 planes:

| family | parts | what they are |
|---|---|---|
| 11-plane | 7core, 17core, 23core | the certified nodes of the node research |
| 14-plane | 7extended, 17extended, 23extended | their extensions |
| 7-plane | 7core_7, 17core_7, 23shared_7 | the 7-plane nodes |
| small | pair_7_19, triple_17_19_97, quad_17_19_97_193 | the (7, 19) pair at dials (0, 1), the (17, 19, 97) triple at dials (0, 0, 12), the 4-plane node (17, 19, 97, 193) |
| inner | 39 parts | inner nodes: (7, 97, 17), 6 five-plane and 32 six-plane prime sets |

All 51 certify, and every one matches the published record (period, ticks, class words, flip set). DATASHEET.md D6
lists every roster; D5 lists every prime they use.

### 3.5 The part's 3-6-9 sheet

A part's **data sheet**† lists its planes, T, v2(T), the ticks a and a + T/2, the flip set, and the words at both
ticks. The 3-6-9 edition adds the trit words, the orbit word and the still set (`Part.sheet()`; DATASHEET.md D7).

**Part 3-6-9 Sheet Law** *(new here)*. At a + T/2, compared with a:
- every flip-set plane reads the mirror: its class bit flips, its trit reflects (j → 1 − j), its K′ → 1 − K′;
- every other plane reads exactly the same;
- so the class words differ exactly on the flip set, the trit words differ exactly on the **moving** planes of the
  flip set, and the **orbit word and the still set are the same at both ticks**.

*Why:* Theorem 2 says which planes are mirrored; 2.3 says what the mirror does at each level.

**Worked example: pair_7_19**, planes (7, dial 0) and (19, dial 1), T = 18. Both planes have v2(m) = 1 = v2(T), so
both are in the flip set.

| tick | readings | class word | trit word | K′ word | orbit word |
|---|---|---|---|---|---|
| a = 5 | 12, 30 | 11 | 11 | 44 | BB |
| a + T/2 = 14 | 9, 27 | 00 | 00 | 33 | BB |

Both planes are in orbit B, so each trit equals its class bit, and the orbit word BB is the same at both ticks.

**Parts the 9 cannot read.** If every flip-set plane of a part is still, the part's trit word is the same at both
ticks, so its state can be read only through the 6. Three catalog parts are like this:
inner6_19_29_109_113_379_433, inner6_19_29_109_113_433_1297 and inner6_19_29_113_379_433_1297. Across the
catalog's 330 planes, 98 are in orbit A, 102 in S and 130 in B; of the 95 flip-set planes, 19 are A, 31 S and 45 B.

### 3.6 Making new parts

A new part is any roster that certifies. The catalog parts came from the node research (the nodes), from searches
over prime sets and dials (the small and inner parts) and from extending nodes. Useful facts when searching:
- **Turning dials saves planes** (Rotational Relationship Lab, part 1, Phases 1 and 3, which searched full-reptend
  primes). Plane 7 alone is two-state (Hits at ticks 2 and 5). Apart from it, with all dials at 0 the smallest
  two-state roster of full-reptend primes found has 4 planes. With dials, 3 suffice (17, 19, 97 at dials 0, 0, 12),
  and the pair (7, 19) at relative dial 1 is two-state because it extends plane 7. Among full-reptend primes below
  10^6, no other pair is two-state at any dial; this was checked, not proved.
- **Planes that are not full reptend** give more small parts. Plane 11 alone is two-state (m = 2, both ticks still
  Hits), so it can join any part without changing it, as (7, 11) shows. Pairs such as (47, 139) and (19, 241) at
  dials (0, 0), and (7, 241) at dials (0, 1), all certify; 139 and 241 have periods 46 and 30.
- **The dial average.** Averaged over all dial settings, N equals T · ∏(H_i/m_i) exactly (part 1, Phase 1),
  because each plane's Hits are then independent of the others'. This tells you how many admissible ticks to expect
  before you search. A two-state roster is a dial setting far below that average.
- **An engine is a part** (6.1). Any engine, flattened, is a certified roster, so engines are a source of new parts.

---

## 4. Coupling

### 4.1 Configurations and joint ticks

Take parts P_1 … P_n with periods T_i and ticks a_i and a_i + T_i/2. A **configuration** places part i at an
**offset**† o_i (mod T_i): at tick t, part i is at its own tick t + o_i. It is admissible there when

  t + o_i ≡ a_i + s_i · T_i/2 (mod T_i) for s_i ∈ {0, 1},

and s_i is then its **state**†. A **joint tick** is a tick t (mod L = lcm T_i) at which every part is admissible.

**Ore's theorem** (the generalized Chinese remainder theorem; O. Ore, Amer. Math. Monthly 59 (1952) 365–370). The system
t ≡ r_i (mod T_i) has a solution exactly when r_i ≡ r_j (mod g_ij) for every pair, and the solution is then unique
mod L. In `csekit`: `nt.merge`, `nt.crt`.

### 4.2 The Pairwise Rule and the Two-State Theorem

These are proved in the Nested CSE study, part 1 (DOI 10.5281/zenodo.25096176, PROOFS_STEP2.md).

**Pairwise Rule.** Let d_ij = (a_i − o_i) − (a_j − o_j) mod g_ij. A state vector s is the state of a joint
tick exactly when, for every pair i < j:
- if v2(T_i) = v2(T_j): d_ij ∈ {0, g_ij/2} and s_i ⊕ s_j = [d_ij = g_ij/2];
- if v2(T_i) < v2(T_j): d_ij ∈ {0, g_ij/2} and s_i = [d_ij = g_ij/2] (and the same with i and j exchanged).

Each such s belongs to exactly one joint tick mod L. So a configuration is a set of equations over GF(2), one per
pair, unless one pair rules it out.

**Two-State Theorem (two states or none).**
- (a) Every configuration has 0 or 2 joint ticks. With 2, they are t and t + L/2, and at t + L/2 exactly the parts
  with v2(T_i) = v2(L) have changed state.
- (b) Exactly 2^(n−1) · L of the T_1 · … · T_n offset vectors are two-state, and the rest have no joint tick. Up to a
  common shift of all offsets there are exactly 2^(n−1) two-state configurations.

Example (checked exhaustively): pair_7_19 with triple_17_19_97 has 18 × 288 = 5,184 offset vectors, of which
576 = 2 · L (L = 288) are two-state and the rest have no joint tick.

### 4.3 The coupling law

**Coupling law** (Rotational Relationship Lab, part 1, Phase 4; proved there). Put part A at offset 0 and part B at
offset k. With a and b their first ticks and g = gcd(T_A, T_B), the pair has exactly two joint ticks when

  k ≡ b − a  or  k ≡ b − a + g/2 (mod g),

and none for every other k. The coupled pair is again a two-state lock, so the law repeats at every level: parts
of parts, and engines of engines, are always two-state or empty. **You never search for a coupling: the two working
offsets are a formula in the parts' own ticks.** `coupling_offsets(A, B)` returns them.

### 4.4 Building in order

The CSE couples its parts one at a time, in a chosen order:
- part 0 at offset 0;
- part k at o_k = (a_k − X_<k) mod G_k, where X_<k is the first joint tick of parts 0 … k − 1 and
  G_k = gcd(T_k, L_<k), the gcd of T_k with their joint period.

Then t ≡ X_<k (mod L_<k) and t + o_k ≡ a_k (mod T_k) agree mod G_k, so by Ore's theorem the k + 1 parts have a joint
tick, and by the Two-State Theorem exactly two. These are the engine's **base offsets**, and the first joint tick of all n parts is
**X(0)**. Every order gives a two-state engine; the order fixes the base offsets, X(0) and which carrier is first
(5.1).

---

## 5. The engine

The Chilzer State Engine is Thomas Michael Chilzer Jr.'s: its name, its goal (a deterministic, multidimensional,
universal state engine that lets the outcomes of statistical inputs be shaped in predictable ways) and the Auxiliary
Control. The engine below is the direct-addressing engine of the Rotational Relationship Lab, part 2, Phase 5
(DOI 10.5281/zenodo.24791734), the recommended implementation. `Engine(parts)` in `csekit.engine`.

### 5.1 Roles

Let τ = v2(L).
- **Carriers**†: the parts with v2(T_i) = τ. There is always at least one. By the Two-State Theorem, part (a), the carriers
  are exactly the parts that change state between the engine's two ticks.
- **Pinned**† parts: all the others. They keep their state at both ticks.
- **The first carrier** c0: the first carrier in coupling order. It is never written; its state is the **free bit**.

### 5.2 Writes: direct addressing

Every part except c0 is **written**†. Writing bit w_i = 1 moves part i, and only part i, by

  h_i = gcd(T_i, M_i)/2, where M_i = lcm of the other parts' periods.

**Write Lemma (a write flips exactly one relative state).** Nested CSE study, part 1, PROOFS_STEP2.md; measured as the
identity write matrix in the Rotational Relationship Lab, part 2 (E32f, 2,000 of 2,000 engines). Let
r_j = s_j ⊕ (s_c0 · [j is a carrier]) be part j's state relative to the first carrier. A write of part i keeps the
configuration two-state, flips r_i and leaves every other r_j unchanged.

So **the write matrix is the identity**: bit i lives in part i and touches nothing else. Writes are independent and
commute, and every one of the 2^(n−1) write patterns is reachable. `Engine.offsets(w)` gives the offsets for a
pattern w (one bit per written part, in coupling order).

### 5.3 The bit ledger

An engine of n parts holds **n − 1 written bits and one free bit**.
- The 2^(n−1) write patterns give the 2^(n−1) two-state configurations of the Two-State Theorem, part (b), one to one
  (the Bit Conservation Theorem, Nested CSE study, part 1).
- The free bit is the choice between the two ticks (5.6). It is not an input: it cannot change any relative state.
- **The 9 does not change the ledger.** The trit words are fixed by the class words and the build (5.9), so they add
  readings, not bits.

### 5.4 The affine tick law

The engine's two ticks for write pattern w are X(w) and X(w) + L/2, with (Rotational Relationship Lab, part 2, E36b)

  X(w) = X(0) + Σ_i w_i · Δ_i (mod L/2),
  Δ_i = CRT(−h_i mod T_i/2;  0 mod T_j/2 for every j ≠ i).

X(w) is always taken in 0 … L/2 − 1, the earlier of the two ticks (so is X(0)).

*Why:* a write moves part i by h_i and nothing else, so the joint tick must move by an amount that every other part
sees as a whole number of half-turns (0 mod T_j/2) and part i sees as −h_i up to a half-turn. Ore's theorem gives
that amount uniquely mod L/2. `Engine.tick(w)` returns X(w); `Engine.predict(w, a)` returns the read tick X(w) + a · L/2,
the offsets, every part's state, the free bit and every plane's 3-6-9 words, from the data sheets alone.
`Engine.build(w)` recomputes the joint ticks from scratch, as an independent check.

### 5.5 The two output channels

Δ_i ≡ −h_i (mod T_i/2), so (Rotational Relationship Lab, part 2, Phase 5):

  **Δ_i = 0 exactly when T_i divides the lcm of the other periods.** Then h_i = T_i/2: the write is a half-turn of
  part i, which changes its state and leaves the tick where it is.

This gives the engine two output channels:
- **the state channel** (which state each part is in) carries every written bit, exactly;
- **the time channel** (where the tick X(w) sits) carries the bits of the **time-carrying parts**† (Δ_i ≠ 0). Each
  moves the tick by its own Δ_i, and the moves add.

The reference hosts (`HOSTS`; DATASHEET.md D8):

| host | parts | L | written bits | time-carrying parts |
|---|---|---|---|---|
| H5 (C5 in part 2) | inner_7_97_17, triple_17_19_97, quad_17_19_97_193, pair_7_19, inner5_17_19_61_97_181 | 2,880 | 4 | inner5_17_19_61_97_181, Δ = 576 of a half cycle of 1,440 |
| H96 (C96 in part 2) | the nine certified nodes, 96 planes | 1,019,315,404,800 | 8 | none: the 96-plane lock never moves in time |
| H7x | triple_17_19_97, quad_17_19_97_193, inner5_17_19_61_97_181, 17core_7, 23core (no plane 7) | 113,762,880 | 4 | 17core_7 (Δ = 8,125,920) and 23core (Δ = 54,341,280) |

### 5.6 The Auxiliary Control

The **Auxiliary Control**† (Thomas Michael Chilzer Jr.) chooses which of the two ticks is read: X(w) (phase a = 0)
or X(w) + L/2 (a = 1).
- **It flips exactly the carriers.** For a carrier, L/T_i is odd, so L/2 ≡ T_i/2 (mod T_i): a half-turn of the part.
  For a pinned part, T_i divides L/2: no change.
- **It never touches the input.** The relative states r_j, which hold the written bits, are the same at both ticks.
  (Measured as Auxiliary Control isolation in part 2, E34a: every pinned pattern was bit-for-bit identical with the
  control running and without it.)
- **The planes it mirrors** are exactly the planes with v2(m) = v2(L): the flip-set planes of the carriers. In H5
  that is one plane, 193 in quad_17_19_97_193.
- **The free bit α**† is the first carrier's state relative to the all-zero build read at a = 0. From the data
  sheets *(new here, elementary; PROOFS.md P6)*: α = a ⊕ [ (X(w) − X(0)) / (T_c0/2) is odd ], with X(w) and X(0) in 0 … L/2 − 1 as in 5.4. X(w) − X(0) is
  always a multiple of T_c0/2, because every Δ_i is. The representative matters: L/2 is an odd multiple of T_c0/2.
  The Auxiliary Control flips α and leaves every relative state as it was.

### 5.7 Coding inputs

- **Gray coding** (part 2, E34 and E36). Quantize an input to a level and write the level's Gray code, so neighbouring
  levels differ in one written bit. The engine's output pattern is then the Gray code XOR the all-zero build's
  pattern, for every input (E36a). Hamming distances between inputs are carried through exactly, and so is the
  mutual information between input streams (E36d).
- **Shaping** (part 2, E36f, exploratory). With plain binary coding and time-carrying parts whose Δ_i are
  superincreasing and do not wrap around the half cycle, the output tick is an increasing function of the input
  level. In 5,000 random engines of 3–5 parts, 63 gave such a map. Example: quad_17_19_97_193 with two inner
  six-plane parts sends levels 0, 1, 2, 3 to ticks 1,356, 7,404, 9,996 and 16,044 of a half cycle of 30,240.
- **Choosing the channel.** To make input visible in time (for example, to a quantum readout that sees only the
  time channel, 8.9), write time-carrying parts. To hide input from time, write parts whose period divides the
  others' (every write in H96).

### 5.8 What an engine outputs

| output | changes with the input w | changes with the Auxiliary Control | how to get it |
|---|---|---|---|
| read tick X(w) + a · L/2 | through time-carrying parts | yes (by L/2) | `tick`, `predict` |
| part states s_j | every written part | the carriers | `predict(w, a)["states"]` |
| class words | the flip-set planes of switched parts | the planes with v2(m) = v2(L) | `predict(w, a)["words"]` |
| trit words | the moving flip-set planes of switched parts | the moving planes with v2(m) = v2(L) | `predict(w, a)["words"]` |
| orbit words, still sets | never | never | `Part.sheet()` |
| parity readout R | never (5.10) | no | 5.10 |

### 5.9 The 3-6-9 Readout Law

**3-6-9 Readout Law** *(new here)*. Read the engine at write pattern w with free bit α. Part j is half-turned,
relative to the all-zero build read at a = 0, exactly when

  w_j ⊕ (α · [j is a carrier]) = 1  (with w_c0 = 0).

Its flip-set planes then read the mirror 3p − s of their all-zero-build reading; every other plane of every part
reads exactly as in the all-zero build.

*Why* (PROOFS.md, P3): relative to the all-zero build, the relative states change exactly at the written parts
(the Write Lemma); the first carrier changes by α, and with it every carrier (the Two-State Theorem, part (a)); so
part j's state changes by w_j ⊕ α · [carrier]. A certified part sits at one of its two ticks, and the Part 3-6-9 Sheet Law (3.5) says what the
other tick reads.

**What follows:**
- **Every plane's reading at every write is known without a modular power**: from the all-zero build's readings
  (n parts, computed once) and the mirror. `Engine.readings_by_law(w, α)` does this, and it equals
  `Engine.readings_direct(w, a)`, which computes every reading from scratch.
- **Orbit invariance** *(new here)*: no write and no Auxiliary Control ever changes any plane's orbit (A, S or B),
  because the mirror keeps orbits. The orbit word of the whole engine is a property of the build alone.
- **The 9-check** *(new here)*: at every write and phase, every plane is a Hit; every still plane reads j = 2; every
  moving plane keeps its value of j ⊕ c (1 in orbit A, 0 in orbit B). This is orbit invariance read level by level.
  `Engine.nine_check(w, a)` checks the engine's own readings, and `Engine.nine_check(w, a, readings)` checks readings
  that came from elsewhere (a port, a transmitted word). What it can and cannot catch is in 7.3.
- **The trit word carries no new input**: on a moving plane, j = c (orbit B) or j = 1 − c (orbit A); on a still
  plane, j = 2. The trit word is a function of the class word and the orbit word.

**Worked example: H5.** X(0) = 17, L/2 = 1,440; written parts in order: inner_7_97_17, triple_17_19_97, pair_7_19,
inner5_17_19_61_97_181.

| w | a | ticks X(w), X(w) + L/2 | read tick | class words | trit words |
|---|---|---|---|---|---|
| 0000 | 0 | 17, 1,457 | 17 | 101 · 110 · 1100 · 11 · 00100 | 101 · 011 · 2110 · 11 · 01100 |
| 0000 | 1 | 17, 1,457 | 1,457 | 101 · 110 · 110**1** · 11 · 00100 | 101 · 011 · 211**1** · 11 · 01100 |
| 1011 | 0 | 593, 2,033 | 593 | 1**1**1 · 110 · 1100 · **00** · 001**1**0 | 1**1**1 · 011 · 2110 · **00** · 011**1**0 |

The orbit words are BBB · ABA · SBAB · BB · BABBB in every row. The pattern 1011 switches inner_7_97_17 (its flip set
is plane 97), pair_7_19 (both planes) and inner5 (plane 97); inner5 is the time-carrying part, so the tick moves by
Δ = 576 (17 → 593). The Auxiliary Control switches the carrier quad_17_19_97_193, whose flip set is plane 193. In
quad, plane 17 is still (S): its trit is 2 in every row.

### 5.10 The parity readout

The **parity readout**† of a build is the even-minus-odd Hit count over one period L, summed over all planes:

  R = Σ over planes (L/m) · (−1)^(dial + offset) · δ(p),

with δ(p) from 2.6 (the class-number term −(3/p) h(−3p) for full-reptend p ≡ 1 mod 4). (Rotational Relationship Lab,
part 2, Phase 5.) A write changes R only by an odd move of a part with a non-zero δ term: the sign (−1)^(dial + offset)
changes only when h_i is odd.

**Parity invariance** *(new here, elementary; PROOFS.md P5)*. **Under direct addressing, no write of any build ever
changes R.** A written part has an odd h_i only when v2(T_i) = 1. Then every plane of the part has v2(m) = 1, so m/2
is odd, and the half-turn pairs its even-tick Hits with its odd-tick Hits: δ = 0 for every plane of the part. Part 2
found this on all 2,000 engines (E32f) and CQBlocks on 50,590 written blocks (B5), and explained it through the
catalog (the one catalog part with v2(T) = 1 is pair_7_19, whose primes are ≡ 3 mod 4); the reason holds for every
build.

---

## 6. Bigger builds

### 6.1 An engine is a part

**Flattening** (CQBlocks, DOI 10.5281/zenodo.24908937). At write pattern w, list every plane of every part with its
dial raised by its part's offset. The result is one roster with period L and exactly the engine's two ticks, X(w)
and X(w) + L/2, and the same readings. So **every engine is a certified part**: its flip set is the planes with
v2(m) = v2(L), its data sheet can be written like any part's, and it can be used as one part of a bigger engine.
`Engine.flatten(w)`.

The names (Thomas Michael Chilzer Jr.): a **Part**† is a certified roster; a **CQClock**† is parts coupled at their
working offsets; a **CQB**† (Chilzer Quantum Block) is CQClocks coupled the same way, each used as one part. Every
level is a two-state lock.

### 6.2 Adding a block to a host: the five-function rule

When a block B (any part, CQClock or CQB, period L_B) is coupled into a host H (an engine, period L_H), it does
exactly one of five things, decided by two numbers on the data sheets (CQBlocks, the five-function rule;
`five_function(L_B, L_H)`):

| function | rule | what changes |
|---|---|---|
| **carrier-taker**† | v2(L_B) > v2(L_H) | the block becomes the first carrier (the free bit); the host's old first carrier becomes a written bit |
| **co-carrier, moves time** | v2(L_B) = v2(L_H), L_B does not divide L_H | the block switches with the carriers; writing it moves the tick by Δ |
| **co-carrier, silent** | v2(L_B) = v2(L_H), L_B divides L_H | the block switches with the carriers; writing it leaves the tick in place |
| **time shifter**† | v2(L_B) < v2(L_H), L_B does not divide L_H | pinned; writing it flips its state and moves the tick by Δ |
| **silent store**† | v2(L_B) < v2(L_H), L_B divides L_H | pinned; writing it flips its state only |

In every case the lock keeps exactly two ticks and the engine gains exactly one written bit. Adding the block adds
its own planes' terms to the parity readout R, and after that no write changes R (5.10). The same block can play different roles in different hosts: H96 makes every catalog-prime block silent
(every such block's period divides L_H96), and in H7x no block of the CQBlocks census moved time, although H7x's own
parts 17core_7 and 23core do.

### 6.3 Nested engines

A **nesting tree**† has parts at its leaves; each inner node is a little CSE whose units are its children, each
child engine used as one unit (flattened, 6.1). Nested CSE study, part 1 (DOI 10.5281/zenodo.25096176) proves:
- the **Bit Conservation Theorem**: a tree over n parts has n − 1 bits, and write patterns map one to one onto its
  configurations;
- the **Locality Theorem**: the configuration inside a little CSE, up to its own free bit, depends only on the bits of
  its own subtree;
- the **Decomposition Lemma**: at every joint tick of the root, the leaves of a little CSE U are in the states
  S_U or S_U ⊕ c_U (c_U: U's top leaves), so each leaf sits at one of its own two ticks;
- **one free bit**: at every write, reading at X + L/2 flips exactly the top parts.

So nesting changes how bits are grouped, never how many there are.

### 6.4 Gates from engines: gadgets

A **gadget**† V = [U, host] (Nested CSE study, part 1, Stage 2 and the toybox):
- U, the **gate core**, is a little CSE over catalog parts; its own write bits are the **controls**;
- V's own write bit w sets the relation between U and the host: the **target**;
- if the host's period carries at least U's power of 2 (v2(L_host) ≥ v2(L_U)), U's **label wrap** (whether its
  anchor tick lies in the second half of its circle) flips that same relation, so

  target = w ⊕ f(controls);

- if the host carries a smaller power of 2, the free bit absorbs the wrap and there is no gate.

**The half-circle law** (same source) gives f from the data sheets alone. In a little CSE over fixed units, the anchor
tick is τ(w) = τ0 + Σ w_i D_i (mod L), with D_i = CRT(T_i/2 − h_i mod T_i; 0 mod T_j, j ≠ i), and the label wrap is
[τ(w) ≥ L/2]. So f is a threshold of a sum of fixed steps around a circle. An AND is two steps that cross the
half-way mark only together.

**The toybox** (177 gadgets, every one verified exhaustively): all 16 two-input functions and 161 three-input
functions, including majority (MAJ3). The smallest periods: ZERO 576; NOT_A and NOT_B 1,440; A, B and ONE 2,592;
AND, NAND, NOR, XNOR, A_AND_NOT_B and NOT_A_OR_B 12,960; A_OR_NOT_B 48,384; XOR and NOT_A_AND_B 60,480; OR 181,440.
In 54 of the 177 gadgets a control reads back inverted (a fixed offset of 1, given on its data sheet); apply that
offset before feeding one gadget's read-back state into another. A gadget keeps its gate inside bigger trees
(locality).

**AND3, OR3 and MUX** came from no single gadget: none was found among the sampled 4-part cores with their real
steps. This is a sampling result, not a proof. The
reason is the step structure: each step D_i is a fraction of the circle whose denominator divides the part of T_i
that no other unit shares, and the catalog's denominators are few (most often 5, 3, 7, 627, 15, 11).

### 6.5 Linked hosts

Nested CSE study, part 2 (DOI 10.5281/zenodo.25168078; read its ERRATA.md with it). Link two hosts A and B through
their little engines U_A and U_B, without merging the hosts:
- the network holds 2^(n−1) · F states, with **F = gcd(L_A, L_B) / gcd(L_UA, L_UB)**, instead of a merged engine's
  2^(n−1);
- **each factor 2 in F is one extra paired bit**†; the odd part of F gives extra timing positions that are not bits;
- the extra bits behave like a counter (the relative dial between the hosts is one cycle of 2F positions), not like
  independent switches;
- to get k extra paired bits, choose two hosts whose periods both carry at least k more factors of 2 than the gcd of
  the two little engines' periods.

**Three- and four-input AND in the readout.** If three inputs each move the one link by one step, the link's phase is
the sum, and the half-circle comparator (phase ≥ G/2) applied when reading gives AND3 (in 309 of the 600 Stage 1
networks) and AND4 (in 269). **The AND is in the readout, not in the engine**: the engine stays linear (ERRATA E-S2-2).
Chains of links allow inputs of unequal weight (182 functions, against 12 for single links). Making the AND internal
is open.

### 6.6 The 3-6-9 gate in bigger builds

**General form of the readout law** *(new here)*. Wherever a certified part is admissible, its planes read either its
sheet's words at its first tick or its sheet's words at its second tick. So in every build whose leaves are certified
parts (engines, flattened engines, CQBs, nesting trees, gadgets, linked networks), every plane's 3-6-9 reading is set
by its leaf's state and that leaf's sheet. In particular:
- **orbit words never change anywhere in any build**, and the 9-check (5.9) applies to every build;
- every reading of every build can be produced from the leaves' sheets and their states, without a modular power;
- a leaf whose flip set holds only still planes (3.5) is invisible to a trit-only readout at every level.

---

## 7. Reading and checking a build

### 7.1 What to read, and where

- **The input** is in the relative states (5.2): read the part states, XOR the carriers with the first carrier, and
  compare with the all-zero build's relative states. Through the class words: a part's state is which of its two
  class words it shows.
- **The time channel** is in X(w) (5.5).
- **The free bit** is in the first carrier's state, or in which half of the cycle the read tick lies (5.6).
- **The trits** add no input (5.9) but carry the 9-check.

### 7.2 The checks

| check | confirms | needs | `csekit` |
|---|---|---|---|
| certification (3.4) | a part has exactly two ticks, T/2 apart, with the flip-set law | the roster | `Part.certify()` |
| two-state rebuild (5.4) | the engine's predicted ticks are its joint ticks | the parts and w | `Engine.build(w)` against `Engine.predict(w)` |
| readout law (5.9) | every plane reads what the law says | the all-zero readings, w and α | `readings_by_law` against `readings_direct` |
| 9-check (5.9) | every plane is a Hit in its own orbit; still planes at j = 2; moving planes keep j ⊕ c | the build only: **not the input** | `Engine.nine_check(w, a)` |
| parity readout (5.10) | no odd move of a part with δ ≠ 0 | the δ values (DATASHEET.md D5) | 5.10 |
| flattening (6.1) | the engine is a certified part | the engine and w | `Engine.flatten(w).certify()` |

### 7.3 What the 9-check catches and what it cannot

The 9-check is orbit invariance read level by level, so it checks a reading without knowing the input:
- a reading that is **not a Hit** fails it (the 3);
- a Hit in the **wrong orbit** fails it: on a moving plane that shows as j ⊕ c taking the wrong value, on a still
  plane as j ≠ 2;
- a reading in the **right orbit** passes it. That includes the plane's mirror, which is a different input when the
  plane is in its part's flip set. It also includes a mirror on a plane that never mirrors: in H5, plane 17 of
  triple_17_19_97 is not in the part's flip set, so no input changes it, yet its other orbit-A reading, (c, j) = (0, 1)
  in place of (1, 0), passes.

So the 9-check catches non-Hits and wrong orbits, without the input. It cannot tell one valid input from another, and
it cannot catch a mirror the build does not allow. For those, compare the class words with the input, or every
reading with `Engine.readings_by_law(w, α)` (5.9), which needs the input.

On a classical computer every level comes from the same number s, so the 9-check guards an implementation (a port of
the engine, a transmitted word, a readout chain), not the arithmetic. On qubits the levels are separate measurements,
and the still and trit fields give their own known answers (8.4).

---

## 8. The engine on qubits

### 8.1 Five routes

| route | what it computes | circuit | exact answer from | section |
|---|---|---|---|---|
| A. spectral readout | the spectrum of a plane's field | H on every qubit, a diagonal phase oracle, the inverse QFT, measure | the plane's counts (H, S, δ) | 8.3–8.5 |
| B. Hadamard test | the overlap of a field with its half-turn | the field, then one ancilla: H, controlled X on the top qubit, H | the same counts | 8.4 |
| C. half-turn sign | the field's half-turn sign | an amplitude state, then the QFT | the plane's half-turn | 8.6 |
| D. amplitude estimation | the fraction of a lock's admissible ticks | Grover iterations under phase estimation | the part's ticks | 8.9 |
| E. gate circuits | a gadget's gate, target = w ⊕ f(inputs) | multi-controlled X gates from the gate's algebraic normal form | the truth table | 8.10 |

In every route the circuit's exact output distribution is known before it runs. That is what the CSE gives a quantum
computer: computations with known answers, built from number theory, for checking compilers, simulators and chips.

### 8.2 Planes on a register

A **register plane** (m = 2^n, 2.7) fills an n-qubit register exactly (Rotational Relationship Lab, part 2, Phase 6,
the bridge):
- tick t is the basis state |t⟩, and bit j of t is qubit j;
- **the Auxiliary Control is one X gate on the top qubit**: |t⟩ → |t ⊕ 2^(n−1)⟩ = |t + m/2 mod m⟩, the half-turn;
- **a write or a dial is a cyclic shift** |t⟩ → |t + h⟩, an adder; in a spectral readout it multiplies each
  amplitude by a phase and leaves every probability unchanged (8.7).

For a full-reptend Fermat prime (17, 257, 65,537) one turn is exactly 4, 8 or 16 qubits.

### 8.3 The fields

A **field**† is a function on the ticks of one turn. `csekit.fields`:

| field | f(t) | the level it shows | half-turn |
|---|---|---|---|
| Hit (`hit`) | −1 on Hits, +1 elsewhere | the 3 | f(t + m/2) = f(t) |
| class (`class`) | −1 on Hits with c = 1, +1 elsewhere | the 6 | flips the sign on Hits |
| still (`still`) | −1 on still Hits, +1 elsewhere | the 9's fixed point | f(t + m/2) = f(t) |
| trit (`trit`) | ω^u on Hits (ω = e^(2πi/3)), +1 elsewhere | the 9's reflection | f(t + m/2) = conj f(t) |

These are **phase fields** (|f| = 1). The **amplitude states** of route C are normalized vectors ψ: the swap-sign
state (`swap`, u(t) on moving Hits, 0 elsewhere), the still state (`still_amp`, 1 on still Hits) and the class-sign
state (`class_amp`, (−1)^c on Hits).

The spectral readout of a phase field gives P(k) = |F(k)|² with F(k) = (1/m) Σ_t f(t) e^(−2πi k t/m) (`spectrum(f)`;
for an amplitude state, F(k) = m^(−1/2) Σ_t ψ(t) e^(−2πi k t/m)). DATASHEET.md D4 lists all seven spectra of
plane 17.

### 8.4 Selection rules and the Hadamard ladder

**The lowest readout bit is the top qubit read in the X basis.** In the inverse QFT the top qubit receives only an H
before every controlled phase that touches it, and those are diagonal, so the measured lowest frequency bit is the
top qubit measured in the X basis. Write the **odd weight**† for the total probability of the odd outcomes k. Then:

  odd weight = (1 − ⟨X_top⟩)/2, and the Hadamard test of the Auxiliary Control gives P_H(0) = (1 + ⟨X_top⟩)/2,

so **P_H(0) = 1 − odd weight** for every state. Both facts are standard: the first is the semiclassical form of the
QFT (Griffiths and Niu, 1996), and the second is the Hadamard test of X. What is new here is their use with these
fields (PROOFS.md P7). Routes A and B measure the
same quantity, A with the whole register and B with one ancilla.

For a register plane with H Hits, S still Hits and parity readout δ *(the still and trit rows are new here;
the Hit and class rows are Phase 6, E37 and E39)*:

| field | odd weight | P(0) | Hadamard P_H(0) | also |
|---|---|---|---|---|
| Hit | 0 | (1 − 2H/m)² | 1 | P(m/2) = (2δ/m)² |
| class | H/m | (1 − H/m)² | 1 − H/m | |
| still | 0 | (1 − 2S/m)² | 1 | |
| trit | 3(H − S)/(4m) | (1 − 3(H − S)/(2m))² | 1 − 3(H − S)/(4m) | P(k) = P(−k) |

*Why:* ⟨X_top⟩ is the overlap of the field with its half-turn, (1/m) Σ conj f(t) f(t + m/2). The Hit and still
fields are unchanged by the half-turn (overlap 1). The class field changes sign on every Hit (overlap 1 − 2H/m). The
trit field becomes its conjugate, so the overlap is (1/m) Σ conj f(t)², which is 1 off the Hits, 1 on the still Hits
and ω + ω² = −1 per pair of moving Hits: 1 − 3(H − S)/(2m). P(0) is the squared mean of the field.

**The selection rules.** The Hit and still fields have odd weight exactly 0 at every dial: every odd outcome is
forbidden. This comes from the half-turn (2.3), which keeps every Hit and every still Hit.

**Reading counts back from a readout.** On a full-reptend plane, where H is about m/3, the three means
1 − 2H/m, 1 − 2S/m and 1 − 3(H − S)/(2m) are all at least 0, so

  H = (m/2)(1 − √P_hit(0)),  S = (m/2)(1 − √P_still(0)),  H − S = (2m/3)(1 − √P_trit(0)),  |δ| = (m/2)√P_hit(m/2).

A square root loses the sign of the mean. On a plane where a mean is negative, the minus root is taken instead.
Planes 137 (m = 8, H = 6), 641 (m = 32, H = 26) and 19,841 (m = 64, H = 36) have 2H > m. On 11, 101 and 137 every
Hit is still, and 11 and 101 Hit on every tick, so 2S > m as well. Take that sign from the data sheet, never from
the measurement; `circuits/run_on_ibm.py` does this.

**Plane 17** (m = 16, H = 6, S = 2, δ = 2): odd weights 0 / 0.375 / 0 / 0.1875; P(0) = 0.0625 / 0.390625 / 0.5625
/ 0.390625; the **Hadamard ladder**† 3 / 6 / still / 9 = 1 / 0.625 / 1 / 0.8125. The Hit and class rungs are
Phase 6's; the 9 adds the rung 0.8125 and a second rung at 1. Every register plane's values are in DATASHEET.md D3.

### 8.5 Mirror symmetry

Every real field (Hit, class, still) has P(k) = P(−k). So does the trit field: conj f(t) = f(t + m/2) gives
F(−k)* = (−1)^k F(k). Every 3-6-9 phase field therefore has a mirror-symmetric spectrum, and averaging P(k) with
P(−k) removes part of any noise that breaks the symmetry (9.4).

### 8.6 The half-turn sign rule

If an amplitude state satisfies ψ(t + m/2) = σ ψ(t) with σ = ±1, then after the QFT the lowest bit of the outcome is
(1 − σ)/2 with certainty (Capstone Turn, Laws 10 and 13). *Why:* the terms at t and t + m/2 combine as
1 + σ(−1)^k, which is 0 unless (−1)^k = σ.

| state | σ | lowest bit |
|---|---|---|
| swap sign (u on moving Hits) | −1 (u → −u) | 1 |
| class sign ((−1)^c on Hits) | −1 (c flips) | 1 |
| still state (1 on still Hits) | +1 | 0 |

For a product over several planes, σ = (−1)^(number of class-sign planes at the top 2-adic level + number of
swap-sign planes at the top level), and a still plane contributes +1 (Capstone Turn, Law 13). A class flip and a swap
flip on the same top plane cancel.

### 8.7 Products of planes and the convolution law

A product field on N = 2^n ticks is f(t) = ∏_i f_i(t + o_i), each period m_i dividing N (`product_field`). Its
spectrum follows from the single-plane spectra G_i (Phase 6, E38b; `convolution_spectrum`):

  F(K) = Σ over (k_i) with Σ_i k_i N/m_i ≡ K (mod N) of ∏_i G_i(k_i) e^(2πi k_i o_i / m_i).

**The offsets are phase dials on interfering terms**: a write changes no plane's own spectrum, only the phases with
which their lines interfere. A common shift of the whole field changes no P(k) at all (E38a; the Auxiliary Control is
one such shift, E39a).

### 8.8 Three laws of the register

From Phase 6 (E39c, E40a and section 8), with the reason for each:
- **The 2-adic write law.** A shift by h with v2(h) = j acts only on qubits j and above: the reduced state of qubits
  0 … j − 1 does not change. (Adding a multiple of 2^j never changes the low j bits.)
- **The low-bit law.** The distribution of the low j bits of a spectral readout depends only on the field's
  autocorrelation at shifts that are multiples of N/2^j. In a product of planes 17 and 257 on 256 ticks, plane 17
  repeats every 16 ticks, so no relative offset can change the low 4 readout bits. A calibration ladder built from
  writes of one product type is blind there: **ladders must mix families.**
- **The local-witness law.** In a half-turn-invariant field (Hit or still), the top qubit is |+⟩ and untouched until
  the QFT, so the odd weight is exactly that qubit's own error: 0 when it is clean, whatever happens to the others,
  and ε when it is dephased by ε. The odd weight is a single-qubit probe, not a gauge of the whole circuit.

### 8.9 Amplitude estimation of a lock

Mark the ticks t < 2^n whose value mod T is admissible for a part (or mod L for an engine); the engine predicts the
marked fraction a = |marked| / 2^n exactly. Canonical amplitude estimation (Brassard, Høyer, Mosca and Tapp, 2002)
with M = 2^(m_eval) evaluation states then has the exact outcome distribution
P(y) = ½ [F(y/M − θ) + F(y/M + θ)], F(d) = (sin(Mπd) / (M sin(πd)))², θ = arcsin(√a)/π (`ae_distribution`).
Example: pair_7_19 (T = 18) on 5 tick qubits marks t = 5, 14 and 23, so a = 3/32. With 4 evaluation qubits the
circuit (`ae_qasm`) reproduces the exact distribution (Phase 5, E35, for 14 circuits; CQBlocks).

**Amplitude estimation reads the time channel only** (CQBlocks). A state-channel write moves no tick, so the marked
set and the circuit are the same at both values of the bit. To make a written bit visible to this route, write a
time-carrying part (5.5).

### 8.10 Gate circuits

A gadget's gate (6.4) on qubits is the reversible circuit target ← target ⊕ f(inputs):
- compute the algebraic normal form of f (its monomials, by the Möbius transform; `anf`);
- for each monomial, one multi-controlled X from its inputs onto the target (X, CNOT, Toffoli, or a Toffoli ladder
  with ancillas for three or more controls);
- with the inputs and target set to a row (`setting = k`), the circuit is a known-answer test of that row; with H on
  the inputs, each shot reads one row.

`reversible_qasm(table, setting)`. This is the target form of the Chilzer Clockworks Studio™ (where a gadget is
called a Gizmo, DOI 10.5281/zenodo.25214175). For gates made in the readout (6.5), the target's start value is an
input of the circuit, not of the engine.

---

## 9. Building and running circuits

### 9.1 How the circuits are built

**Phase fields (routes A and B).**
- **The phase polynomial.** Any diagonal e^(iφ(x)) on n qubits equals, up to a global phase,
  ∏_S e^(iθ_S · parity(x AND S)) over non-empty bit masks S, with θ_S = −(2/N) Σ_x (−1)^(parity(x AND S)) φ(x) (a
  Walsh–Hadamard transform; `phase_polynomial`).
- **Gray-code chains.** The terms whose highest qubit is t are applied along a Gray-code walk over the lower qubits:
  a CNOT from the qubit that changes into qubit t, then a phase gate u1(θ_S) on qubit t, and one closing CNOT.
  Qubit t's chain costs 2^t CNOTs (qubit 0's costs none), so a field on n qubits costs at most 2^n − 2 CNOTs (14 on
  4 qubits).
- **Skipped chains** (PROOFS.md P8). That a Walsh coefficient vanishes under a symmetry x → x ⊕ e is standard
  Walsh–Hadamard analysis; applied to the half-turn, it decides which chains are empty:
  - a half-turn-invariant field (Hit, still) has θ_S = 0 whenever S contains the top qubit, so the top chain is
    skipped: at most 2^(n−1) − 2 CNOTs, and the top qubit is untouched until the QFT;
  - the trit field (f(t + m/2) = conj f(t)) has θ_S = 0 whenever S does not contain the top qubit, so only the top
    chain can remain: at most 2^(n−1) CNOTs;
  - the class field can use every chain: at most 2^n − 2.

  A chain is also skipped when all its terms happen to vanish, so these are upper bounds. Plane 17 meets them
  exactly: 6 / 14 / 6 / 8 CNOTs for Hit / class / still / trit. Plane 353 does not: its Hit field needs 12 and its
  class field 28 (bounds 14 and 30).
- **The inverse QFT without swaps**: n H gates and n(n − 1)/2 controlled phases; frequency bit j is read from qubit
  n − 1 − j, so the swaps are replaced by relabelling the measured bits.
- **The Auxiliary Control**: X on the top qubit before the inverse QFT (files `spec_*_x.qasm`).
- **The Hadamard test**: H on an ancilla, CNOT from the ancilla to the top qubit, H on the ancilla, measure it.

The phase-polynomial and relabelling forms follow the Chilzer Clockworks Studio™ circuits (DOI 10.5281/zenodo.25214175).

**Amplitude states (route C)**: Qiskit's StatePreparation followed by its QFT, transpiled to u3 and CNOT
(`swap_sign_circuit`, `to_qasm2`). **Amplitude estimation (route D)**: `ae_qasm`, a port of the Phase 5 compiler.
**Gates (route E)**: `reversible_qasm`.

**The simulator.** `simulate(text)` runs an OpenQASM 2.0 text gate by gate on an exact state vector (gates h, x, z,
u1, u3/u, cx, cz, ccx, cu1, measure) and returns the distribution of the measured bits and the gate counts. Every
circuit in this repository reproduces its exact distribution to rounding (within 10^−13; `python -m csekit.check`).

### 9.2 The plane-17 circuit set

`python -m csekit.export` writes `circuits/` (DATASHEET.md D9 has the gate counts):

| files | route | measured | exact answer |
|---|---|---|---|
| `spec_hit.qasm`, `spec_class.qasm`, `spec_still.qasm`, `spec_trit.qasm` | A | 4 bits | the spectra of DATASHEET.md D4 |
| `spec_*_x.qasm` | A with the Auxiliary Control | 4 bits | the same spectra (a shift changes no P(k)) |
| `had_hit.qasm`, `had_class.qasm`, `had_still.qasm`, `had_trit.qasm` | B | 1 bit | P(0) = 1, 0.625, 1, 0.8125 |
| `qft_swap.qasm`, `qft_class_amp.qasm`, `qft_still_amp.qasm` | C | 4 bits | lowest bit 1, 1, 0 |
| `cal_0000.qasm`, `cal_1111.qasm`, `cal_a0.qasm`, `cal_a1.qasm` | readout calibration | 4 or 1 bits | the prepared bits |

`circuits/expected.json` (format `cse-manual-circuits/1`) holds every exact distribution, keyed in Qiskit's bit order,
and the derived readings: the odd weights and Hadamard values of the four fields, the Hit count 6, the still count 2,
the moving count 4, the class number 2 and the three lowest bits. `plane_set(p, dial, outdir)` writes the same set
for any register plane with both still and moving Hits, at any dial: 17, 257, 353, 449, 641, 19,841, 976,193,
6,187,457 and 65,537 (DATASHEET.md D3). Plane 257 takes 8 tick qubits plus the Hadamard ancilla. Plane 65,537 takes
16; its class field alone needs up to 2^16 − 2 = 65,534 CNOTs, and its set takes about 13 minutes to build without the
amplitude states (`with_amplitude=False`). The runner reads any of these sets.

### 9.3 Running

- **Composer route.** Open a `.qasm` file in IBM Quantum Composer (or any OpenQASM 2.0 tool), run it, and compare the
  histogram with the file's entry in `expected.json`.
- **Script route** (`circuits/run_on_ibm.py`, adapted from the Clockworks runner):
  - `python run_on_ibm.py local` runs every circuit on Qiskit's simulator and prints PASS or FAIL for each;
  - `plan [backend]` compiles for a chip on one layout and reports gate counts and an estimate of quantum time,
    without submitting;
  - `run [backend] [shots]` submits one job after you confirm and saves a record;
  - `score <record.json>` scores a record: raw and readout-corrected distances from the exact answers, and the
    derived readings (tolerance 0.5 for the counts and the class number, 0.03 for the other readings).
- **One layout, corrected by physical qubit.** Every circuit of the set runs on the same physical qubits (chosen for
  the main circuit, `spec_class.qasm`), so the calibration circuits describe the qubits that measured each bit. The
  script uses the IBM account saved on your computer and never asks for or stores a key.
- **Cost.** At the Phase 6 rate (24 circuits × 8,192 shots used 54 s), 19 circuits × 4,000 shots take about 21 s of
  quantum time.

### 9.4 Rules for real hardware

From the hardware runs of Phase 6 (ibm_kingston, ibm_marrakesh, ibm_fez) and the Chilzer QPU Doctor™ (Rotational
Relationship Lab, part 3, DOI 10.5281/zenodo.24847073):
- **Stay inside the hardware's depth.** The 4-qubit plane-17 circuits (25–42 CZ after routing) came out within
  0.05–0.10 of exact on three machines; the 8-qubit plane-257 field at 298 CZ was about 94% scrambled.
- **Correct readout by physical qubit.** A readout calibration is valid only for the physical qubit it measured.
- **Use the selection rules.** For the Hit and still fields every odd outcome is forbidden: post-selecting on even
  outcomes brought 44 of 44 Hit readouts closer to exact (mean distance 0.092 → 0.076). Leak inversion (undoing
  uniform noise using the odd weight) did the same (0.092 → 0.077).
- **Use the mirror symmetry.** Averaging P(k) with P(−k) improved 82 of 86 readouts (0.100 → 0.081), for every real
  field; the trit field has the symmetry too (8.5).
- **Average over writes.** A write changes the circuit but provably not the answer (8.7). Averaging 16 moves cut the
  error by 14–32% at no extra shots, and the spread of the moves shows which are bad without knowing the answer (on
  ibm_kingston, moves with o ≡ 3 mod 4).
- **Use the top qubit as a sentinel.** In a Hit or still field the top qubit is untouched until the QFT, so the odd
  weight (its **leak**) is that one qubit's error (8.8). A sentinel or Hadamard check far from its exact value (for
  example a qubit stuck reading 1) flags the run before its answer is trusted.
- **The QPU Doctor's whole-chip check.** The plane-17 Hit field splits exactly in two, because its top qubit is never
  acted on: a 3-qubit block does all the computation (the 8 signs and the rest of the Fourier transform, 12 CZ), and
  the top qubit becomes a sentinel that gets H, waits for the block's time, gets H and is measured. Tile the chip with
  such 4-qubit patches.
  - **Leak** = the sentinel's rate of 1s. **Flag line** = 0.10, or twice the chip's median leak if higher.
    **Strong line** = max(0.15, flag line + 0.05).
  - **Status:** readout fault (e0 or e1 ≥ 0.15); phase fault (readout below 0.10 and leak at or above the strong
    line); borderline (readout 0.10–0.15, or leak between the lines); otherwise healthy.
  - **Diagnosis:** a qubit whose frequency is off by Δf leaks leak(W) = c + a · sin²(π · Δf · W) after a wait W; a
    spin echo cancels a steady offset but not random noise.
  - **The two-check rule:** avoid a qubit that is not healthy in both of two checks an hour or more apart, or that is
    firmly faulty in the latest; watch a qubit flagged in only one check, or only borderline.
- **The still field as a second known-answer block** *(derived here; not yet run on hardware)*. Like the Hit field,
  the plane-17 still field leaves the top qubit untouched and forbids every odd outcome, with a different known
  answer: P(0) = 9/16 and 1/16 on every other even outcome. A block that reads both fields checks a chip against two
  known answers with the same sentinel.

---

## 10. Recipes

Each recipe is a script in `examples/`; run it from the repository root (`python examples/r1_plane.py`).

**R1. Read a plane at the 3-6-9 gate** (`examples/r1_plane.py`).
1. `pl = Plane(17)`; for each tick t in range(pl.m): `gate(17, pl.s(t))`.
2. `pl.counts()` gives H, S, the moving counts and δ; for a full-reptend prime compare `full_reptend_counts(p)`.

**R2. Certify a part and read its sheet** (`examples/r2_part.py`).
1. `x = Part("my_part", [(17, 0), (19, 0), (97, 12)])`.
2. `x.certify()`: every value must be True.
3. `x.sheet()`: ticks, flip set, class, trit and orbit words, still set. If every flip-set plane is still, plan to
   read the part through its class bits.

**R3. Build an engine and write a word** (`examples/r3_engine.py`).
1. `e = Engine([part_by_name(n) for n in names])`; check `e.carriers`, `e.written`, `e.time_parts`.
2. Choose the bits w (one per written part, in order; Gray-code a level, 5.7).
3. `pr = e.predict(w, a)`: the tick, the states, the free bit α and every plane's words.
4. Check: `e.build(w)` equals `pr["ticks"]`; `e.readings_by_law(w, pr["alpha"]) == e.readings_direct(w, a)`;
   `e.nine_check(w, a)`.

**R4. Add a block to a host** (`examples/r4_block.py`).
1. `five_function(block.T, host.L)` names the block's role before you build.
2. `Engine(host_parts + [block])`; its carriers, written bits and Δ confirm the role.

**R5. Put a gate on qubits** (`examples/r5_gate.py`).
1. Write the gate's truth table (row index = input bits, bit i = input i).
2. `reversible_qasm(table, setting=k)` for each row k gives a known-answer circuit; `setting=None` gives the
   superposed test.
3. `simulate(text)["dist"]` confirms each row.

**R6. Export a plane's circuit set** (`examples/r6_export.py`).
1. Choose a register plane and a dial: `plane_set(257, dial, outdir)` (8 qubits) or the default plane 17.
2. Read the exact answers from `expected.json`; the derived readings follow 8.4.

**R7. Run on a simulator or a chip.**
1. `python circuits/run_on_ibm.py local`: every circuit must PASS.
2. `plan`, then `run` with your own IBM account; `score` the record.
3. Apply 9.4: correct readout by physical qubit, post-select the Hit and still fields, symmetrize, and check the
   sentinel.

**R8. Estimate a lock's fraction on qubits** (`examples/r8_amplitude.py`).
1. Choose n tick qubits with 2^n above the part's period; mark t < 2^n with t mod T admissible.
2. `ae_qasm(marked, n, m_eval)`; the exact answer is `ae_distribution(len(marked) / 2**n, 2**m_eval)`.
3. Remember that only time-carrying writes change the marked set (8.9).

**R9. Read a product of planes** (`examples/r9_product.py`).
1. `f = product_field(8, [(17, "hit", o17), (257, "class", 0)])`.
2. `convolution_spectrum(8, specs)` gives the exact spectrum from the single planes; the low 4 bits never depend on
   o17 (8.8).

---

## 11. Limits and open questions

**What the CSE does not do.**
- It is deterministic: it carries information exactly and cannot add any. No quantum advantage has been shown.
- **The 9 adds no states and no bits** (5.3, 5.9). It adds readings, checks and known answers.
- An engine's input lives in its states; only time-carrying parts move its tick, and amplitude estimation sees only
  the tick (8.9).
- On today's chips the 4-qubit circuits work and the 8-qubit plane-257 field at 298 CZ does not (9.4).

**Known limits of the build.**
- `joint_ticks` stops when a roster's intermediate set of ticks passes 2,000,000, and brute-force certification runs
  only up to a chosen period; the CRT itself has no size limit.
- Three parts of the catalog cannot be read by trits alone (3.5).
- No sampled gadget gives AND3, OR3 or MUX (6.4); the AND3 and AND4 of linked hosts are made in the readout, not in the
  engine (6.5).
- A one-family calibration ladder is blind in the low readout bits (8.8).
- Register planes above n = 6 need the factors of 10^(2^(n−1)) + 1.

**Not yet run on hardware.** The still-field, trit-field and amplitude-state circuits of `circuits/` have exact
answers and pass on simulators; they have not run on a real chip. The Hit and class circuits of plane 17 have
(Phase 6).

**Open questions.**
- What the mod-8 Hit profiles of p ≡ 1 (mod 8) encode (Phase 5, E33c), and the k = m/4, m/8 and 3m/8 lines of the
  spectra (Phase 6, E37e).
- Whether an engine can make an AND internally (Nested CSE study, part 2).
- Whether the still and trit fields' known answers give better hardware checks than the Hit field alone (9.4).
- Whether every silent prime is a single unit, as all 22 found so far are, from 13 up to the repunit probable prime R₂₇₀₃₄₃ (Capstone
  Turn, round 11; a conjecture, not a law).

---

*Chilzer State Engine™, Chilzer Clockworks Studio™ and Chilzer QPU Doctor™ are trademarks of Thomas Michael Chilzer Jr.
(see [TRADEMARKS.md](TRADEMARKS.md)). Text: CC BY-NC 4.0 ([LICENSE-DOCS.md](LICENSE-DOCS.md)); code: PolyForm
Noncommercial 1.0.0 ([LICENSE.md](LICENSE.md)), with the Stewardship & Peace Clause ([STEWARDSHIP.md](STEWARDSHIP.md)).*
