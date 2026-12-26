"""Recipe R1 (MANUAL.md 10): read a plane at the 3-6-9 gate."""
import _path  # noqa: F401
from csekit.plane import Plane, full_reptend_counts, gate

LETTER = {"01": "A", "25": "S", "34": "B"}
p = 17
pl = Plane(p)
print(f"plane {p}: period m = {pl.m}")
print(" t   r   s  digit  3    c  j   u  K'  orbit")
for t in range(pl.m):
    s = pl.s(t)
    g = gate(p, s)
    row = f"{t:2d} {pl.r(t):3d} {s:3d} {pl.digit(t):5d}"
    if g["hit"]:
        row += f"  Hit  {g['c']}  {g['j']}  {g['u']:+d}  {g['K']}   {LETTER[g['orbit']]}{'  still' if g['still'] else ''}"
    print(row)
c = pl.counts()
print("counts over one turn:", c)
print("closed forms (full reptend):", full_reptend_counts(p))
