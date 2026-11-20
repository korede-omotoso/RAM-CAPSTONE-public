import numpy as np

def solve_unknown(G, C, b, x):
    """
    Solve:

        G @ x + C @ x_prime = b

    for x_prime.

    Handles singular C matrices by separating
    algebraic and dynamic variables.
    """

    G = np.asarray(G, dtype=float)
    C = np.asarray(C, dtype=float)
    b = np.asarray(b, dtype=float).flatten()
    x = np.asarray(x, dtype=float).flatten()

    n = len(x)

    # Find variables that have a derivative term
    dynamic_nodes = []

    for i in range(n):
        if not np.allclose(C[i, :], 0):
            dynamic_nodes.append(i)

    # Variables without derivative terms
    algebraic_nodes = [
        i for i in range(n)
        if i not in dynamic_nodes
    ]

    # ------------------------------------------------
    # Solve algebraic equations
    # ------------------------------------------------

    if algebraic_nodes:

        G_aa = G[np.ix_(algebraic_nodes, algebraic_nodes)]

        G_ad = G[np.ix_(algebraic_nodes, dynamic_nodes)]

        b_a = b[algebraic_nodes]

        x_d = x[dynamic_nodes]

        # G_aa @ x_a + G_ad @ x_d = b_a
        rhs = b_a - G_ad @ x_d

        x_a = np.linalg.solve(G_aa, rhs)

        # Put algebraic values back into x
        x[algebraic_nodes] = x_a

    # ------------------------------------------------
    # Solve dynamic equations
    # ------------------------------------------------

    if dynamic_nodes:

        C_dd = C[np.ix_(dynamic_nodes, dynamic_nodes)]

        G_da = G[np.ix_(dynamic_nodes, algebraic_nodes)]

        G_dd = G[np.ix_(dynamic_nodes, dynamic_nodes)]

        b_d = b[dynamic_nodes]

        x_a = x[algebraic_nodes]
        x_d = x[dynamic_nodes]

        rhs = (
            b_d
            - G_da @ x_a
            - G_dd @ x_d
        )

        x_prime_d = np.linalg.solve(C_dd, rhs)

    else:
        x_prime_d = np.array([])

    # ------------------------------------------------
    # Construct complete x_prime
    # ------------------------------------------------

    x_prime = np.zeros(n)

    if dynamic_nodes:
        x_prime[dynamic_nodes] = x_prime_d

    return x, x_prime