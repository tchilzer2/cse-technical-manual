# The plane-17 3-6-9 circuit set

Chilzer State Engine™ User's Technical Manual, chapter 9. Every file here is OpenQASM 2.0 and has an **exact answer**
in [`expected.json`](expected.json), computed before any run by simulating the very text of the file.

**What the circuits hold.** Plane 17 at dial 0, one turn (m = 16 ticks) on 4 qubits:
- tick t is the basis state |t⟩, and tick bit j is q[j];
- the **Auxiliary Control** is one X gate on the top qubit q[3]: |t⟩ → |t + 8 mod 16⟩, the half-turn;
- the Hadamard-test circuits add the ancilla q[4].

Plane 17 has 6 Hits, 2 of them still points, and δ = 2 (MANUAL.md 2.6; DATASHEET.md D1).

| files | what it is (manual section) | measured | exact answer |
|---|---|---|---|
| `spec_hit.qasm` | spectral readout of the Hit field, the 3 (8.3) | 4 bits | P(0) = 1/16; all odd outcomes 0 |
| `spec_class.qasm` | the class field, the 6 | 4 bits | odd weight 0.375 |
| `spec_still.qasm` | the still field, the 9's fixed point | 4 bits | P(0) = 9/16; all odd outcomes 0 |
| `spec_trit.qasm` | the trit field, the 9's reflection | 4 bits | odd weight 0.1875 |
| `spec_*_x.qasm` | the same with the Auxiliary Control | 4 bits | the same spectra (a shift changes no P(k)) |
| `had_hit.qasm` … `had_trit.qasm` | Hadamard test of the Auxiliary Control on each field (8.4) | 1 bit (the ancilla) | P(0) = 1, 0.625, 1, 0.8125: the Hadamard ladder |
| `qft_swap.qasm` | swap-sign state (moving Hits carry u = ±1), then the QFT (8.6) | 4 bits | lowest bit 1 with certainty |
| `qft_class_amp.qasm` | class-sign state ((−1)^c on Hits), then the QFT | 4 bits | lowest bit 1 with certainty |
| `qft_still_amp.qasm` | still state (1 on still Hits), then the QFT | 4 bits | lowest bit 0 with certainty |
| `cal_0000.qasm`, `cal_1111.qasm`, `cal_a0.qasm`, `cal_a1.qasm` | readout calibration | 4 or 1 bits | the prepared bits |

**Reading a result.** Keys in `expected.json` are in Qiskit's bit order: c[0] is the rightmost character. Measured
bit c[j] is frequency bit j, and the inverse QFT's swaps are done by relabelling, so no SWAP gates are used.
- The **odd weight** is the probability that the rightmost bit is 1.
- **Hit count**: H = 8(1 − √P_hit(0)).
- **Still count**: S = 8(1 − √P_still(0)).
- **Moving count**: H − S = (32/3)(1 − √P_trit(0)).
- **Class number**: |δ| = 8√P_hit(8).

On plane 17 these give 6, 2, 4 and 2 (MANUAL.md 8.4).

## Composer route

Open any `.qasm` file in IBM Quantum Composer, or any tool that reads OpenQASM 2.0, and run it. Compare the histogram
with the file's `probs` in `expected.json`. Composer shows bit strings in the same order (c[0] rightmost).

## Script route

`run_on_ibm.py` is adapted from the Chilzer Clockworks Studio™ runner (DOI 10.5281/zenodo.25214175). It needs
`qiskit`, `qiskit-aer` and, for a real chip, `qiskit-ibm-runtime` (see `requirements.txt` at the top of the
repository).

```
python run_on_ibm.py local                 # every circuit on Qiskit's simulator; PASS or FAIL for each
python run_on_ibm.py plan  [backend]       # compile for a chip on one layout: gate counts, time estimate; submits nothing
python run_on_ibm.py run   [backend] [shots] [--yes]
                                           # one Sampler job after you confirm; saves record_<backend>_<job>.json
python run_on_ibm.py score <record.json>   # raw and readout-corrected scores, and the 3-6-9 readings
```

- **One layout.** Every circuit of the set runs on one physical layout, chosen for `spec_class.qasm`. The
  calibration circuits therefore measure the same qubits, and readout is corrected by the physical qubit each bit was
  measured on (MANUAL.md 9.4).
- **Your account only.** The script uses the IBM account saved on your computer (`QiskitRuntimeService.save_account`).
  It never asks for, sees or stores your key.
- **Cost.** 19 circuits × 4,000 shots take about 21 seconds of quantum time (MANUAL.md 9.3).
- **Pass marks on the simulator.**
  - Distributions: within total variation 0.02.
  - Counts and the class number: within 0.5.
  - Other readings: within 0.03.
  - A hardware run is scored, not passed or failed.

## Other planes

`python -m csekit.export` rebuilds this folder. In Python, `csekit.export.plane_set(p, dial, outdir)` writes the same
set for another register plane that has both still and moving Hits (MANUAL.md 9.2). Plane 257 is one example: 8 tick
qubits plus the ancilla. Plane 65,537 (16 qubits) takes about 13 minutes to build without the amplitude states
(`with_amplitude=False`). Copy `run_on_ibm.py` into the new folder to run it.

Sets for planes other than 17 are marked `simulation_only` in their `expected.json`. Their circuits are deeper than
today's hardware runs cleanly: the plane-257 field reached 298 CZ and was about 94% scrambled (MANUAL.md 9.4). The
runner sends such a set to a chip only with `--force`.

The plane-17 circuits passed every simulator check. The still-field and trit-field circuits are the 9's additions to
the set, and **they have not yet run on real hardware**.
