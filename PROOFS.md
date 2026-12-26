# Proofs of the results new in this manual

Companion to [MANUAL.md](MANUAL.md). This file proves every statement the manual marks *(new here)*. It also proves
two standard facts the manual applies to its fields (P7 Claim 1 and P8), so the manual is complete in itself. Every
other statement is proved in the source the manual names, listed in [SOURCES.md](SOURCES.md). `python -m csekit.check`
checks each result below on many cases. A check is not a proof, but a wrong proof would show up there as an
exception.

**Credit.** These results come from Thomas Michael Chilzer Jr.'s work: his planes, 3-6-9 gate, Theorem 2, Chilzer
State Engine and Auxiliary Control. The statements and proofs were written by Claude (Anthropic), AI contributor,
directed and reviewed by the author. Most are elementary consequences of known results, and they are labelled as such.

**Setting and notation.** As in MANUAL.md chapter 1. A plane (p, d) has period m and reading s(t) = p + r(t), with
r(t) = 10^(t + d) mod p. p is a prime other than 2, 3 and 5. A part is a certified roster: exactly two admissible
ticks, a and a + T/2, and every plane period is even.

**Scope.** The proofs are written for base 10 and the forward direction. P0, P2–P6, P8 and P9 hold unchanged for
any base b with p ∤ b and either direction. They use only b^(m/2) ≡ −1 (mod p), which holds whenever m is even
because −1 is the only square root of 1 other than 1 mod a prime, and p² ≡ 1 (mod 6), which holds for every prime
p > 3. P1 needs every non-zero remainder once per turn (a full-reptend prime in its base). The digit laws of
MANUAL.md 2.4 are base-dependent: they hold mod b − 1, and reading the class bit as a digit's parity needs an even
base.

---

## P0. The mirror at each level (used throughout)

For even m, 10^(m/2) ≡ −1 (mod p), so r(t + m/2) = p − r(t) and s → 3p − s. On a Hit (3 | s), write q = s/3; the
mirror sends q → p − q.
- **The 3:** 3 | s ⇔ 3 | 3p − s.
- **The 6:** 3p is odd, so s and 3p − s have opposite parity. With 3 | s, 6 | s ⇔ s is even, so c → 1 − c.
- **The 9:** j = pq mod 3 → p(p − q) = p² − pq ≡ 1 − j (mod 3), because p² ≡ 1 (mod 3). And u ≡ q + p → p − q + p =
  2p − q ≡ −(q + p) (mod 3), so u → −u.
- **K′:** K′ = pq mod 6 → p² − pq ≡ 1 − K′ (mod 6), because p ≡ ±1 (mod 6) gives p² ≡ 1 (mod 6).
- **Orbits:** K → 1 − K on Z₆ swaps 0 ↔ 1, 2 ↔ 5 and 3 ↔ 4, so each of the sets {0, 1}, {2, 5} and {3, 4} is sent to
  itself. **The mirror never changes a plane's orbit.**
- **The still point:** u = 0 ⇔ q ≡ −p (mod 3) ⇔ j = pq ≡ −p² ≡ 2 (mod 3). j = 2 is the only fixed value of j → 1 − j
  (2j ≡ 1 forces j ≡ 2), and u = 0 the only fixed value of u → −u. In K′: K′ mod 3 = 2 ⇔ K′ ∈ {2, 5}.
- **The orbit table** (MANUAL.md 2.2): K′ mod 2 = q mod 2 (p is odd) = 1 − c and K′ mod 3 = j. So K′ = 0 ⇔ (c, j) = (1, 0),
  K′ = 1 ⇔ (0, 1), K′ = 3 ⇔ (0, 0), K′ = 4 ⇔ (1, 1), K′ = 2 ⇔ (1, 2) and K′ = 5 ⇔ (0, 2). Orbit A is j = 1 − c,
  orbit B is j = c, and orbit S is j = 2. ∎

---

## P1. Full-reptend counts (MANUAL.md 2.6; elementary)

