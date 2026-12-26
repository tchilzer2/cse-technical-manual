OPENQASM 2.0;
include "qelib1.inc";
// Chilzer State Engine(TM) User's Technical Manual, circuit set: plane 17 at dial 0, the 3-6-9 gate on 4 qubits
// Tick t = basis state |t>, tick bit j = q[j]; the Auxiliary Control is X on the top qubit q[3]
// This circuit: the still state (1 on still Hits), then the QFT (Qiskit StatePreparation and QFTGate, in u3 + cx)
// Made 2026-12-26 by csekit 1.0.0; exact answer in expected.json (computed by simulation of this very text)
// Chilzer State Engine: Thomas Michael Chilzer Jr.; manual and code: Claude (Anthropic), AI contributor
qreg q[4];
creg c[4];
u3(pi,0,0) q[2];
u3(0,0,-3*pi/4) q[3];
cx q[3],q[2];
u3(0,0,-pi/4) q[2];
cx q[3],q[2];
u3(pi/2,pi/4,-3*pi/4) q[2];
u3(0,0,pi/8) q[3];
cx q[3],q[1];
u3(0,0,-pi/8) q[1];
cx q[3],q[1];
u3(0,0,pi/8) q[1];
cx q[2],q[1];
u3(0,0,-pi/4) q[1];
cx q[2],q[1];
u3(pi/2,pi/4,-3*pi/4) q[1];
u3(0,0,pi/8) q[2];
u3(0,0,pi/16) q[3];
cx q[3],q[0];
u3(0,0,-pi/16) q[0];
cx q[3],q[0];
u3(0,0,pi/16) q[0];
cx q[2],q[0];
u3(0,0,-pi/8) q[0];
cx q[2],q[0];
u3(0,0,pi/8) q[0];
cx q[1],q[0];
u3(0,0,-pi/4) q[0];
cx q[1],q[0];
u3(pi/2,0,-3*pi/4) q[0];
cx q[0],q[3];
cx q[1],q[2];
cx q[2],q[1];
cx q[1],q[2];
cx q[3],q[0];
cx q[0],q[3];
measure q[0] -> c[0];
measure q[1] -> c[1];
measure q[2] -> c[2];
measure q[3] -> c[3];