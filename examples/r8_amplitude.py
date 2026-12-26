"""Recipe R8 (MANUAL.md 10): amplitude estimation of a part's admissible ticks, with its exact answer."""
import _path  # noqa: F401
import numpy as np

from csekit.circuits import ae_distribution, ae_qasm, simulate, two_qubit_count
from csekit.part import part_by_name

x = part_by_name("pair_7_19")
n, m_eval = 5, 4
marked = [t for t in range(2 ** n) if t % x.T in x.ticks]
a = len(marked) / 2 ** n
text = ae_qasm(marked, n, m_eval, comment=f"{x.name}: marked ticks {marked}")
dist = simulate(text)["dist"]
exact = ae_distribution(a, 2 ** m_eval)
print(f"{x.name}: T = {x.T}, ticks {x.ticks}; marked {marked}; a = {a}")
print("two-qubit estimate before routing:", two_qubit_count(text))
print("total variation from the exact distribution:", 0.5 * float(np.abs(dist - exact).sum()))
