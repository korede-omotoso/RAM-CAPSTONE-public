import numpy as np

from linked_list import LinkedList
from linked_list_ctrl import LinkedList_CTRL
from matrix_stamp import (
    make_matrix_from_linked_list,
    make_matrix,
    solve_dae,
    stamp_memoryless,
    stamp_memory,
    stamp_source,
    stamp_inductor,
    stamp_voltage_source,
    stamp_voltage_controlled_voltage_source,
)

filename = "Netlist_P00.txt"

with open(filename, "r") as f:
    lines = [line.strip() for line in f.readlines() if line.strip()]

parsed_rows = [line.split() for line in lines]

G_list = LinkedList()
C_list = LinkedList()
L_list = LinkedList()

##The linked list for current and voltage sources
Cur_Source_list = LinkedList()
Vol_Source_list = LinkedList()

#The depentent Node list for controled sources
VCVS_list = LinkedList_CTRL()
VCCS_list = LinkedList_CTRL()

newList_Res = []
newList_Cap = []
newList_Ind = []
newList_CurSource = []
newList_VolSource = []

newList_VCVS = []
newList_VCCS = []

for row in parsed_rows:
    name = row[0]

    if name.startswith("R"):
        value = 1 / float(row[3])
        G_list.append(name, row[1], row[2], value)
        newList_Res.append([name, row[1], row[2], value])

    elif name.startswith("C"):
        C_list.append(name, row[1], row[2], row[3])
        newList_Cap.append(row)

    elif name.startswith("L"):
        L_list.append(name, row[1], row[2], row[3])
        newList_Ind.append(row)

    elif name.startswith("I"):
        Cur_Source_list.append(name, row[1], row[2], row[3])
        newList_CurSource.append(row)

    elif name.startswith("VCVS"):
        VCVS_list.push_front(name, row[1], row[2], row[3], row[4], row[5])
        newList_VCVS.append(row)
    
    elif name.startswith("VCCS"):
        VCCS_list.push_front(name, row[1], row[2], row[3], row[4], row[5])
        newList_VCCS.append(row)

    elif name.startswith("V"):
        Vol_Source_list.append(name, row[1], row[2], row[3])
        newList_VolSource.append(row)

unique_nodes = set()

for row in parsed_rows:

    element = row[0].upper()

    # VCVS / VCCS
    if element.startswith(("E", "G", "VCVS", "VCCS")) and len(row) >= 5:

        out_p = int(row[1])
        out_n = int(row[2])
        ctrl_p = int(row[3])
        ctrl_n = int(row[4])
        # print(f"Element: {element}, out_p: {out_p}, out_n: {out_n}, ctrl_p: {ctrl_p}, ctrl_n: {ctrl_n}")

        for node in (out_p, out_n, ctrl_p, ctrl_n):
            if node != 0:
                unique_nodes.add(node)
    # R, C, L, I, V
    elif element.startswith(("R", "C", "L", "I", "V")) and len(row) >= 3:

        node_i = int(row[1])
        node_j = int(row[2])

        if node_i != 0:
            unique_nodes.add(node_i)

        if node_j != 0:
            unique_nodes.add(node_j)

print(sorted(unique_nodes))
# Convert to sorted list
unique_nodes = sorted(unique_nodes)

print("Unique nodes:", unique_nodes)

print("G elements:")
for r in newList_Res:
    print(r)
G_list.display()

print("\nC elements: C_list")
for r in newList_Cap:
    print(r)
C_list.display()

print("\nL elements:")
for r in newList_Ind:
    print(r)
L_list.display()

print("\nSource elements:")
for r in newList_CurSource:
    print(r)
Cur_Source_list.display()

print("\nVoltage Source elements:")
for r in newList_VolSource:
    print(r)
Vol_Source_list.display()

print("\nVCVS elements:")
for r in newList_VCVS:
    print(r)  
VCVS_list.display()

print("\nVCCS elements:")
for r in newList_VCCS:
    print(r)
VCCS_list.display()

# Based on the size of the unique node make a matrix
# ============================================
# Gx + sCx + F(x(t)) = b(t)
# ============================================
# G
G_Matrix = make_matrix(len(unique_nodes),len(unique_nodes))
print("The Memoryless G_matrix")
print(G_Matrix)
# ============================================
# C
C_Matrix = make_matrix(len(unique_nodes),len(unique_nodes))
print("The Memory C_matrix")
print(C_Matrix)
# ============================================
# F
F_Matrix = make_matrix(len(unique_nodes),len(unique_nodes))
print("The no_linear F_Matrix")
print(F_Matrix)
# ============================================
# (x(t))
x_Matrix = make_matrix(len(unique_nodes),1)
print("The the node voltage  X_Matrix")
print(x_Matrix)
# ============================================
# (b(t))
B_Matrix = make_matrix(len(unique_nodes),1)
print("The source  B_Matrix")
print(B_Matrix)
 
# Build matrices
G_matrix = stamp_memoryless(G_Matrix, G_list)
C_matrix = stamp_memory(C_Matrix, C_list)
B_matrix = stamp_source(B_Matrix, Cur_Source_list)
G_matrix, C_matrix = stamp_inductor(G_matrix, C_matrix, x_Matrix, L_list)
G_matrix, B_matrix, x_matrix = stamp_voltage_source(G_matrix, C_matrix, B_matrix, x_Matrix, Vol_Source_list)
G_matrix, C_matrix, B_matrix, x_matrix = stamp_voltage_controlled_voltage_source(G_matrix, C_matrix, B_matrix, x_matrix, VCVS_list)

print("G matrix:")
print(G_matrix)

print("C matrix:")
print(C_matrix)

print("B matrix:")
print(B_matrix)

print("x matrix:")
print(x_matrix)
# for row in G_matrix:
#     print(row)

G = np.array(G_matrix, dtype=float)
C = np.array(C_matrix, dtype=float)
b = np.array(B_matrix, dtype=float).flatten()

# The V_node for node voltage at each unique node, initialized to zero
# V_node = np.zeros(len(unique_nodes), dtype=float)
# print("Initial V_node:", V_node)
# x_solution, x_prime = solve_dae(G, C, b, V_node)

# # convert numpy arrays to plain Python lists
# x_solution = x_solution.tolist()
# x_prime = x_prime.tolist()

# print("x solution:")
# print(x_solution)
# print("x prime:")
# print(x_prime)

# expose lists for REPL use
G = G_list
C = C_list
L = L_list
