# src/SPICE.py
import newton_iterations as newton
from Stamp import STAMPS
import torch
import torch.nn as nn 
import torch.nn.functional as Func
import torch.optim as optim
from torch.utils.data import dataloader, TensorDataset
import string
from pathlib import Path
import csv
import math

# constants aren't used anymore
NUMBERS_ONLY = str.maketrans("","",string.ascii_letters)
LETTERS_ONLY = str.maketrans("", "", string.digits + ".+-")
MULTIPLIERS = {
    "G": 1e9,
    "M": 1e6,
    "k": 1000,
    "n": 1e-9,
    "m": 1e-3,
    "" : 1,

}




#  This function take a netlist and returns the matrices G, C, and b, 
#  a library of components of all
#  maybe a list of nodes not sure yet
def make_matrix(netlist,library_of_nodes, components_to_remember,non_linear_components):
   
    

    


    size = len(library_of_nodes)
    # GX + sCX = b
    
    G = torch.zeros((size,size))
    C = torch.zeros((size,size))
    b = torch.zeros(size)
    
    for comp in netlist:
        stamp = STAMPS.get(comp.name[0])
        stamp(comp,G,C,b,non_linear_components,library_of_nodes,components_to_remember)
        
    # the following code removes ground from all matrices to removes the need to check for node being GND
    #    G = G[1:,1:]
    #    C = C[1:,1:]
    #    b = b[1:]
    #    library_of_nodes.pop("0")



    matrices = [G,C,b]
    """
    I need a if check that if there is non-leaner components
    
    
    """
    
    # Needs to retun a dictioanry of the all the unknown variables
    
    return matrices, library_of_nodes,non_linear_components