**Claim.** If p is full reptend in base 10 (m = p − 1), then over one turn:
- H = m/3 when p ≡ 1 (mod 3), and H = (m + 2)/3 when p ≡ 2 (mod 3);
- S = ⌊(p − 1 − r₀)/9⌋ + 1, where r₀ = 5p mod 9;
- the moving Hits number (H − S)/2 with u = +1 and (H − S)/2 with u = −1.

*Proof.* Over one turn r takes each value 1, …, p − 1 exactly once.
- A Hit is 3 | p + r, that is, r ≡ −p (mod 3).
  - If p ≡ 1 (mod 3), we need r ≡ 2 (mod 3). Since 3 | p − 1, there are (p − 1)/3 = m/3 such values in 1 … p − 1.
  - If p ≡ 2 (mod 3), we need r ≡ 1 (mod 3). The values are 1, 4, …, p − 1, which is (p − 2)/3 + 1 = (m + 2)/3 of them.
- A still Hit is s ≡ 6p (mod 9) (P0: q ≡ −p mod 3 ⇔ s = 3q ≡ −3p ≡ 6p mod 9), that is, r ≡ 5p (mod 9).
  - r₀ = 5p mod 9 is never 0, because 9 does not divide 5p.
  - The values r ≡ r₀ (mod 9) in 1 … p − 1 are r₀, r₀ + 9, …, and there are ⌊(p − 1 − r₀)/9⌋ + 1 of them. With
    floor division the formula also gives 0 when r₀ > p − 1, as for p = 7.
- The half-turn t → t + m/2 is a bijection on Hits. It sends u → −u (P0), so it pairs the moving Hits with u = +1 with
  those with u = −1. ∎

## P2. The Part 3-6-9 Sheet Law (MANUAL.md 3.5)

**Claim.** In a certified part with ticks a and a + T/2, compared with tick a:
- every flip-set plane reads 3p − s at a + T/2, and every other plane reads the same;
- the class words differ exactly on the flip set;
- the trit words differ exactly on the flip-set planes that are not still;
- the orbit word and the still set are the same at both ticks.

*Proof.* Theorem 2 (MANUAL.md 3.2) says which planes read the mirror: a plane of period m_i is advanced by T/2,
which is an odd multiple of m_i/2 exactly when v2(m_i) = v2(T). At both ticks every plane is a Hit. By P0:
- the mirror flips c on every flip-set plane;
- it changes j exactly when j ≠ 2, that is, on the moving planes;
- it keeps every orbit.

Unmirrored planes keep everything. So the orbit word is the same at both ticks, and so is the still set (orbit S). ∎

**Corollary (parts the 9 cannot read).** If every flip-set plane of a part is still, its two trit words are equal.

## P3. The 3-6-9 Readout Law (MANUAL.md 5.9)

**Setting.**
- An engine has parts 0 … n − 1, coupled in order with base offsets o_i, carriers C (v2(T_i) = v2(L)) and first
  carrier c0.
- Write pattern w has one bit per part, with w_c0 = 0. The offsets are o_i + w_i h_i, and the read tick is
  t = X(w) + a · L/2.
- s_i is part i's state at the read tick: its local tick t + o_i + w_i h_i is a_i + s_i T_i/2.
- s⁰ is the state vector of the all-zero build read at X(0).
- α = s_c0 ⊕ s⁰_c0.

**Claim.** s_j ⊕ s⁰_j = w_j ⊕ (α · [j ∈ C]) for every part j. So, compared with the all-zero build, part j's
flip-set planes read the mirror exactly when this bit is 1, and every other plane reads the same.

*Proof.*
- Define the relative states r_j = s_j ⊕ s_c0 · [j ∈ C].
  - By the Two-State Theorem, part (a) (MANUAL.md 4.2), moving from one of the engine's two ticks to the other flips
    exactly the carriers, and c0 is one of them. So r is the same at both ticks of a configuration.
  - The Write Lemma (MANUAL.md 5.2) says writing part i flips r_i and no other r_j. Its h_i depends only on the periods, so
    writes can be applied one after another in any order.
  - Starting from the all-zero build, r = r⁰ ⊕ w, where r⁰ is the all-zero build's relative state vector.
