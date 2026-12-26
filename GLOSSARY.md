# Glossary

Companion to [MANUAL.md](MANUAL.md). One name per idea. The **origin** column says whose term it is:
- **TMC** is a term of Thomas Michael Chilzer Jr.'s work, standard within it but not in mathematics or physics;
- **std** is standard in the field (given so readers know which words they can look up elsewhere);
- **here** is a term introduced in this manual.

Terms marked † in the manual are the TMC and here terms. A reader from outside the project should treat them as
defined by this manual, not as field vocabulary.

| term | meaning | manual | origin |
|---|---|---|---|
| 3-6-9 gate | the three-level reading of a tick: the 3 (Hit), the 6 (class bit), the 9 (trit) | 2.2 | TMC |
| 3-6-9 Readout Law | part j is half-turned exactly when w_j ⊕ α·[carrier]; its flip-set planes then read the mirror | 5.9 | here |
| 9-check | the check that every plane is a Hit in its own orbit: still planes at j = 2, moving planes keep j ⊕ c | 5.9, 7.3 | here |
| admissible | a tick at which every plane of a roster Hits | 3.1 | TMC |
| amplitude estimation | the quantum algorithm estimating a marked fraction (Brassard, Høyer, Mosca, Tapp 2002) | 8.9 | std |
| amplitude state | a normalized vector prepared by state preparation (swap sign, still state, class sign) | 8.3 | here |
| Auxiliary Control | the control that picks which of an engine's two ticks is read (X or X + L/2; on qubits, X on the top qubit) | 5.6 | TMC |
| base offsets, X(0) | the offsets and first joint tick of the all-zero build | 4.4 | TMC |
| bit ledger | n parts hold n − 1 written bits and one free bit | 5.3 | here (the count is the Nested study's bit conservation) |
| carrier | a part with v2(T) = v2(L); the carriers switch between the two ticks | 5.1 | TMC |
| carrier-taker, co-carrier, time shifter, silent store | the five functions of a block added to a host | 6.2 | TMC (CQBlocks) |
| centered trit u | the 9 written as −1, 0, +1 (u = 0 is still) | 2.2 | TMC (Capstone Turn) |
| certified part | a roster with exactly two admissible ticks | 3.4 | TMC |
| class bit c | on a Hit, c = 1 when 6 divides s (the 6) | 2.2 | TMC |
| class word, trit word, orbit word | the class bits, trits or orbit letters of a part's planes at one tick, in roster order | 1, 3.5 | TMC (trit and orbit words: here) |
| combination lock | turning the dials of several planes so they Hit together | 2.1 | TMC |
| configuration | parts placed at offsets | 4.1 | TMC |
| coupling law | two two-state parts give 2 joint ticks at exactly two offsets, b − a and b − a + g/2 mod g, and none at any other | 4.3 | TMC (part 1) |
| CQClock, CQB | parts coupled at working offsets; CQClocks coupled the same way (Chilzer Quantum Block) | 6.1 | TMC (CQBlocks) |
| data sheet | a part's planes, period, ticks, flip set and words | 3.5 | TMC |
| dial | a plane's starting position | 2.1 | TMC |
| direct addressing | (1) reading any tick with one modular power; (2) writing a part by moving only itself, by h_i | 2.1, 5.2 | TMC |
| extra paired bit | each factor 2 of F in a network of linked hosts | 6.5 | TMC (Nested study, part 2) |
| field | a function on the ticks of one turn, put on a qubit register as phases (Hit, class, still, trit) | 8.3 | here (Hit and class fields: Phase 6) |
| first carrier c0 | the first carrier in coupling order; never written; its state is the free bit | 5.1 | TMC |
| flip set | the planes of a part with v2(m) = v2(T), mirrored at the half-turn of the part | 3.3 | TMC |
| free bit α | the first carrier's state relative to the all-zero build | 5.6 | TMC (the formula: here) |
| full reptend | a prime whose repetend in base b has the maximal length p − 1 | 2.1 | std |
| gadget | a gate built from a core engine and a host: target = w ⊕ f(controls) (Clockworks calls it a Gizmo) | 6.4 | TMC (Nested study) |
| half-circle law | a little CSE's anchor tick is an affine sum of fixed steps; its label wrap is the threshold τ ≥ L/2 | 6.4 | TMC (Nested study) |
| half-turn | advancing a plane by half its period; r → p − r (Midy) | 2.3 | TMC name for a classical fact |
| Hadamard ladder | the Hadamard-test values of the Hit, class, still and trit fields (plane 17: 1 / 0.625 / 1 / 0.8125) | 8.4 | here |
| Hadamard test | the one-ancilla circuit measuring Re⟨U⟩ | 8.4 | std |
| Hit | a tick at which 3 divides the reading s = p + r (the 3) | 2.2 | TMC |
| hold digits | the digits 0, 3, 6, 9, which never change whether a tick Hits | 2.4 | TMC (Capstone Turn) |
| host | an engine that a block is added to; H5, H96 and H7x are the reference hosts | 5.5, 6.2 | TMC |
| joined clock K′ | K′ = p·(s/3) mod 6, holding the 6 and the 9 together | 2.2 | TMC (Capstone Turn) |
| joint tick | a tick at which every part of a configuration is admissible | 4.1 | TMC |
| leak | the rate at which a sentinel reads 1 | 9.4 | TMC (QPU Doctor) |
| lock | any two-state roster or engine (a part, an engine, a CQB) | 4.3 | TMC |
| mirror | the reading half a turn later, s → 3p − s | 2.3 | TMC |
| moving plane, still plane | a plane in orbit A or B (its trit follows its class bit); a plane in orbit S (trit 2) | 2.2 | here |
| nesting tree | a tree of little CSEs with parts at the leaves | 6.3 | TMC (Nested study) |
| node | the node research's name for a certified roster; every node is a part | 3.4 | TMC |
| odd weight | the total probability of the odd outcomes of a spectral readout (its lowest bit) | 8.4 | here (Phase 6 called it the odd-frequency weight, and the leak on hardware) |
| offset | where a part is placed in a configuration | 4.1 | TMC |
| orbit, orbit letters A, S, B | the three pairs of K′ values exchanged by the half-turn: {0, 1}, {2, 5}, {3, 4} | 2.2 | here |
| parity readout δ, R | δ: one plane's even-minus-odd Hit count; R: the sum over a build's planes (also called the class-number readout) | 2.6, 5.10 | TMC |
| Part 3-6-9 Sheet Law | at a part's second tick, flip-set planes read the mirror and the orbit word is unchanged | 3.5 | here |
| part | a certified roster used as a building piece | 3 | TMC |
| phase polynomial | a diagonal unitary written as phases on parities of qubit subsets | 9.1 | std |
| pinned | a part that is not a carrier; it keeps its state at both ticks | 5.1 | TMC |
| plane | one prime's repetend read as a clock: r(t) = b^(t + d) mod p | 2.1 | TMC |
| reading s | s = p + r | 2.1 | TMC |
| register plane | a plane whose period is 2^n, so one turn fills n qubits | 2.7, 8.2 | here (Phase 6 used the Fermat planes 17, 257, 65,537) |
| relative state r_j | a part's state XOR the first carrier's, for carriers | 5.2 | TMC (Nested study) |
| roster | a list of planes ticking together | 3.1 | TMC |
| sector k | ⌊c·r/p⌋ in the family multiplier law | 2.8 | TMC (Capstone Turn) |
| selection rule | an outcome that a symmetry forbids exactly (odd outcomes of the Hit and still fields) | 8.4 | std |
| sentinel | a qubit that gets H, waits, gets H and is measured, as a witness of its own error | 9.4 | TMC (QPU Doctor) |
| silent plane | a plane with no Hits | 2.7 | TMC (Capstone Turn) |
| state s_i | which of its two ticks a part is at (0 or 1) | 4.1 | TMC |
| still point | a Hit with j = 2 (u = 0, s ≡ 6p mod 9); the half-turn leaves its trit unchanged | 2.5 | TMC (Capstone Turn) |
| swap sign | the centered trit u used as an amplitude sign | 8.6 | TMC (Capstone Turn) |
| time-carrying part | a written part with Δ_i ≠ 0; its bit moves the tick | 5.5 | TMC |
| trit j | on a Hit, j = p·(s/3) mod 3 (the 9) | 2.2 | TMC (Capstone Turn) |
| two output channels | the state channel (every bit) and the time channel (the time-carrying parts' bits) | 5.5 | TMC (part 2) |
| written part | a part with a write bit (every part except the first carrier) | 5.2 | TMC |

## Names that differ between the works

| this manual | elsewhere |
|---|---|
| H5, H96 | C5, C96 (Rotational Relationship Lab, part 2) |
| engine | construct (part 2) |
| class bit c = [6 divides s] | the Capstone Turn's 6-level is s mod 2, which on a Hit is 1 − c |
| odd weight | odd-frequency weight; on hardware, the leak |
| gadget | Gizmo (Chilzer Clockworks Studio™) |
| parity readout | class-number readout (part 2, CQBlocks) |
| the Nested study's Theorem 2 (locality) | not the same as Theorem 2 of the node research (no tick is alone) |
