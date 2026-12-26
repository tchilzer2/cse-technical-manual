"""Recipe R3 (MANUAL.md 10): build an engine (host H5), write a word, predict everything, check it."""
import _path  # noqa: F401
from csekit.engine import HOSTS, Engine
from csekit.part import part_by_name

e = Engine([part_by_name(n) for n in HOSTS["H5"]])
print(f"L = {e.L}, X(0) = {e.X0}, carriers {[e.parts[i].name for i in e.carriers]}")
print("written parts:", [e.parts[i].name for i in e.written])
print("time-carrying parts:", {e.parts[i].name: e.delta[i] for i in e.time_parts})


def gray(level: int) -> int:
    return level ^ (level >> 1)


level = 13
g = gray(level)
w = tuple((g >> k) & 1 for k in range(len(e.written)))
for a in (0, 1):
    pr = e.predict(w, a)
    print(f"\nlevel {level} -> Gray {g:04b} -> w = {w}, Auxiliary Control a = {a}")
    print("  ticks", pr["ticks"], "read tick", pr["tick"], "states", pr["states"], "free bit", pr["alpha"])
    print("  class words", [x["c"] for x in pr["words"]])
    print("  trit words ", [x["j"] for x in pr["words"]])
    assert e.build(w) == list(pr["ticks"])
    assert e.readings_by_law(w, pr["alpha"]) == e.readings_direct(w, a)
    assert e.nine_check(w, a)
print("\nchecks passed: rebuild, 3-6-9 Readout Law, 9-check")
