# src/SPICE.py

import linkedlist
import components
from .Stamp import STAMPS
import torch
import string
import csv
import Read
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
def make_matrix(file_name):
   
    # I later want to change this so it reads folders at a time and not files

    netlist,library_of_nodes,setup_parameters, components_to_remember = Read.reading_file(file_name)
    # this opens the file and makes the linked list
    components_to_remember = {}
    size = len(library_of_nodes)
    # GX + sCX = b
    G = torch.tensor.zeros((size,size))
    C = torch.tensor.zeros((size,size))
    #f = torch.tensor.zeros((size,size)) will be added later
    b = torch.tensor.zeros(size)
    
    for comp in netlist:
        stamp = STAMPS.get(comp.name.translate(LETTERS_ONLY))
        if stamp is None:
            raise ValueError(f"Unknown component type: {comp.name}")
        stamp(comp,G,C,b,library_of_nodes,components_to_remember)
        
    # the following code removes ground from all matrices to removes the need to check for node being GND
    G = torch.tensor.delete(G,0,axis=0)  # removes (row 0)          
    G = torch.tensor.delete(G,0,axis=1)  # removes (col 0) 
    C = torch.tensor.delete(C,0,axis=0)  # removes (row 0)  
    C = torch.tensor.delete(C,0,axis=1)  # removes (col 0)
    b = torch.tensor.delete(b,0,axis=0)  # removes (index 0)


    print(G)
    print(C)
    print(b)

    matrices = [G,C,b]
    # Needs to retun a dictioanry of the all the unknown variables
    return (matrices,setup_parameters, components_to_remember, library_of_nodes)

def data_calculation(G, C, b, setup_parameters, results_file_name): 
    """
    the way this works is you give the matracies, the operation mode, and the frequency
    it solves the X matrix and then writes the results to a csv that we eiter make the folder or update 
    and older file with the same name
    DC sets frequency to 0 and solves the X matrix and writes it to the csv
    AC intakes a variable set frequency and solves the X matrix and writes it to the csv
    Sweep intakes a list of 3 values [start, stop, step] and solves the X matrix for each frequency and writes it to the csv.

    """

    
 
    file_name = results_file_name # this is file_path_out

    match operation_mode:
         
         
        case "AC": 

                
            write_header = not file_name.exists() or file_name.stat().st_size == 0
            with open(file_name, "a", newline="") as f:
                writer = csv.writer(f)
                    
                if write_header: # ensure that the header is only written once so you can revisit the file
                    header = ["frequency"] + [f"n{i+1}" for i in range(b.size)]
                    writer.writerow(header)
                for freq in frequency:
                    Omega = complex(0,freq*math.pi*2)
                    X = torch.tensor.linalg.solve(G+C*Omega,b)
                    writer.writerow([freq, *X])

        case "DC":
            X = torch.tensor.linalg.solve(G,b)
            write_header = not file_name.exists() or file_name.stat().st_size == 0
            with open(file_name, "a", newline="") as f:
                writer = csv.writer(f)
                if write_header: # ensure that the header is only written once so you can revisit the file
                    header = [f"n{i+1}" for i in range(b.size)]
                    writer.writerow(header)
                writer.writerow([*X])
        case "SWEEP":

                
            f_start = frequency[0]
            f_stop  = frequency[1]
            f_step  = frequency[2]

            n_points = int(round((f_stop - f_start) / f_step)) + 1


            write_header = not file_name.exists() or file_name.stat().st_size == 0

            with open(file_name, "a", newline="") as f:
                writer = csv.writer(f)
                if write_header: # ensure that the header is only written once so you can revisit the file
                    header = ["frequency"] + [f"n{i+1}" for i in range(b.size)]
                    writer.writerow(header)

                for freq in torch.tensor.linspace(f_start, f_stop, n_points):
                    Omega = complex(0,freq*math.pi*2)
                    X = torch.tensor.linalg.solve(G+C*Omega,b)
                    writer.writerow([freq, *X])

    
    

     











