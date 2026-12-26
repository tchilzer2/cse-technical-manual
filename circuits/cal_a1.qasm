OPENQASM 2.0;
include "qelib1.inc";
// Chilzer State Engine(TM) User's Technical Manual, circuit set: plane 17 at dial 0, the 3-6-9 gate on 4 qubits
// Tick t = basis state |t>, tick bit j = q[j]; the Auxiliary Control is X on the top qubit q[3]
// This circuit: readout calibration of the ancilla q[4], prepared 1
// Made 2026-12-26 by csekit 1.0.0; exact answer in expected.json (computed by simulation of this very text)
// Chilzer State Engine: Thomas Michael Chilzer Jr.; manual and code: Claude (Anthropic), AI contributor
qreg q[5];
creg c[1];
x q[4];
measure q[4] -> c[0];
