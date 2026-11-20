import numpy as np

def make_matrix_from_linked_list(llist):
    """
    Build a matrix from a LinkedList containing elements with:
    (nodei, nodej, value)

    Returns:
        matrix (list of lists)
    """

    # 1. Traverse list and find max node index
    max_node = 0
    current = llist.head
    while current:
        max_node = max(max_node, int(current.nodei), int(current.nodej))
        current = current.next

    # Matrix size = (max_node + 1) x (max_node + 1)
    n = max_node + 1
    matrix = [[0.0 for _ in range(n)] for _ in range(n)]

    # 2. Fill matrix using linked list entries
    current = llist.head
    while current:
        i = int(current.nodei)
        j = int(current.nodej)
        value = float(current.value)

        # Stamp element into matrix
        matrix[i][j] += value
        matrix[j][i] += value   # symmetric for R, G, C, L

        current = current.next

    return matrix

def make_matrix(rows, cols, fill=0):
    """Create a rows x cols matrix filled with 'fill'."""
    return [[fill for _ in range(cols)] for _ in range(rows)]


def solve_dae(G, C, b, x=None):
    """
    Solve the differential-algebraic system:

        G @ x + C @ x_prime = b

    for x and x_prime without inverting a singular C matrix.
    """
    G = np.asarray(G, dtype=float)
    C = np.asarray(C, dtype=float)
    b = np.asarray(b, dtype=float).reshape(-1)

    if G.shape[0] != G.shape[1]:
        raise ValueError("G must be square")
    if G.shape != C.shape:
        raise ValueError("G and C must have the same shape")
    if G.shape[0] != b.size:
        raise ValueError("b length must match the matrix dimension")

    n = G.shape[0]
    x = np.zeros(n, dtype=float) if x is None else np.asarray(x, dtype=float).reshape(-1)
    if x.size != n:
        raise ValueError("x length must match the matrix dimension")

    dynamic_nodes = [i for i in range(n) if not np.allclose(C[i, :], 0.0)]
    algebraic_nodes = [i for i in range(n) if i not in dynamic_nodes]

    x_solution = x.copy()
    x_prime = np.zeros(n, dtype=float)

    if algebraic_nodes:
        G_aa = G[np.ix_(algebraic_nodes, algebraic_nodes)]
        G_ad = G[np.ix_(algebraic_nodes, dynamic_nodes)]
        rhs_a = b[algebraic_nodes] - (G_ad @ x_solution[dynamic_nodes])

        try:
            x_a = np.linalg.solve(G_aa, rhs_a)
        except np.linalg.LinAlgError as exc:
            raise ValueError("Singular algebraic subsystem; check the netlist connectivity.") from exc

        x_solution[algebraic_nodes] = x_a

    if dynamic_nodes:
        G_da = G[np.ix_(dynamic_nodes, algebraic_nodes)]
        G_dd = G[np.ix_(dynamic_nodes, dynamic_nodes)]
        C_dd = C[np.ix_(dynamic_nodes, dynamic_nodes)]
        rhs_d = b[dynamic_nodes] - G_da @ x_solution[algebraic_nodes] - G_dd @ x_solution[dynamic_nodes]

        try:
            x_prime[dynamic_nodes] = np.linalg.solve(C_dd, rhs_d)
        except np.linalg.LinAlgError as exc:
            raise ValueError("Singular dynamic subsystem; check capacitor connectivity.") from exc

    return x_solution, x_prime


def add_string(old_val, new_val):
    if old_val == "" or old_val is None:
        return new_val
    else:
        return old_val + new_val 

def stamp_memoryless(G_t, linked_list):
    """
    Apply memoryless stamping using a linked list.

    Each node contains:
        name, nodei, nodej, value

    Returns:
        Updated G_t matrix.
    """

    curr = linked_list.head

    #print("From stamp_memoryless G_T is ")
    #print(G_t)

    while curr is not None:

        node_i = int(curr.nodei)
        node_j = int(curr.nodej)
        val = float(curr.value)

        if node_j is not None and str(node_j).strip() != "":
            node_j = int(node_j)
        else:
            node_j = 0

        #print("node_i and node_j")
        #print(node_i)
        #print(node_j)

        if node_i > 0 and node_j > 0:

            G_t[node_i - 1][node_i - 1] += val
            G_t[node_i - 1][node_j - 1] -= val
            G_t[node_j - 1][node_i - 1] -= val
            G_t[node_j - 1][node_j - 1] += val

        elif node_i > 0 and node_j == 0:

            G_t[node_i - 1][ node_i - 1] += val

        curr = curr.next

    return G_t

