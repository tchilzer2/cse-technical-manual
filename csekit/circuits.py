"""Quantum circuits from the engine, written as OpenQASM 2.0 (qelib1.inc gates only), and a statevector simulator
that executes the emitted text gate by gate (manual chapters 8 and 9).

Gates emitted: x h z u1 cx cz ccx cu1 (and u3 in circuits exported through Qiskit). Ancillas start and end in |0>.

* spectral_qasm   H on the register, the field as a diagonal, [X on the top qubit: the Auxiliary Control],
                  inverse QFT, measure. The diagonal is a phase polynomial in Gray-code order (2^n - 2 cx and at most
                  2^n - 1 u1, no helper qubits), the construction Qiskit's DiagonalGate rests on; the inverse QFT's
                  swaps are replaced by relabelling, so each measure line names the qubit that holds the bit.
                  (Ported from Chilzer Clockworks Studio, lib/clockworks/qc/field-circuit.ts, DOI 10.5281/zenodo.25214175,
                  generalized from +-1 fields to any phase field.)
* hadamard_qasm   the Hadamard test of the Auxiliary Control: ancilla in |+>, the field state, controlled X on the top
                  qubit, H on the ancilla, measure the ancilla.
* ae_qasm         amplitude estimation of a lock's marked ticks (Brassard, Hoyer, Mosca, Tapp 2002), ported from
                  lab/qcompile.py of the Rotational Relationship Lab, part 2 (Toffoli ladders, Gray order).
* reversible_qasm a truth table f as the reversible target form target = w XOR f(inputs) (ANF synthesis).
* swap_sign_circuit  an amplitude field by Qiskit state preparation and the QFT (Capstone Turn, Law 13); optional.
"""
from __future__ import annotations

import math
import re

import numpy as np


def _fmt(x: float) -> str:
    return f"{x:.17g}"


class QasmBuilder:
    def __init__(self, nq: int):
        self.nq = nq
        self.ops: list[str] = []

    def g(self, s: str):
        self.ops.append(s)

    def x(self, a): self.g(f"x q[{a}];")
    def h(self, a): self.g(f"h q[{a}];")
    def z(self, a): self.g(f"z q[{a}];")
    def u1(self, lam, a): self.g(f"u1({_fmt(lam)}) q[{a}];")
    def cx(self, c, t): self.g(f"cx q[{c}],q[{t}];")
    def cz(self, a, b): self.g(f"cz q[{a}],q[{b}];")
    def ccx(self, a, b, t): self.g(f"ccx q[{a}],q[{b}],q[{t}];")
    def cu1(self, lam, a, b): self.g(f"cu1({_fmt(lam)}) q[{a}],q[{b}];")

    def _ladder(self, controls, anc):
        L = len(controls)
        if len(anc) < L - 2:
            raise ValueError(f"a {L}-control gate needs {L - 2} ancillas")
        out = [f"ccx q[{controls[0]}],q[{controls[1]}],q[{anc[0]}];"]
        for i in range(2, L - 1):
            out.append(f"ccx q[{controls[i]}],q[{anc[i - 2]}],q[{anc[i - 1]}];")
        return out

    def mcz(self, controls, anc):
        """Phase -1 on the state where every control is 1 (Toffoli ladder into clean ancillas, uncomputed)."""
        L = len(controls)
        if L == 1:
            return self.z(controls[0])
        if L == 2:
            return self.cz(controls[0], controls[1])
        lad = self._ladder(controls, anc)
        self.ops += lad
        self.cz(anc[L - 3], controls[L - 1])
        self.ops += lad[::-1]

    def mcx(self, controls, target, anc):
        L = len(controls)
        if L == 0:
            return self.x(target)
        if L == 1:
            return self.cx(controls[0], target)
        if L == 2:
            return self.ccx(controls[0], controls[1], target)
        lad = self._ladder(controls, anc)
        self.ops += lad
        self.ccx(anc[L - 3], controls[L - 1], target)
        self.ops += lad[::-1]

    def qasm(self, comment: str, measure: list[int]) -> str:
        head = ["OPENQASM 2.0;", 'include "qelib1.inc";', *[f"// {c}" for c in comment.splitlines()],
                f"qreg q[{self.nq}];", f"creg c[{len(measure)}];"]
        return "\n".join(head + self.ops + [f"measure q[{q}] -> c[{j}];" for j, q in enumerate(measure)]) + "\n"


