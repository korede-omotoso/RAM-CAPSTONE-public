* Diode Transient Simulation
* Pulse source drives a diode through a resistor
* Shows turn-on, steady state, and reverse recovery

V1 in 0 PULSE(0 5 0 1n 1n 500u 1m)
R1 in out 1k
D1 out 0 DMOD

.model DMOD D(IS=1e-14 N=1.0)

.tran 1u 1m
.end