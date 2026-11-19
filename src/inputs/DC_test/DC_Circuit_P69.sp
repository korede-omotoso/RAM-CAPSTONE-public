* ============================================================
* File:    Circuit_P67.sp
* Notes:   having space infront of anyting will make that line
*          be skipped 
* ============================================================
 


V1 n2 0 DC 1
R1 n1 0 1k
C1 n1 0 100n
L1 n1 n2 10m 
L2 n3 0 10m 
C2 n2 n3 100n
R2 n3 0 1k
.dc V1 0 10 1

.end