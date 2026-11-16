import torch

# only works with 
def newton_slove(non_linear_components, lib_of_node, G, b, X):
    tolerence = 1e-6 
    max_iter = 100



    X = X.clone()
    for it in range(max_iter):
        G_it = G.clone()
        b_it = b.clone()

        for comp in non_linear_components:
            i = comp.node1 - 1              
            j = comp.node2 - 1

            if it == 0:
                Vd = comp.V_guess           
            else:
                Vi = X[i] if i >= 0 else 0.0
                Vj = X[j] if j >= 0 else 0.0
                Vd = Vi - Vj

            comp.V_guess = Vd              

            gd  = comp.calc_gd(Vd)
            Id  = comp.calc_Id(Vd)
            Ieq = comp.calc_Ieq(gd, Vd, Id) 

            if i >= 0:
                G_it[i, i] += gd
                b_it[i]    -= Ieq
            if j >= 0:
                G_it[j, j] += gd
                b_it[j]    += Ieq
            if i >= 0 and j >= 0:
                G_it[i, j] -= gd
                G_it[j, i] -= gd

        try:
            X_new = torch.linalg.solve(G_it, b_it)
        except RuntimeError:
            return X, False

        if (X_new - X).abs().max().item() < tolerence:
            return X_new, True
        X = X_new

    return X, False