* ============================================================
* File:    Circuit_P67.sp
* Source:  Circuit_P67.asc (LTspice schematic)
* Notes:   RC + coupled inductors, AC analysis
*          The fo is 5.03 kHz
* ============================================================

* --- AC source ---
* V1 has "AC 1" for AC analysis (DC value left at 0)
V1 in 0 DC 0 AC 1 0 

* --- Series resistor R1 (1k) ---
R1 in n1 1k

* --- C1 (100n) from n1 to ground ---
C1 n1 0 100n

* --- Coupled inductors L1 and L2 (10m each, Rser=1m) ---
* L1 is vertical (M270) between n1 and n2
L1 n1 n2 10m 

* L2 is horizontal (M180) between n2 and n3
L2 n2 n3 10m 

* --- C2 (100n) from n2 to ground ---
C2 n2 0 100n

* --- R2 (1k) from n3 to ground ---
R2 n3 0 1k
 
* --- Ground reference for the output node ---
* (node 0 already exists; this comment documents the flag)
* FLAG 352 288 0  ->  node n2 / bottom of L2 network tied to 0

* --- Analysis ---
.ac dec 200 10 100k

.end