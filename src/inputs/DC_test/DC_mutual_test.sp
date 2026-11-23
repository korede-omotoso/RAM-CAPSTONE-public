* DC analysis of a transformer (mutual inductor)
* Primary: L1 between node 1 and 0, driven by V1 through R1
* Secondary: L2 between node 2 and 0, loaded by R2

V1  1  0   DC 10
R1  1  3   1k
L1  3  0   1m
L2  2  0   4m
R2  2  0   1k
R3  2  3   1k
K1  L1 L2  0.95

.dc V1 10 20 1
.end