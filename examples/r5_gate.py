"""Recipe R5 (MANUAL.md 10): put a gate on qubits as target = w XOR f(inputs), and check every row."""
import _path  # noqa: F401
from csekit.circuits import anf, reversible_qasm, simulate

maj3 = [int(bin(k).count("1") >= 2) for k in range(8)]  # row index = input bits, bit i = input i
print("MAJ3 algebraic normal form (monomial bit masks):", anf(maj3))
n = 3
for k in range(2 ** (n + 1)):
    dist = simulate(reversible_qasm(maj3, setting=k))["dist"]
    x, w = k & 7, k >> 3
    out = x | ((w ^ maj3[x]) << n)
    assert abs(dist[out] - 1) < 1e-12
print("all 16 known-answer rows read target = w XOR MAJ3(inputs)")
print(reversible_qasm(maj3, setting=None, comment="MAJ3, superposed inputs"))
