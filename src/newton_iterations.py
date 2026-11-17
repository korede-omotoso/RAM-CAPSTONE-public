import torch

# only works with diodes
def slove(non_linear_components, lib_of_node, G, b, X):
    tolerence = 1e-6 
    max_iter = 100



    X = X.clone()
    G_it = G.clone()
    b_it = b.clone()


    #could add an index to make ground in X
    for it in range(max_iter):
        for comp in non_linear_components:
            i = comp.node1 - 1              
            j = comp.node2 - 1
            
        
            Vi = X[i]
            Vj = X[j] if j >= 0 else 0.0
            comp.V_guess = Vi - Vj  
            

            comp.calc_Ieq(comp.calc_gd(comp.V_guess), comp.V_guess, comp.calc_Id(comp.V_guess)) 

            
            G_it[i, i] += comp.gd
            b_it[i]    -= comp.Ieq
            if j >= 0:
                G_it[j, j] += comp.gd
                b_it[j]    += comp.Ieq
                G_it[i, j] -= comp.gd
                G_it[j, i] -= comp.gd

        try:
            X_new = torch.linalg.solve(G_it, b_it)
        except RuntimeError:
            raise RuntimeError("did not converge")
        
        if (X_new - X).abs().max().item() < tolerence:
            return X_new, True
        X = X_new
    
        for comp in non_linear_components:
            i = comp.node1 - 1              
            j = comp.node2 - 1          

            G_it[i, i] -= comp.gd
            b_it[i]    += comp.Ieq
            if j >= 0:
                G_it[j, j] -= comp.gd
                b_it[j]    -= comp.Ieq
                G_it[i, j] += comp.gd
                G_it[j, i] += comp.gd



    return X, False



