# Chilzer State Engine™ (CSE): User's Technical Manual and Data Sheet

### 3-6-9 edition · v1.0.1 · 2026-12-26

**Thomas Michael Chilzer Jr.**, with Claude (Anthropic) as AI contributor ·
**DOI** [10.5281/zenodo.25666619](https://doi.org/10.5281/zenodo.25666619) (all versions; v1.0.1:
[10.5281/zenodo.25668441](https://doi.org/10.5281/zenodo.25668441); v1.0.0:
[10.5281/zenodo.25666620](https://doi.org/10.5281/zenodo.25666620)) ·
**Code** [github.com/tchilzer2/cse-technical-manual](https://github.com/tchilzer2/cse-technical-manual)

This is the user's manual of the Chilzer State Engine: how everything works and why, from one prime's repeating
decimal to quantum circuits whose answers are known before they run. It is a manual, not a study. It contains no
predictions, tests or results. Every rule is proved, here or in a cited source, or computed exactly by the toolkit in
this repository, and one command recomputes them. A few statements report what earlier works found by search,
sampling or hardware runs. Each names its source.

| file | what it is |
|---|---|
| [MANUAL.md](MANUAL.md) | **the manual**: chapters 0–11, from notation to recipes and limits |
| [DATASHEET.md](DATASHEET.md) | **the data sheet**: every table of numbers (planes, register planes, spectra, the 51 parts and their 3-6-9 sheets, hosts, circuits) |
| [PROOFS.md](PROOFS.md) | proofs of every result new in this manual |
| [SOURCES.md](SOURCES.md) | where every result comes from: the earlier works, classical mathematics, and what is new |
| [GLOSSARY.md](GLOSSARY.md) | every term, with the project's own terms flagged |
| [`csekit/`](csekit) | the Python toolkit: planes, parts, engines, fields, circuits, the data sheet and the self-check |
| [`circuits/`](circuits) | the plane-17 3-6-9 circuit set (OpenQASM 2.0) with exact answers, and the IBM runner ([circuits/README.md](circuits/README.md)) |
| [`examples/`](examples) | the recipes of chapter 10, as scripts |
| [`data/parts.json`](data/parts.json) | the catalog of 51 certified parts |

## The engine in one paragraph

A **plane** is one prime's repeating decimal, read as a clock: r(t) = 10^(t + dial) mod p, with reading s = p + r.
The **3-6-9 gate** reads each tick at three levels:
- the 3 decides whether the tick counts (a **Hit**: 3 divides s);
- the 6 gives the class bit (6 divides s);
- the 9 gives the trit j = p·(s/3) mod 3, with one **still point** (j = 2) that the half-turn cannot move.

A **part** is a set of planes that Hit together on exactly two ticks, half a cycle apart. Theorem 2 says no tick is
alone: every admissible tick has a partner half a cycle away. A part is a set certified to have exactly that one
pair. Parts couple by a formula into an **engine**, which still has exactly two ticks. Writes set its n − 1 bits,
and the **Auxiliary Control** picks which of the two ticks is read. Everything the engine outputs follows from the
parts' data sheets, without search. On qubits the same structures give circuits with exact, known answers.

## What the 9 adds in this edition

The CSE was built on the 3 and the 6. This edition fits the 9 into every layer. Section 0.2 of the manual is a
one-table view of the 3, the 6 and the 9 at each layer:
- **planes:** the trit, the still point, the joined clock K′ and its three orbits A, S and B;
- **parts:** the Part 3-6-9 Sheet Law;
- **engines:** the 3-6-9 Readout Law, orbit invariance and the 9-check;
- **bigger builds:** every build of certified parts;
- **qubits:** the still and trit fields, a second selection rule, and two more rungs of the Hadamard ladder.

The 9 adds **no states and no bits**. What it adds is readings, checks that need no knowledge of the input, and
known answers on qubits.

## Check everything

```
pip install -r requirements.txt     # NumPy; Qiskit only for the amplitude-state circuits and hardware runs
python -m csekit.check              # every statement of the manual and the data sheet, about 20 s
python -m csekit.check --full       # larger samples, plus the circuit set on Qiskit's simulator
python -m csekit.datasheet          # rebuild DATASHEET.md
python -m csekit.export             # rebuild circuits/
python circuits/run_on_ibm.py local # run the circuit set on Qiskit's simulator
```

Each line of `csekit.check` names the manual section it checks. It exits 0 when every check passes.

## Credit

- **Thomas Michael Chilzer Jr.** (author): the Chilzer State Engine, its goal and its Auxiliary Control; the planes,
  Hits and dials; the 3-6-9 gate; Theorem 2; every earlier work this manual gathers; the direction for this manual.
- **Claude** (Anthropic, Claude Opus 5.5), AI contributor: wrote the manual, the data sheet, the proofs and
  `csekit`, and checked them, directed and reviewed by the author.

See [CONTRIBUTIONS.md](CONTRIBUTIONS.md) and [SOURCES.md](SOURCES.md). New results in this manual are laws of the
author's engine and gate, and are credited to him, with Claude as AI contributor.

Cite as: Chilzer, T. M., Jr. (2026). *Chilzer State Engine™ (CSE) User's Technical Manual and Data Sheet (3-6-9
edition)*, v1.0.1. Zenodo. https://doi.org/10.5281/zenodo.25666619 (see [CITATION.cff](CITATION.cff)).

## Licenses

- Documents, data and circuits: CC BY-NC 4.0 ([LICENSE-DOCS.md](LICENSE-DOCS.md)).
- Code: PolyForm Noncommercial 1.0.0 ([LICENSE.md](LICENSE.md)). Code reimplemented from the MIT-licensed release of
  the Rotational Relationship Lab, part 2 keeps that license for copies from that release.
- Both carry the author's Stewardship & Peace Clause ([STEWARDSHIP.md](STEWARDSHIP.md)).
- Commercial use requires a private written agreement with the author.

## Home and contact

The home of this work is the **Chilzer Quantum Labs™** at <https://quantum.chilzer.com>. Also: <https://chilzer.com> ·
GitHub <https://github.com/tchilzer2> · tchilzer2@gmail.com · Discord: lightsoldier1779 · community server
<https://discord.gg/TWa6tRzSux>.

## Trademarks

CHILZER Laboratories™ and the CHILZER Laboratories logo, Chilzer Labs™, Chilzer Quantum Labs™ and the Chilzer Quantum
Labs logo, Chilzer State Engine™, Chilzer Clockworks Studio™ and the Chilzer Clockworks Studio logo, Chilzer Quantum
State Clockworks™, Chilzer QPU Doctor™ and the Chilzer QPU Doctor logo, Chilzer AI™, Chilzer Autonomous Mobile
Intelligence™, CAMI³™, the CAMI Coin logo, Context Attention Management Integrations™, Chilzer Cycles™, Rotational
Relationship Lab™, Project White Hole™, LightSoldier7™ and the slogan Deciding Our Intent™ are trademarks of Thomas
Michael Chilzer Jr. The licenses do not grant any right to use these names; see [TRADEMARKS.md](TRADEMARKS.md).