def data_calculation(G, C, b, setup_parameters,lib_nodes,non_linear_components, results_file_name,components_to_remember,transient_comps): 
    """
    the way this works is you give the matracies, the operation mode, and the frequency
    it solves the X matrix and then writes the results to a csv that we eiter make the folder or update 
    and older file with the same name
    DC sets frequency to 0 and solves the X matrix and writes it to the csv
    AC intakes a variable set frequency and solves the X matrix and writes it to the csv
    Sweep intakes a list of 3 values [start, stop, step] and solves the X matrix for each frequency and writes it to the csv.

    """
    

    
 
    file_name = Path(__file__).parent / results_file_name # this is file_path_out
    write_header = not file_name.exists() or file_name.stat().st_size == 0


    is_newton = True if non_linear_components.__len__() > 0 else False

    if type(setup_parameters[0]) is str:
        analysis_type = setup_parameters[0]
    else:
        analysis_type = setup_parameters[1]
        transient_type = setup_parameters[0][0]
    match analysis_type:
        
         
         
        case ".ac": 
            graph_mode = setup_parameters[1] # only doing lin for now
            n_points = int(setup_parameters[2])
            f_start = setup_parameters[3]
            f_end = setup_parameters[4]

            G = G[1:,1:]
            C = C[1:,1:]
            b = b[1:]
            lib_nodes.pop("0")
           

            with open(file_name, "a", newline="") as f:
                
                
                writer = csv.writer(f)
                if write_header: # ensure that the header is only written once so you can revisit the file
                    header = ["frequency (Hz)"] + [f" {i} ({lib_nodes.get(i)[1]})" for i in lib_nodes]
                    writer.writerow(header)
                freqs = torch.linspace(f_start,f_end,n_points)
                omegas = 1.0j* 2*math.pi * freqs.to(torch.complex128)
                # Chnages them so allow complex numbers
                # G and b don't need this but might aswell to keep it consistent
                G = G.to(torch.complex128)
                C = C.to(torch.complex128)
                b = b.to(torch.complex128)

                A = G.unsqueeze(0) + C.unsqueeze(0) * omegas.view(-1,1,1)
                labels = list(lib_nodes.keys())   # ["0", "n2", "I_V1", "n1", "I_L1", "n3", "I_L2"]

                #print_matrix("C", C, row_labels=labels, col_labels=labels)
                #print_matrix("G", G, row_labels=labels, col_labels=labels)

                X = torch.linalg.solve(A,b.expand(n_points, -1).unsqueeze(-1)).squeeze(-1)
                rows = [[freq, *unknowns] for freq, unknowns in zip(freqs.tolist(), X.tolist())]
                writer.writerows(rows)
            return analysis_type
        case ".dc":
            source = components_to_remember.get(setup_parameters[1])
            S_start = setup_parameters[2]
            S_end = setup_parameters[3]
            S_step = setup_parameters[4]
            G = G[1:,1:]
            C = C[1:,1:]
            b = b[1:]
            lib_nodes.pop("0")


            if source.name[0] == "V":
                source_node = lib_nodes.get("I_" + source.name)[0] -1
            else:
                source_node = source.node2 -1
            

            with open(file_name, "a", newline="") as f:
                writer = csv.writer(f)
                if write_header: # ensure that the header is only written once so you can revisit the file
                    header = [f" {i} ({lib_nodes.get(i)[1]})" for i in lib_nodes]
                    writer.writerow(header)

                S_sweep = torch.arange(S_start, S_end + S_step / 2, S_step)
                n_points = S_sweep.numel()
                
                
                
                labels = list(lib_nodes.keys())   # ["0", "n2", "I_V1", "n1", "I_L1", "n3", "I_L2"]
 
                if(is_newton):
                    b[source_node] -= source.value
                    for S_val in S_sweep:

                        b[source_node] += S_val
                        X = torch.linalg.solve(G,b)
                        X, converged = newton.solve(non_linear_components,lib_nodes,G , b, X)
                        if converged:
                            
                            writer.writerows([X.tolist()])
                        else: 
                            writer.writerows([f"@ {source.name} = {S_val} ","did not converge"])
                        b[source_node] -= S_val
                else:
                    B = b.expand(n_points,-1).unsqueeze(-1).clone()
                    B[:,(source_node) ,0] = S_sweep                 
                    A = G.unsqueeze(0).expand(n_points,-1,-1)
                    X = torch.linalg.solve(A,B).squeeze(-1)
                    rows = [unknowns for unknowns in X.tolist()]
                    writer.writerows(rows)
            return analysis_type




        case ".tran":

            X_last = torch.zeros(len(lib_nodes))
            X = X_last.clone()
           
             
            
            if len(setup_parameters) == 4:
                T_start = setup_parameters[3]
            else:
                T_start = 0
            T_end = setup_parameters[2]
            T_step = setup_parameters[1]
            labels = list(lib_nodes.keys())
           
                    
            lib_nodes.pop("0") # removing gnd for the csv cols
            with open(file_name, "a", newline="") as f:
                writer = csv.writer(f)
                if write_header: # ensure that the header is only written once so you can revisit the file
                    header =  ["Time (s)"] + [f" {i} ({lib_nodes.get(i)[1]})" for i in lib_nodes]
                    writer.writerow(header)
                T_last = T_start 
                T_sweep = torch.arange(T_start,T_end + T_step/2, T_step)
                n_points = int(round((T_end - T_start)/T_step))
                #print(T_sweep)
                # force a dc analysis to start the transient

   
                for comp in transient_comps:
                    comp.eval(0)
                   
                    stamp = STAMPS.get(comp.name[0])
                    stamp(comp,G,C,b,non_linear_components,lib_nodes,components_to_remember)

                try: 
                    X_last[1:] = torch.linalg.solve(G[1:,1:],b[1:])
                except torch._C._LinAlgError:
                    X_last[1:] = torch.linalg.lstsq(G[1:, 1:], b[1:].unsqueeze(-1)).solution.squeeze(-1)
                X_last, dc_test = newton.solve(non_linear_components,G,b,X_last)
                if not dc_test:
                    writer.writerow([f" @ t = 0 the circuit did not converge"])
                else:
                    writer.writerow([T_last] + X_last[1:].tolist())                     
                for comp in transient_comps:

                    stamp = STAMPS.get("-"+comp.name[0])
                    stamp(comp,G,C,b,non_linear_components,lib_nodes,components_to_remember)
               
                if not T_sweep[0]:
                    T_sweep = T_sweep[1:]
                
                for T_val in T_sweep:
                    for comp in transient_comps:
                            comp.eval(T_val)
                            
                            stamp = STAMPS.get(comp.name[0])
                            stamp(comp,G,C,b,non_linear_components,lib_nodes,components_to_remember)
                    dt = T_val- T_last 
                    X, converged = newton.solve(non_linear_components,G+(C/dt),b+((C/dt)@X_last), X_last)
                    writer.writerow([T_val.item()] + X[1:].tolist())
                    T_last = T_val
                    for comp in transient_comps:
                            
                            stamp = STAMPS.get("-"+comp.name[0])
                            stamp(comp,G,C,b,non_linear_components,lib_nodes,components_to_remember)   
            return analysis_type

        case ".op":
            X = torch.zeros(len(lib_nodes))
            lib_nodes.pop("0")

            with open(file_name, "a", newline="") as f:
                writer = csv.writer(f)
                if write_header: 
                    header = ["Nodes", "Values", "Units"]
                    writer.writerow(header)
                try: 
                    X[1:] = torch.linalg.solve(G[1:,1:],b[1:])
                except torch._C._LinAlgError:
                    X[1:] = torch.linalg.lstsq(G[1:, 1:], b[1:].unsqueeze(-1)).solution.squeeze(-1)
                if is_newton:
                    X, converged = newton.solve(non_linear_components,G,b,X)
                    if not converged:
                        writer.writerow([f"@ {T_val} did not converge"])
                        return
                        
        

                X_list = X[1:].tolist()
                for name, index_type in lib_nodes.items():
                    row = [ name, X_list[index_type[0]-1], index_type[1]]
                    writer.writerow(row)
            return analysis_type
                    



            

            

        
        case _:
            print(f"This analysis type doesen't exist {analysis_type}")
            raise TypeError