def stamp_memory(C_t, linked_list):
    """
    Apply memoryless stamping using a linked list.

    Each node contains:
        name, nodei, nodej, value

    Returns:
        Updated C_t matrix.
    """

    curr = linked_list.head

    # print("From stamp_memoryless C_t is ")
    # print(C_t)

    while curr is not None:

        node_i = int(curr.nodei)
        node_j = int(curr.nodej)
        val = float(curr.value)

        if node_j is not None and str(node_j).strip() != "":
            node_j = int(node_j)
        else:
            node_j = 0

        # print("node_i and node_j")
        # print(node_i)
        # print(node_j)

        if node_i > 0 and node_j > 0:

            C_t[node_i - 1][node_i - 1] += val
            C_t[node_i - 1][node_j - 1] -= val
            C_t[node_j - 1][node_i - 1] -= val
            C_t[node_j - 1][node_j - 1] += val

        elif node_i > 0 and node_j == 0:

            C_t[node_i - 1][node_i - 1] += val

        curr = curr.next

    return C_t

def stamp_source(B_t, linked_list):

    curr = linked_list.head

    print("From stamp_memoryless B_t is ")
    print(B_t)

    while curr is not None:
    
        node_i = int(curr.nodei)
        node_j = int(curr.nodej)
        val = float(curr.value)

        if node_j is not None and str(node_j).strip() != "":
            node_j = int(node_j)
        else:
            node_j = 0

        print("node_i and node_j")
        print(node_i)
        print(node_j)

        if node_i > 0 and node_j > 0:

            B_t[node_i - 1][0] += val
            B_t[node_j - 1][0] -= val

        elif node_i > 0 and node_j == 0:

            B_t[node_i - 1][0] += val

        curr = curr.next

    return B_t

def stamp_inductor(G_t, C_t, x_t, linked_list):
    """
    Apply inductor stamping using a linked list.

    Each node contains:
        name, nodei, nodej, value

    Returns:
        Updated G_t and C_t matrices.
    """
    # Add one row and one column filled with zeros
    

    curr = linked_list.head

    while curr is not None:
        G_t = np.pad(G_t, ((0, 1), (0, 1)), mode='constant')
        C_t = np.pad(C_t, ((0, 1), (0, 1)), mode='constant')
        node_i = int(curr.nodei)
        node_j = int(curr.nodej)
        val = float(curr.value)

        if node_j is not None and str(node_j).strip() != "":
            node_j = int(node_j)
        else:
            node_j = 0
        N_index = len(G_t) #- 1  # New index for the inductor

        if node_i > 0 and node_j > 0:

            G_t[node_i - 1][N_index - 1] += 1
            G_t[node_j - 1][N_index - 1] -= 1
            G_t[N_index - 1][node_i - 1] += 1
            G_t[N_index - 1][node_j - 1] -= 1

            C_t[N_index - 1][N_index - 1] += val
   

        elif node_i > 0 and node_j == 0:

            G_t[node_i - 1][N_index - 1] += 1
            G_t[N_index - 1][node_i - 1] -= 1

            C_t[N_index - 1][N_index - 1] += val

        curr = curr.next
    # TODO: update the unknown voltage and current matrix
    return G_t, C_t

# voltage source stamp 

def stamp_voltage_source(G_t, C_t, B_t, x_t, linked_list):
    """
    Apply voltage source stamping using a linked list.

    Each node contains:
        name, nodei, nodej, value

    Returns:
        Updated G_t, C_t, and B_t matrices.
    """
    missing_rows = len(G_t) - len(B_t)
    if missing_rows > 0:
        B_t = np.pad(B_t, ((0, missing_rows), (0, 0)), mode='constant')
    missing_x_rows = len(G_t) - len(x_t)
    if missing_x_rows > 0:
        x_t = np.pad(x_t, ((0, missing_x_rows), (0, 0)), mode='constant')

    curr = linked_list.head

    while curr is not None:
        G_t = np.pad(G_t, ((0, 1), (0, 1)), mode='constant')
        C_t = np.pad(C_t, ((0, 1), (0, 1)), mode='constant')
        B_t = np.pad(B_t, ((0, 1), (0, 0)), mode='constant')
        x_t = np.pad(x_t, ((0, 1), (0, 0)), mode='constant')
        node_i = int(curr.nodei)
        node_j = int(curr.nodej)
        val = float(curr.value)

        if node_j is not None and str(node_j).strip() != "":
            node_j = int(node_j)
        else:
            node_j = 0
        N_index = len(G_t) - 1  # New index for the voltage source

        if node_i > 0 and node_j > 0:

            G_t[node_i - 1][N_index] += 1
            G_t[node_j - 1][N_index] -= 1
            G_t[N_index][node_i - 1] += 1
            G_t[N_index][node_j - 1] -= 1

            B_t[N_index][0] += val

        elif node_i > 0 and node_j == 0:

            G_t[node_i - 1][N_index] += 1
            G_t[N_index][node_i - 1] -= 1

            B_t[N_index][0] += val

        curr = curr.next

    return G_t, B_t, x_t