# ---------------------------------------------------------------------------------------------- phase fields

def phase_polynomial(phi: np.ndarray) -> np.ndarray:
    """theta_S (S a non-empty bit mask) with exp(i phi(x)) = exp(i const) * prod_S exp(i theta_S parity(x & S)):
    theta_S = -(2/N) sum_x (-1)^parity(x & S) phi(x) (a Walsh-Hadamard transform of the phases)."""
    N = len(phi)
    w = np.array(phi, dtype=float)
    h = 1
    while h < N:  # fast Walsh-Hadamard transform
        for i in range(0, N, 2 * h):
            a, b = w[i:i + h].copy(), w[i + h:i + 2 * h].copy()
            w[i:i + h], w[i + h:i + 2 * h] = a + b, a - b
        h *= 2
    return -2 * w / N


def _wrap(a: float) -> float:
    t = a - 2 * math.pi * round(a / (2 * math.pi))
    return 0.0 if abs(t) < 1e-12 else t


def diagonal(c: QasmBuilder, reg: list[int], phases: np.ndarray):
    """The diagonal exp(i phases[x]) on the register, up to a global phase (Gray-code phase polynomial)."""
    n = len(reg)
    theta = phase_polynomial(phases)
    for t in range(n - 1, -1, -1):
        if not any(_wrap(theta[(1 << t) | g]) for g in range(1 << t)):
            continue  # no phase term ends on qubit t: its chain is the identity (a half-turn-invariant field skips the top qubit)

        def ph(S):
            a = _wrap(theta[S])
            if a:
                c.u1(a, reg[t])
        ph(1 << t)
        prev = 0
        for k in range(1, 1 << t):
            g = k ^ (k >> 1)
            c.cx(reg[(g ^ prev).bit_length() - 1], reg[t])
            ph((1 << t) | g)
            prev = g
        if prev:
            c.cx(reg[prev.bit_length() - 1], reg[t])


def inverse_qft(c: QasmBuilder, reg: list[int]) -> list[int]:
    """Inverse QFT without swaps. Returns out: frequency bit j is held by qubit out[j]."""
    m = len(reg)
    e = [reg[m - 1 - i] for i in range(m)]
    for j in range(m):
        for k in range(j):
            c.cu1(-math.pi / 2 ** (j - k), e[k], e[j])
        c.h(e[j])
    return e


def _n_of(f) -> int:
    n = int(round(math.log2(len(f))))
    if 2 ** n != len(f):
        raise ValueError("a register field needs a power-of-two period")
    return n


def spectral_qasm(f: np.ndarray, comment: str = "", aux: bool = False) -> str:
    """Spectral readout of the phase field f. aux=True applies the Auxiliary Control (X on the top qubit) first."""
    n = _n_of(f)
    c = QasmBuilder(n)
    reg = list(range(n))
    for q in reg:
        c.h(q)
    diagonal(c, reg, np.angle(f))
    if aux:
        c.x(n - 1)
    out = inverse_qft(c, reg)
    return c.qasm(comment + "\nqubits 0..n-1: tick register (tick bit j = q[j]); frequency bit j is read into c[j]",
                  out)


def hadamard_qasm(f: np.ndarray, comment: str = "") -> str:
    """Hadamard test of the Auxiliary Control on the phase field f; one measured bit (the ancilla)."""
    n = _n_of(f)
    c = QasmBuilder(n + 1)
    reg = list(range(n))
    for q in reg:
        c.h(q)
    diagonal(c, reg, np.angle(f))
    c.h(n)
    c.cx(n, n - 1)
    c.h(n)
    return c.qasm(comment + f"\nqubits 0..{n - 1}: tick register; q[{n}]: Hadamard-test ancilla", [n])


# ---------------------------------------------------------------------------------------------- amplitude estimation

