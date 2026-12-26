"""Recipe R4 (MANUAL.md 10): add a block to a host; the five-function rule names its role before the build."""
import _path  # noqa: F401
from csekit.engine import HOSTS, Engine, five_function
from csekit.part import part_by_name

for host in ("H5", "H96", "H7x"):
    parts = [part_by_name(n) for n in HOSTS[host]]
    L_host = Engine(parts).L
    for name in ("pair_7_19", "7core_7", "17extended"):
        b = part_by_name(name)
        rule = five_function(b.T, L_host)
        e = Engine(parts + [b])
        i = len(parts)
        role = ("carrier-taker" if e.c0 == i else
                ("co-carrier, moves time" if e.delta[i] else "co-carrier, silent") if i in e.carriers else
                ("time shifter" if e.delta[i] else "silent store"))
        print(f"{host:4s} + {name:11s}: rule says {rule:24s} built engine says {role}")
        assert rule == role
