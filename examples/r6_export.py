"""Recipe R6 (MANUAL.md 10): export a register plane's 3-6-9 circuit set with its exact answers."""
import _path  # noqa: F401
import json
import sys
import tempfile
from pathlib import Path

from csekit.export import plane_set

p = int(sys.argv[1]) if len(sys.argv) > 1 else 17
dial = int(sys.argv[2]) if len(sys.argv) > 2 else 3
out = Path(tempfile.mkdtemp(prefix=f"cse_plane{p}_"))
files = plane_set(p, dial, out)
exp = json.loads(files["expected.json"])
print(f"wrote {len(files)} files for plane {p} at dial {dial} to {out}")
print("derived readings:", json.dumps(exp["derived"], indent=1))