def stamp_voltage_controlled_voltage_source(G_t, C_t, B_t, x_t, linked_list):
    """
    Apply voltage-controlled voltage source (VCVS) stamping using a linked list.

    Each node contains:
        output positive/negative nodes, control positive/negative nodes, gain
    """
    missing_rows = len(G_t) - len(B_t)
    if missing_rows > 0:
        B_t = np.pad(B_t, ((0, missing_rows), (0, 0)), mode='constant')
    missing_x_rows = len(G_t) - len(x_t)
    if missing_x_rows > 0:
        x_t = np.pad(x_t, ((0, missing_x_rows), (0, 0)), mode='constant')
    missing_c_rows = len(G_t) - len(C_t)
    if missing_c_rows > 0:
        C_t = np.pad(C_t, ((0, missing_c_rows), (0, missing_c_rows)), mode='constant')

    curr = linked_list.head
    while curr is not None:
        nodek = int(curr.nodek)
        nodek_conj = int(curr.nodek_conj)
        nodej = int(curr.nodej)
        nodej_conj = int(curr.nodej_conj)
        val = float(curr.value)

        G_t = np.pad(G_t, ((0, 1), (0, 1)), mode='constant')
        C_t = np.pad(C_t, ((0, 1), (0, 1)), mode='constant')
        B_t = np.pad(B_t, ((0, 1), (0, 0)), mode='constant')
        x_t = np.pad(x_t, ((0, 1), (0, 0)), mode='constant')
        branch_index = len(G_t) - 1

        if nodek > 0:
            G_t[nodek - 1][branch_index] += 1
            G_t[branch_index][nodek - 1] += 1
        if nodek_conj > 0:
            G_t[nodek_conj - 1][branch_index] -= 1
            G_t[branch_index][nodek_conj - 1] -= 1
        if nodej_conj > 0:
            G_t[branch_index][nodej_conj - 1] -= val
        if nodej > 0:
            G_t[branch_index][nodej - 1] += val

        curr = curr.next

    return G_t, C_t, B_t, x_t

def voltage_controlled_current_source(G_t, C_t, B_t, x_t, linked_list):
    """
    Apply voltage-controlled current source (VCCS) stamping using a linked list.

    Each node contains:
        output positive/negative nodes, control positive/negative nodes, transconductance
    """
    missing_rows = len(G_t) - len(B_t)
    if missing_rows > 0:
        B_t = np.pad(B_t, ((0, missing_rows), (0, 0)), mode='constant')
    missing_x_rows = len(G_t) - len(x_t)
    if missing_x_rows > 0:
        x_t = np.pad(x_t, ((0, missing_x_rows), (0, 0)), mode='constant')
    missing_c_rows = len(G_t) - len(C_t)
    if missing_c_rows > 0:
        C_t = np.pad(C_t, ((0, missing_c_rows), (0, missing_c_rows)), mode='constant')

    curr = linked_list.head
    while curr is not None:
        nodek = int(curr.nodek)
        nodek_conj = int(curr.nodek_conj)
        nodej = int(curr.nodej)
        nodej_conj = int(curr.nodej_conj)
        val = float(curr.value)

        if nodek > 0 and nodej > 0:
            G_t[nodek - 1][nodej - 1] += val
            G_t[nodej - 1][nodek - 1] += val
        if nodek_conj > 0 and nodej > 0:
            G_t[nodek_conj - 1][nodej - 1] -= val
            G_t[nodej - 1][nodek_conj - 1] -= val
        if nodek > 0 and nodej_conj > 0:
            G_t[nodek - 1][nodej_conj - 1] -= val
            G_t[nodej_conj - 1][nodek - 1] -= val
        if nodek_conj > 0 and nodej_conj > 0:
            G_t[nodek_conj - 1][nodej_conj - 1] += val
            G_t[nodej_conj - 1][nodek_conj - 1] += val

        curr = curr.next
    return G_t, C_t, B_t, x_t
