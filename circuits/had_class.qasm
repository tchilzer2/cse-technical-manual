OPENQASM 2.0;
include "qelib1.inc";
// Chilzer State Engine(TM) User's Technical Manual, circuit set: plane 17 at dial 0, the 3-6-9 gate on 4 qubits
// Tick t = basis state |t>, tick bit j = q[j]; the Auxiliary Control is X on the top qubit q[3]
// This circuit: Hadamard test of the Auxiliary Control on the class field (the 6)
// Made 2026-12-26 by csekit 1.0.0; exact answer in expected.json (computed by simulation of this very text)
// Chilzer State Engine: Thomas Michael Chilzer Jr.; manual and code: Claude (Anthropic), AI contributor
// qubits 0..3: tick register; q[4]: Hadamard-test ancilla
qreg q[5];
creg c[1];
h q[0];
h q[1];
h q[2];
h q[3];
u1(0.39269908169872414) q[3];
cx q[0],q[3];
u1(-0.39269908169872414) q[3];
cx q[1],q[3];
u1(-0.39269908169872414) q[3];
cx q[0],q[3];
u1(0.39269908169872414) q[3];
cx q[2],q[3];
u1(-0.39269908169872414) q[3];
cx q[0],q[3];
u1(-1.1780972450961724) q[3];
cx q[1],q[3];
u1(-1.1780972450961724) q[3];
cx q[0],q[3];
u1(-0.39269908169872414) q[3];
cx q[2],q[3];
u1(-0.39269908169872414) q[2];
cx q[0],q[2];
u1(0.39269908169872414) q[2];
cx q[1],q[2];
u1(0.39269908169872414) q[2];
cx q[0],q[2];
u1(-0.39269908169872414) q[2];
cx q[1],q[2];
u1(-1.1780972450961724) q[1];
cx q[0],q[1];
u1(-0.39269908169872414) q[1];
cx q[0],q[1];
u1(-0.39269908169872414) q[0];
h q[4];
cx q[4],q[3];
h q[4];
measure q[4] -> c[0];
