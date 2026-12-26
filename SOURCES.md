# Sources: where every result in the manual comes from

Companion to [MANUAL.md](MANUAL.md). The manual gathers results from Thomas Michael Chilzer Jr.'s published work into
one place, and adds a few new ones. This file says, for every chapter, what comes from where, what is classical
mathematics or physics, and what is new here. Each DOI below is a concept DOI, which always resolves to the latest
version of its record.

## The author's published work used here

| work | DOI | repository | what the manual takes from it |
|---|---|---|---|
| Full-reptend node constraints (the node research) | [10.5281/zenodo.24639104](https://doi.org/10.5281/zenodo.24639104) | [full-reptend-node-constraints](https://github.com/tchilzer2/full-reptend-node-constraints) | planes, Hits, class bits, rosters; **Theorem 2**; the certified nodes (the 11- and 14-plane parts) |
| Rotational Relationship Lab, part 1 (Phases 1–4) | [10.5281/zenodo.24737534](https://doi.org/10.5281/zenodo.24737534) | [rotational-relationship-lab](https://github.com/tchilzer2/rotational-relationship-lab) | dials and the combination lock; the dial-average law; why the gate uses 3; Theorem 2 for any base, dials and directions; the (7, 19) pair and the dial triples; E18 (δ and class numbers, found and checked); the **coupling law**; direct addressing of planes |
| Rotational Relationship Lab, part 2 (Phases 5–6) | [10.5281/zenodo.24791734](https://doi.org/10.5281/zenodo.24791734) | [rotational-relationship-lab-2](https://github.com/tchilzer2/rotational-relationship-lab-2) | Phase 5: the 51-part catalog, the **CSE** with direct addressing, the identity write matrix, the **affine tick law**, the **two output channels**, Auxiliary Control isolation, Gray coding, shaping, the parity readout, amplitude estimation of locks (E35). Phase 6: the register bridge, the Hit and class fields, the selection rule, the class number read by a measurement, the Auxiliary Control as one X gate, the convolution law, the **2-adic, low-bit and local-witness laws**, and the IBM hardware runs and rules |
| Rotational Relationship Lab, part 3: the Chilzer QPU Doctor™ | [10.5281/zenodo.24847073](https://doi.org/10.5281/zenodo.24847073) | [rotational-relationship-lab-3](https://github.com/tchilzer2/rotational-relationship-lab-3) | the sentinel split, flag and strong lines, statuses, the drift law, the two-check rule |
| CQBlocks | [10.5281/zenodo.24908937](https://doi.org/10.5281/zenodo.24908937) | on Zenodo and at quantum.chilzer.com/blocks | Part → CQClock → CQB; **flattening** (an engine is a part); the **five-function rule**; hosts H5, H96 and H7x; amplitude estimation reads only the time channel |
| Nested CSE study, part 1: engines made of CSE bits | [10.5281/zenodo.25096176](https://doi.org/10.5281/zenodo.25096176) | [nested-cse-study-engines-made-of-cse-bits](https://github.com/tchilzer2/nested-cse-study-engines-made-of-cse-bits) | proofs of the Pairwise Rule, the Two-State Theorem (two states or none), the **Write Lemma**, the Decomposition Lemma, the Locality Theorem and the Bit Conservation Theorem, with Ore's theorem (the generalized CRT) stated there; nesting trees; **gadgets**, the half-circle law, the step structure and the toybox |
| Nested CSE study, part 2: linked engines | [10.5281/zenodo.25168078](https://doi.org/10.5281/zenodo.25168078) | [nested-cse-study-part-2-linked-engines](https://github.com/tchilzer2/nested-cse-study-part-2-linked-engines) | linked hosts, F and the **extra paired bits**; AND3 and AND4 made in the readout; its ERRATA |
| Chilzer Clockworks Studio™ | [10.5281/zenodo.25214175](https://doi.org/10.5281/zenodo.25214175) | at quantum.chilzer.com/clockworks | the circuit forms: the phase polynomial in Gray order, the relabelled inverse QFT, the Gizmo target form; the IBM runner adapted in `circuits/run_on_ibm.py` |
| The Capstone Turn (κ) | [10.5281/zenodo.25583196](https://doi.org/10.5281/zenodo.25583196) | [capstone-turn](https://github.com/tchilzer2/capstone-turn) | **the 9-level** (its LAWS.md, by row): 2 (3-6-9 roles), 3 (digit-sum reading), 4 (hold digits), 6 (joined clock K′), 7 (why-9 ladder), 8 (Balance Law, which proves E18), 10 (half-turn sign bit), 12 (family multipliers), 13 (swap-sign readout), 14 and 15 (block laws), 16 (silent primes) |

**What is the author's.** Thomas Michael Chilzer Jr. originated:
- the planes, Hits, class bits and dials, and the combination lock;
- the 3-6-9 gate;
- Theorem 2;
- the Chilzer State Engine, its goal and its Auxiliary Control;
- the names Part, CQClock and CQB;
- the nested CSE ("a CSE of little CSEs") and linked engines;
- the direction of every study listed above.

The formal statements, proofs, code and checks in those works were made with Claude (Anthropic) as AI contributor,
as each work's credits say.

## Classical and borrowed results

| result | source | where used |
|---|---|---|
| the half-turn r → p − r (halves of a repetend sum to 9s) | Midy's theorem (E. Midy, 1836) | 2.3, everywhere |
| casting out nines | classical | 2.4 |
| the generalized Chinese remainder theorem | O. Ore, "The general Chinese remainder theorem", Amer. Math. Monthly 59 (1952) 365–370 | 3.1, 4.1, 5.4 |
| class numbers and character sums over an arithmetic progression | Dirichlet's class number formula; Pólya's Fourier expansion and Gauss sums (in the Capstone Balance Law) | 2.6, 8.4 |
| class numbers by reduced binary quadratic forms | Gauss; any number theory text | `csekit.nt.class_number` |
| the Miller–Rabin test and Pollard's rho method | standard | `csekit.nt` |
| Gray codes | F. Gray (patent, 1953) | 5.7, 9.1 |
| the Walsh–Hadamard transform and phase polynomials for diagonal circuits | standard | 9.1 |
| the quantum Fourier transform | standard (Coppersmith 1994; Shor 1994) | 8, 9 |
| the semiclassical QFT (the lowest frequency bit read by one H on the top qubit) | R. B. Griffiths and C.-S. Niu, Phys. Rev. Lett. 76 (1996) 3228 | 8.4 |
| the Hadamard test | standard | 8.4 |
| quantum amplitude estimation | G. Brassard, P. Høyer, M. Mosca and A. Tapp, "Quantum amplitude amplification and estimation", Contemporary Mathematics 305 (2002) 53–74 | 8.9 |
| algebraic normal form (Möbius transform) and Toffoli gates | standard | 8.10 |

## New in this manual

These results are proved in [PROOFS.md](PROOFS.md), and `python -m csekit.check` checks each of them. Following the
author's rule, they are credited to **Thomas Michael Chilzer Jr., with Claude (Anthropic) as AI contributor**,
because they are laws of his engine and his gate. Most of them are elementary consequences of the results above.
Two rows are standard facts that the manual applies to its fields; they are marked **standard** and credited to
their sources.

| result | manual | proof | kind |
|---|---|---|---|
| Full-reptend closed forms for H and S | 2.6 | P1 | elementary counting |
| Part 3-6-9 Sheet Law (and the parts the 9 cannot read) | 3.5 | P2 | consequence of Theorem 2 and the 3-6-9 roles |
| 3-6-9 Readout Law | 5.9 | P3 | consequence of the Write Lemma, the Two-State Theorem and P2 |
| Orbit invariance, the 9-check, the trit word as a function of class and orbit words | 5.9, 7.3 | P4 | consequence of P3 |
| Parity invariance under every direct write of every build | 5.10 | P5 | elementary; explains the measured Phase 5 and CQBlocks results |
| The free bit from the data sheets | 5.6 | P6 | elementary |
| The lowest readout bit is the top qubit in the X basis; P_H(0) = 1 − odd weight | 8.4 | P7 | **standard** (the semiclassical QFT, Griffiths and Niu 1996; the Hadamard test), applied here to the fields |
| The still-field and trit-field rows of the field table, the trit field's mirror symmetry, the Hadamard ladder's 9-rungs | 8.4, 8.5 | P7 | elementary |
| Skipped chains: the half-turn decides which Gray-code chains are empty | 9.1 | P8 | **standard** Walsh–Hadamard symmetry, applied here to the half-turn |
| The 3-6-9 gate in every build of certified parts | 6.6 | P9 | consequence of P2 and the Nested study's Decomposition Lemma |
| The still field of plane 17 as a second known-answer block | 9.4 | P7, Claim 5 | exact values; **not yet run on hardware** |

**Searched and not found stated elsewhere:** none of these was searched for in the literature for this manual. They are
stated about the author's own constructions (planes, the 3-6-9 gate, the CSE), where earlier statements are not
expected, but elementary facts of this kind may exist in other words.

## The code

`csekit` was written for this manual. Its `plane`, `part` and `engine` modules reimplement the CSE toolkit of
the Rotational Relationship Lab, part 2 (`lab/core.py`, `lab/parts.py`, `lab/engine.py`, `lab/cse.py`, `lab/qfields.py`,
`lab/qcompile.py`). That code was released under the MIT License, and copies obtained from that release keep that
license. `csekit/check.py` compares this implementation with the lab's results (the catalog record, the hosts and the
engine laws). `data/parts.json` is the catalog of part 2 (`results/E31_parts.json`, sha256 `997c6ae8…`), with the
record of each part's ticks, class words and flip set. `circuits/run_on_ibm.py` is adapted from the Clockworks runner.

## Related work not used here

CSE Applied ([10.5281/zenodo.25067203](https://doi.org/10.5281/zenodo.25067203),
[cse-applied](https://github.com/tchilzer2/cse-applied)) takes the CSE to problems other people already have,
starting with qubit health on IBM hardware. Its results are experiments, so they are not part of this manual.
