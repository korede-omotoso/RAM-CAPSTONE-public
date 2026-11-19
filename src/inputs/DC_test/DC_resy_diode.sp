* Diode Transient Simulation
* Pulse source drives a diode through a resistor
* Shows turn-on, steady state, and reverse recovery

V1 in 0 dc 1
R1 in out 1k
D1 out 0 DMOD

.model DMOD D(IS=1e-14 N=1.0)

.dc V1 1 5 1
.end