- Then s_j ⊕ s⁰_j = (r_j ⊕ r⁰_j) ⊕ [j ∈ C] · (s_c0 ⊕ s⁰_c0) = w_j ⊕ [j ∈ C] · α.
- A plane's reading depends only on its part's local tick, because its remainder is 10^(local tick + dial) mod p.
  The local tick is a_j at state 0 and a_j + T_j/2 at state 1. So when s_j = s⁰_j the part reads its all-zero-build
  words, and otherwise it reads its other tick's words. These are given by P2. ∎

**Remark.** The law uses no modular power beyond the all-zero build's readings: each later reading is s or 3p − s.

## P4. Orbit invariance, the 9-check, and what the trits carry (MANUAL.md 5.9 and 7.3)

**Claims.**
- (a) At every write and phase, every plane of an engine is in the same orbit as in the all-zero build.
- (b) The 9-check is equivalent to (a): every plane is a Hit; a still plane reads j = 2; a moving plane keeps j ⊕ c,
  which is 1 in orbit A and 0 in orbit B.
- (c) On every plane, j = c ⊕ 1 (orbit A), j = c (orbit B) or j = 2 (orbit S). So the trit word is a function of the
  class word and the orbit word.

*Proof.*
- (a) By P3 each reading is its all-zero-build reading or that reading's mirror, and the mirror keeps orbits (P0).
- (c) Read it off the orbit table in P0.
- (b) Assume (a). Then (b) follows from (c), because every reading is a Hit (it is s or 3p − s with 3 | s).
  Conversely, assume a Hit satisfies (b):
  - a still plane reads j = 2, so its K′ is in {2, 5};
  - a moving plane has j ⊕ c ∈ {0, 1}, so j ≠ 2, and the value of j ⊕ c names orbit A or orbit B;
  - either way the orbit is the all-zero build's. ∎

## P5. Parity invariance (MANUAL.md 5.10; elementary)

**Claim.** Under direct addressing, no write changes R = Σ over planes (L/m)(−1)^(dial + offset) δ(p), in any build
whose plane periods are all even.

*Proof.* Writing part i changes its offset by h_i and changes no other offset, so R changes only if h_i is odd and
part i's planes carry a non-zero δ term. The proof shows that a written part with odd h_i has δ = 0 on every plane.
- h_i = gcd(T_i, M_i)/2 is odd exactly when v2(gcd(T_i, M_i)) = min(v2(T_i), v2(M_i)) = 1.
- If v2(T_i) ≥ 2, then v2(M_i) = 1. So every other part has v2 = 1, and part i is the only part at the top power of 2:
  it is the only carrier, and so it is c0, which is never written.
- So a written part with odd h_i has v2(T_i) = 1. Every one of its planes then has v2(m) = 1, since m is even and
  divides T_i.
- On a plane with m/2 odd, the half-turn t → t + m/2 changes the parity of t and keeps every Hit. It pairs each Hit
  at an even tick with a Hit at an odd tick, so δ(p) = 0. ∎

## P6. The free bit from the data sheets (MANUAL.md 5.6)

**Claim.** X(w) − X(0) is a multiple of T_c0/2, and α = a ⊕ [(X(w) − X(0))/(T_c0/2) is odd]. Here X(w) and X(0)
are the earlier of their two ticks, in 0 … L/2 − 1 (MANUAL.md 5.4). They must be actual joint ticks: another
representative mod L/2 would change the quotient by L/T_c0, which is odd.

*Proof.*
- Every Δ_i with i ≠ c0 is 0 mod T_c0/2 by its definition (MANUAL.md 5.4), and c0 is never written.
- X(w) ≡ X(0) + Σ w_i Δ_i (mod L/2), and T_c0/2 divides L/2. So X(w) − X(0) = q · T_c0/2 for an integer q.
- c0's offset never changes. Its local tick at the read tick, minus its local tick in the all-zero build at X(0), is
  X(w) − X(0) + a · L/2.
- c0 is a carrier, so L/T_c0 is odd and L/2 ≡ T_c0/2 (mod T_c0).
- So the difference is (q + a) · T_c0/2 mod T_c0. c0 is at its other tick exactly when q + a is odd. ∎

## P7. The lowest readout bit, the Hadamard identity and the field table (MANUAL.md 8.4 and 8.5)

