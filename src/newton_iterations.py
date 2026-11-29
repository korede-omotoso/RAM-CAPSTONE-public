import torch
from Stamp import STAMPS 

# only works with diodes
def solve(non_linear_components, G, b, X):
    tolerence = 1e-6 
    max_iter = 100

    X_new = X.clone()

 


    #could add an index to make ground in X
    for it in range(max_iter):
        for comp in non_linear_components:
            Vi = X[comp.node1]
            Vj = X[comp.node2] 
            comp.V_guess = Vi - Vj  
            

            comp.calc_values(comp.V_guess)
            stamp = STAMPS.get(comp.name[0])
            stamp(comp,G,b)
            

        try:
            X_new[1:] = torch.linalg.solve(G[1:,1:], b[1:])
        except torch._C._LinAlgError:
            X_new[1:] = torch.linalg.lstsq(G[1:, 1:], b[1:].unsqueeze(-1)).solution.squeeze(-1)
        except RuntimeError:
            return X, False

        for comp in non_linear_components:
            stamp = STAMPS.get("-"+comp.name[0])
            stamp(comp,G,b)
        
        if (X_new - X).abs().max().item() < tolerence:
            return X_new, True
        X = X_new
    

 


    return X, False



