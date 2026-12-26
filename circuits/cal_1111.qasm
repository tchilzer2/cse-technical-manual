OPENQASM 2.0;
include "qelib1.inc";
// Chilzer State Engine(TM) User's Technical Manual, circuit set: plane 17 at dial 0, the 3-6-9 gate on 4 qubits
// Tick t = basis state |t>, tick bit j = q[j]; the Auxiliary Control is X on the top qubit q[3]
// This circuit: readout calibration of the tick register, prepared 1111
// Made 2026-12-26 by csekit 1.0.0; exact answer in expected.json (computed by simulation of this very text)
// Chilzer State Engine: Thomas Michael Chilzer Jr.; manual and code: Claude (Anthropic), AI contributor
qreg q[5];
creg c[4];
x q[0];
x q[1];
x q[2];
x q[3];
measure q[0] -> c[0];
measure q[1] -> c[1];
measure q[2] -> c[2];
measure q[3] -> c[3];