# to print tensors

def print_matrix(name, M, row_labels=None, col_labels=None, fmt="{:.4g}"):
    """Pretty-print a 2D complex matrix (torch tensor or list)."""
    if hasattr(M, "tolist"):
        M = M.tolist()
    # Force real if all imag parts are zero, for cleaner display
    def cell(z):
        z = complex(z)
        if abs(z.imag) < 1e-15:
            return fmt.format(z.real)
        return f"{z.real:.3g}{z.imag:+.3g}j"

    n_rows = len(M)
    try:
        n_cols = len(M[0]) 
    except:
        n_cols = 0
    if row_labels is None:
        row_labels = [f"r{i}" for i in range(n_rows)]
    if col_labels is None:
        col_labels = [f"c{j}" for j in range(n_cols)]

    cells = [[cell(M[i][j]) for j in range(n_cols)] for i in range(n_rows)]
    # column widths
    widths = [max(len(str(col_labels[j])), max(len(cells[i][j]) for i in range(n_rows)))
              for j in range(n_cols)]
    row_w = max(len(str(r)) for r in row_labels)

    print(f"\n=== {name} ===")
    # header
    header = " " * (row_w + 2) + "  ".join(str(col_labels[j]).rjust(widths[j]) for j in range(n_cols))
    print(header)
    print(" " * (row_w + 2) + "  ".join("-" * widths[j] for j in range(n_cols)))
    for i in range(n_rows):
        line = f"{str(row_labels[i]).rjust(row_w)} | " + "  ".join(cells[i][j].rjust(widths[j]) for j in range(n_cols))
        print(line)
    print()





