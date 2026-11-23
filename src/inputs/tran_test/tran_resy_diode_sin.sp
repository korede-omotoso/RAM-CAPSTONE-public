* Diode Transient Simulation
* Pulse source drives a diode through a resistor
* Shows turn-on, steady state, and reverse recovery

V1 in 0 SIN(0 5 1k)
R1 in n1 1k
D1 n1 n2 DMOD
R1 n2 0 1k

.model DMOD D(IS=1e-14 N=1.0)

.tran 1u 5m
.end