def ae_qasm(marked: list[int], n_data: int, m_eval: int, comment: str = "") -> str:
    """Canonical amplitude estimation of the marked ticks among t in [0, 2^n_data): A = H^n, Q = -A S0 A^-1 S_chi,
    phase estimation with m_eval evaluation qubits. Measures the evaluation register (bit j = c[j])."""
    nd, me = n_data, m_eval
    data = list(range(nd))
    ev = list(range(nd, nd + me))
    anc = list(range(nd + me, nd + me + nd - 1))
    c = QasmBuilder(nd + me + nd - 1)

    def controlled_q(ctrl):
        prev = 0
        for t in sorted(marked, key=lambda x: x ^ (x >> 1)):
            want = (~t) & ((1 << nd) - 1)
            for b in range(nd):
                if (prev ^ want) >> b & 1:
                    c.x(data[b])
            prev = want
            c.mcz(data + [ctrl], anc)
        for b in range(nd):
            if prev >> b & 1:
                c.x(data[b])
        for q in data:
            c.h(q)
        for q in data:
            c.x(q)
        c.mcz(data + [ctrl], anc)
        for q in data:
            c.x(q)
        for q in data:
            c.h(q)
        c.z(ctrl)

    for q in data + ev:
        c.h(q)
    for j, e in enumerate(ev):
        for _ in range(2 ** j):
            controlled_q(e)
    out = inverse_qft(c, ev)
    return c.qasm(comment + f"\nqubits 0..{nd - 1}: tick register; {nd}..{nd + me - 1}: evaluation register; "
                  "the rest: ancillas", out)


def ae_distribution(a: float, M: int) -> np.ndarray:
    """The exact outcome distribution of canonical amplitude estimation with M = 2^m_eval for amplitude a."""
    theta = math.asin(math.sqrt(a)) / math.pi
    y = np.arange(M)

    def F(d):
        with np.errstate(divide="ignore", invalid="ignore"):
            s = np.sin(np.pi * d)
            return np.where(np.abs(s) < 1e-15, 1.0, (np.sin(M * np.pi * d) / (M * s)) ** 2)
    p = (F(y / M - theta) + F(y / M + theta)) / 2
    return p / p.sum()


# ---------------------------------------------------------------------------------------------- gates (target form)

def anf(table) -> list[int]:
    """Algebraic normal form: the monomials (bit masks of inputs) whose XOR is f (Moebius transform)."""
    a = list(table)
    n = int(round(math.log2(len(a))))
    for i in range(n):
        for x in range(len(a)):
            if x >> i & 1:
                a[x] ^= a[x ^ (1 << i)]
    return [x for x in range(len(a)) if a[x]]


def reversible_qasm(table, setting: int | None = None, comment: str = "") -> str:
    """target = w XOR f(inputs) for the truth table f (index = input bits, bit i = input i).
    Qubits: inputs 0..n-1, target n, ancillas after. setting=None: H on the inputs (each shot reads one row with
    its own f); setting=k: the known-answer circuit for input bits and target bit w given by k (bit n = w)."""
    n = int(round(math.log2(len(table))))
    mons = anf(table)
    deg = max((bin(x).count("1") for x in mons), default=0)
    c = QasmBuilder(n + 1 + max(0, deg - 2))
    anc = list(range(n + 1, c.nq))
    if setting is None:
        for q in range(n):
            c.h(q)
    else:
        for q in range(n + 1):
            if setting >> q & 1:
                c.x(q)
    for x in mons:
        c.mcx([i for i in range(n) if x >> i & 1], n, anc)
    return c.qasm(comment + f"\nqubits 0..{n - 1}: inputs; q[{n}]: target; the rest: ancillas", list(range(n + 1)))


# ---------------------------------------------------------------------------------------------- simulator

_H = np.array([[1, 1], [1, -1]]) / math.sqrt(2)
_SAFE = re.compile(r"^[0-9eE.+\-*/() pi]+$")


def _num(x: str) -> float:
    """A gate parameter: a number or a plain arithmetic expression in pi (nothing else is evaluated)."""
    x = x.strip()
    if not _SAFE.match(x):
        raise ValueError(f"unsupported gate parameter: {x}")
    return float(eval(x, {"__builtins__": {}}, {"pi": math.pi}))


def _u3(th, ph, lam):
    return np.array([[math.cos(th / 2), -np.exp(1j * lam) * math.sin(th / 2)],
                     [np.exp(1j * ph) * math.sin(th / 2), np.exp(1j * (ph + lam)) * math.cos(th / 2)]])