**Claim 1** (standard: the semiclassical QFT of R. B. Griffiths and C.-S. Niu, Phys. Rev. Lett. 76 (1996) 3228, and
the Hadamard test; proved here for completeness). For any n-qubit state ρ, the probability that the inverse QFT's
lowest frequency bit reads 1 (the odd weight) is (1 − ⟨X_top⟩)/2. The Hadamard test of X_top (H on an ancilla, a CNOT from the ancilla to the top qubit,
H, measure the ancilla) gives P_H(0) = (1 + ⟨X_top⟩)/2. So P_H(0) = 1 − odd weight.

*Proof.*
- In the inverse QFT (`csekit.circuits.inverse_qft`), the first gate on the top qubit is H, and frequency bit 0 is
  read from that qubit. Every later gate that touches it is a controlled phase, which is diagonal in its
  computational basis.
- Diagonal gates commute with measuring that qubit in the computational basis. So the outcome has the distribution of
  measuring H ρ_top H in the computational basis, and P(1) = ⟨−|ρ_top|−⟩ = (1 − ⟨X_top⟩)/2.
- The Hadamard test of a unitary U gives P(0) = (1 + Re⟨U⟩)/2. Here U = X_top is Hermitian, so ⟨X_top⟩ is real.
- With the swaps of a standard inverse QFT the same holds after relabelling. ∎

**Claim 2 (the field table).** On a register plane (m = 2^n) with H Hits, S still Hits and parity readout δ, the
phase fields of MANUAL.md 8.3 have the following values.

| field | ⟨X_top⟩ | odd weight | P(0) |
|---|---|---|---|
| Hit | 1 | 0 | (1 − 2H/m)² |
| class | 1 − 2H/m | H/m | (1 − H/m)² |
| still | 1 | 0 | (1 − 2S/m)² |
| trit | 1 − 3(H − S)/(2m) | 3(H − S)/(4m) | (1 − 3(H − S)/(2m))² |

The Hit field also has P(m/2) = (2δ/m)².

*Proof.* For ψ = f/√m, X_top|t⟩ = |t + m/2 mod m⟩, so ⟨X_top⟩ = (1/m) Σ_t conj f(t) · f(t + m/2). Use P0 and P1.
- **Hit and still.** The half-turn keeps Hits and keeps still Hits, so f(t + m/2) = f(t) and ⟨X_top⟩ = 1.
- **Class.** The half-turn keeps Hits and flips c on each, so f(t + m/2) = −f(t) on the H Hits and f(t + m/2) = f(t)
  elsewhere. So ⟨X_top⟩ = (m − 2H)/m.
- **Trit.** The half-turn sends u → −u, so f(t + m/2) = conj f(t), and ⟨X_top⟩ = (1/m) Σ conj f(t)². The terms are:
  - 1 at each of the m − H non-Hits;
  - 1 at each of the S still Hits;
  - ω^(−2u) at each moving Hit, which is ω on u = +1 and ω² on u = −1;
  - with (H − S)/2 of each sign, the moving Hits give ((H − S)/2)(ω + ω²) = −(H − S)/2.
  - In total ⟨X_top⟩ = (m − H + S − (H − S)/2)/m = 1 − 3(H − S)/(2m).
- **The odd weights** follow from Claim 1.
- **P(0)** = |(1/m) Σ f|², the square of the field's mean. The means are:
  - Hit: (m − 2H)/m;
  - Class: (m − H)/m, because the half-turn pairs the Hits with c = 1 with those with c = 0, so H/2 of them have c = 1;
  - Still: (m − 2S)/m;
  - Trit: 1 − 3(H − S)/(2m). Every value of the trit field is a cube root of unity, and for those conj(f)² = f.
    So Σ f = Σ conj(f)², the sum computed for ⟨X_top⟩ above: m − 3(H − S)/2.
- **P(m/2)** = |(1/m) Σ f(t)(−1)^t|² = |(1/m)(Σ_even − Σ_odd)|². For the Hit field, f = 1 − 2·[Hit], so Σ_even − Σ_odd =
  −2δ (the 1s cancel because m is even). ∎

