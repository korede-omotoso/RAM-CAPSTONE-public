import torch

# only works with diodes
def solve(non_linear_components, G, b, X):
    tolerence = 1e-6 
    max_iter = 100

    X_new = X.clone()

 


    #could add an index to make ground in X
    for it in range(max_iter):
        for comp in non_linear_components:
            i = comp.node1               
            j = comp.node2 
            
        
            Vi = X[i]
            Vj = X[j] 
            comp.V_guess = Vi - Vj  
            

            comp.calc_values(comp.V_guess)

            
            G[i, i] += comp.gd
            b[i]    -= comp.Ieq
            G[j, j] += comp.gd
            b[j]    += comp.Ieq
            G[i, j] -= comp.gd
            G[j, i] -= comp.gd

        try:
            X_new[1:] = torch.linalg.solve(G[1:,1:], b[1:])
        except RuntimeError:
            return X, False
           
        
        if (X_new - X).abs().max().item() < tolerence:
            return X_new, True
        X = X_new
    
        for comp in non_linear_components:
            i = comp.node1              
            j = comp.node2           

            G[i, i] -= comp.gd
            b[i]    += comp.Ieq
            
            G[j, j] -= comp.gd
            b[j]    -= comp.Ieq
            G[i, j] += comp.gd
            G[j, i] += comp.gd



    return X, False