def simulate(text: str) -> dict:
    """Execute OpenQASM 2.0 text (x h z u1 u3 cx cz ccx cu1 measure; one qreg q, one creg c) on a statevector.
    Returns the final state, the distribution over the classical register (c[j] = bit j) and the gate counts."""
    nq = int(re.search(r"qreg q\[(\d+)\]", text).group(1))
    psi = np.zeros(2 ** nq, complex)
    psi[0] = 1
    idx = np.arange(2 ** nq, dtype=np.int64)
    bit = lambda q: (idx >> q) & 1
    meas: dict[int, int] = {}
    counts: dict[str, int] = {}

    def one(U, q):
        nonlocal psi
        s = psi.reshape(-1, 2, 2 ** q)
        psi = np.einsum("ij,ajb->aib", U, s).reshape(-1)

    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith(("//", "OPENQASM", "include", "qreg", "creg", "barrier")):
            continue
        op = line.split()[0].split("(")[0]
        qs = [int(x) for x in re.findall(r"q\[(\d+)\]", line)]
        if op == "measure":
            meas[int(re.search(r"c\[(\d+)\]", line).group(1))] = qs[0]
            continue
        counts[op] = counts.get(op, 0) + 1
        args = re.search(r"\(([^)]*)\)", line)
        par = [_num(x) for x in args.group(1).split(",")] if args else []
        if op == "h":
            one(_H, qs[0])
        elif op == "x":
            psi = psi[idx ^ (1 << qs[0])]
        elif op == "z":
            psi = psi * (1 - 2 * bit(qs[0]))
        elif op == "u1":
            psi = psi * np.where(bit(qs[0]), np.exp(1j * par[0]), 1)
        elif op in ("u3", "u"):
            one(_u3(*par), qs[0])
        elif op == "cx":
            psi = psi[idx ^ (bit(qs[0]) << qs[1])]
        elif op == "cz":
            psi = psi * (1 - 2 * (bit(qs[0]) & bit(qs[1])))
        elif op == "ccx":
            psi = psi[idx ^ ((bit(qs[0]) & bit(qs[1])) << qs[2])]
        elif op == "cu1":
            psi = psi * np.where(bit(qs[0]) & bit(qs[1]), np.exp(1j * par[0]), 1)
        else:
            raise ValueError(f"gate not supported by the simulator: {line}")
    probs = np.abs(psi) ** 2
    y = np.zeros(len(idx), np.int64)
    for j, q in meas.items():
        y |= bit(q) << j
    dist = np.bincount(y, weights=probs, minlength=2 ** len(meas))
    return dict(state=psi, dist=dist, counts=counts, nq=nq)


def two_qubit_count(text: str) -> int:
    """Two-qubit gates before routing: cx and cz count 1, cu1 2, ccx 6 (the Clockworks estimate)."""
    cost = {"cx": 1, "cz": 1, "cu1": 2, "ccx": 6}
    return sum(cost.get(l.strip().split()[0].split("(")[0], 0) for l in text.splitlines()
               if l.strip() and not l.startswith("//"))


# ---------------------------------------------------------------------------------------------- Qiskit route (optional)

def swap_sign_circuit(psi: np.ndarray, measure: bool = True):
    """Capstone Turn, Law 13: StatePreparation of a real amplitude field psi, then the QFT, then measure.
    Requires qiskit. Returns the circuit; the outcome's lowest bit is the half-turn sign (0 for +1, 1 for -1)."""
    from qiskit import QuantumCircuit
    from qiskit.circuit.library import QFTGate, StatePreparation
    n = _n_of(psi)
    qc = QuantumCircuit(n, n if measure else 0)
    qc.append(StatePreparation(psi / np.linalg.norm(psi)), range(n))
    qc.append(QFTGate(n), range(n))
    if measure:
        qc.measure(range(n), range(n))
    return qc


def to_qasm2(qc) -> str:
    """Export a Qiskit circuit as OpenQASM 2.0 in the u3 + cx basis (requires qiskit)."""
    from qiskit import qasm2, transpile
    return qasm2.dumps(transpile(qc, basis_gates=["u3", "cx"], optimization_level=1, seed_transpiler=7))
