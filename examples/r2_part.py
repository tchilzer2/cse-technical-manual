"""Recipe R2 (MANUAL.md 10): certify a part and read its 3-6-9 sheet."""
import _path  # noqa: F401
from csekit.part import Part

x = Part("triple", [(17, 0), (19, 0), (97, 12)])
print("certify:", x.certify())
sh = x.sheet()
for k in ("T", "v2_T", "ticks", "flip_set", "class_words", "trit_words", "K_words", "orbits", "still"):
    print(f"{k:12s}", sh[k])
flip_orbits = [sh["orbits"][i] for i in sh["flip_set"]]
if all(o == "S" for o in flip_orbits):
    print("every flip-set plane is still: read this part through its class bits")