**Claim 3 (mirror symmetry).** Every real field has P(k) = P(−k). So does the trit field, whose spectrum satisfies
conj F(−k) = (−1)^k F(k).

*Proof.*
- For a real field, F(−k) = conj F(k).
- For the trit field: conj F(−k) = (1/m) Σ conj f(t) e^(−2πi k t/m) = (1/m) Σ f(t + m/2) e^(−2πi k t/m). Substitute
  t → t − m/2 to get e^(iπk) F(k). ∎

**Claim 4 (reading counts back).** If 2H ≤ m, 2S ≤ m and 3(H − S) ≤ 2m, then H = (m/2)(1 − √P_hit(0)),
S = (m/2)(1 − √P_still(0)) and H − S = (2m/3)(1 − √P_trit(0)).

*Proof.* Each P(0) of Claim 2 is the square of a number that is ≥ 0 under these conditions. Take the square root and
solve. For a full-reptend plane H ≤ (m + 2)/3, so the conditions hold for every m ≥ 4. ∎

**Claim 5 (the still field of plane 17).** The still Hits of plane 17 are t = 4 and t = 12. So
F(k) = [k = 0] − (1/8)(e^(−iπk/2) + e^(−3iπk/2)), and:
- P(0) = (3/4)² = 9/16;
- P(k) = 1/16 for even k ≠ 0, because the bracket is 2e^(−iπk/2);
- P(k) = 0 for odd k, because the bracket vanishes. ∎

## P8. Skipped chains (MANUAL.md 9.1)

That a Walsh coefficient vanishes when the function is invariant, or antisymmetric, under x → x ⊕ e is standard
Walsh–Hadamard analysis. This section applies it to the half-turn e = 2^(n−1) and counts what it saves.

**Claim.**
- In the phase polynomial θ_S = −(2/N) Σ_x (−1)^(|x ∧ S|) φ(x), a half-turn-invariant field (Hit, still) has θ_S = 0
  for every S that contains the top bit.
- The trit field has θ_S = 0 for every S that does not contain it.
- So the Gray-code construction skips the top chain for the Hit and still fields (at most 2^(n−1) − 2 CNOTs, and
  the top qubit untouched), and keeps at most the top chain for the trit field (at most 2^(n−1) CNOTs). A lower
  chain is also skipped when all its terms happen to vanish, so these are upper bounds (plane 353's Hit field needs
  12 of its 14).

*Proof.* Pair each x with x′ = x ⊕ 2^(n−1) = x + m/2 (mod m). The parities |x ∧ S| and |x′ ∧ S| are equal when
S does not contain the top bit, and opposite when it does.
- **Hit and still:** φ(x′) = φ(x), so for S containing the top bit the paired terms cancel.
- **Trit:** φ ∈ {0, ±2π/3} with φ(x′) = −φ(x) as real numbers (u → −u), so for S without the top bit the paired terms
  cancel.
- **Counting the chains:**
  - Qubit t's chain applies exactly the terms whose highest bit is t. It is the identity when they all vanish, and it
    is skipped then.
  - Every S whose highest bit is below the top avoids the top bit. So for the trit field every chain except the top
    one vanishes.
  - Chain t costs 2^t CNOTs (none for t = 0).
  - Skipping the top chain leaves at most Σ_{t=1}^{n−2} 2^t = 2^(n−1) − 2 CNOTs. Keeping only it leaves at most
    2^(n−1). ∎

## P9. The 3-6-9 gate in bigger builds (MANUAL.md 6.6)

**Claim.** In every build whose leaves are certified parts, at every tick where the build is admissible, every leaf is
at one of its two ticks. So every plane reads its leaf's sheet at that tick: the base words or the mirrored words.
Orbit invariance and the 9-check hold at every level.

*Proof.*
- An admissible tick of the build makes every plane Hit. So it makes each leaf admissible at its own local tick.
- A certified part has exactly two admissible ticks, so the local tick is one of them.
- P2 gives what each reads. P0 gives orbit invariance.
- For nesting trees the same follows from the Nested CSE study's Decomposition Lemma: a little CSE's leaves are in the states S_U
  or S_U ⊕ c_U. ∎
