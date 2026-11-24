
import components
"""

Stamps for all cases
comparing to achar notes 
i = k
j = k'
x = j
y = j'

"""




def stamp_resistor(comp,G,C,b,non_lin_comp,nodes,comps_to_remember): # N = current_modified_node
    i = comp.node1
    j = comp.node2
    val = 1/comp.value

    
    G[i,i] += val
    G[j,j] += val 
    G[i,j] -= val
    G[j,i] -= val

def stamp_capacitor(comp,G,C,b,non_lin_comp,nodes,comps_to_remember):
    i = comp.node1
    j = comp.node2
    val = comp.value

    
    C[i,i] += val
    C[j,j] += val 
    C[i,j] -= val
    C[j,i] -= val

def stamp_inductor (comp,G,C,b,non_lin_comp,nodes,comps_to_remember): 
    if comp.name in comps_to_remember:
        comps_to_remember[comp.name] = comp

    i = comp.node1
    j = comp.node2
    val = comp.value
    N = nodes.get("I_"+comp.name)[0]
    G[i,N] += 1
    G[N,i] += 1
    C[N,N] -= val
    G[j,N] -= 1
    G[N,j] -= 1
    

def stamp_volt_source(comp,G,C,b,non_lin_comp,nodes,comps_to_remember):
    i = comp.node1
    j = comp.node2
    N = nodes.get("I_"+comp.name)[0]
    val = comp.value
    G[i,N] += 1
    G[N,i] += 1
    b[N] += val
    G[j,N] -= 1
    G[N,j] -= 1

def rev_stamp_volt_source(comp,G,C,b,non_lin_comp,nodes,comps_to_remember):
    i = comp.node1
    j = comp.node2
    N = nodes.get("I_"+comp.name)[0]
    val = comp.value
    G[i,N] -= 1
    G[N,i] -= 1
    b[N] -= val
    G[j,N] += 1
    G[N,j] += 1

def stamp_current_source(comp,G,C,b,non_lin_comp,nodes,comps_to_remember):
    i = comp.node1 
    j = comp.node2 
    val = comp.value
    b[i] -= val
    b[j] += val

def rev_stamp_current_source(comp,G,C,b,non_lin_comp,nodes,comps_to_remember):
    i = comp.node1 
    j = comp.node2 
    val = comp.value
    b[i] += val
    b[j] -= val

def stamp_voltage_controlled_voltage_source(comp,G,C,b,non_lin_comp,nodes,comps_to_remember):
    i = comp.node1 
    j = comp.node2 
    x = comp.control_node1 
    y = comp.control_node2 
    N = nodes.get("I_"+comp.name)[0]
    gain = comp.gain
    G[i,N] += 1
    G[j,N] -= 1
    G[N,x] -= gain
    G[N,y] += gain
    G[N,i] += 1
    G[N,j] -= 1




    
def stamp_voltage_controlled_current_source(comp,G,C,b,non_lin_comp,nodes,comps_to_remember):
    i = comp.node1
    j = comp.node2 
    x = comp.control_node1
    y = comp.control_node2 
    
    gain = comp.gain

    G[i,x] += gain
    G[i,y] -= gain
    G[j,x] -= gain
    G[j,y] += gain

def stamp_current_controlled_current_source(comp,G,C,b,non_lin_comp,nodes,comps_to_remember):
    i = comp.node1
    j = comp.node2
    x = comp.control_node1
    y = comp.control_node2
    N = nodes.get("I_"+comp.name)[0]
    gain = comp.gain
    G[i,N] += gain
    G[j,N] -= gain
    G[x,N] -= 1
    G[y,N] += 1
    G[N,x] += 1
    G[N,y] -= 1

def stamp_current_controlled_volatage_source(comp,G,C,b,non_lin_comp,nodes,comps_to_remember):
    i = comp.node1 
    j = comp.node2
    x = comp.control_node1 
    y = comp.control_node2 
    N1 = nodes.get("I_" + comp.name + "_1")[0]
    N2 = nodes.get("I_" + comp.name + "_2")[0]
    gain = comp.gain
    G[i,N2] += 1
    G[j,N2] -= 1
    G[x,N1] += 1
    G[y,N1] -= 1
    G[N1,x] += 1
    G[N1,y] -= 1
    G[N2,i] += 1
    G[N2,j] -= 1
    G[N2,N1] -= gain

def stamp_mutual_inductor(comp,G,C,b,non_lin_comp,nodes,comps_to_remember):
    induct1 = comps_to_remember.get(comp.induct1)
    induct2 = comps_to_remember.get(comp.induct2)

    a = induct1.node1
    b = induct1.node2
    c = induct2.node1
    d = induct2.node2
    N1 = nodes.get("I_" + induct1.name)[0]
    N2 = nodes.get("I_" + induct2.name)[0]
    mutual = comp.mutual
    G[a,N1] += 1
    G[b,N1] -= 1
    G[c,N2] += 1
    G[d,N2] -= 1
    G[N1,a] += 1
    G[N1,b] -= 1
    C[N1,N1] -= induct1.value
    C[N1,N2] -= mutual
    G[N2,c] += 1
    G[N2,d] -= 1
    C[N2,N1] -= mutual
    C[N2,N2] -= induct2.value

def stamp_diode(comp,G,b):
    i = comp.node1
    j = comp.node2
    gd = comp.gd
    Ieq = comp.Ieq
    G[i,i] += gd
    G[i,j] -= gd
    G[j,j] += gd
    G[j,i] -= gd
    b[i] -= Ieq
    b[j] += Ieq

def rev_stamp_diode(comp,G,b):
    i = comp.node1
    j = comp.node2
    gd = comp.gd
    Ieq = comp.Ieq
    G[i,i] -= gd
    G[i,j] += gd
    G[j,j] -= gd
    G[j,i] += gd
    b[i] += Ieq
    b[j] -= Ieq

   
 

STAMPS = {
    "R" : stamp_resistor,
    "C" : stamp_capacitor,
    "L" : stamp_inductor,
    "V" : stamp_volt_source,
    "I" : stamp_current_source,
    "E" : stamp_voltage_controlled_voltage_source,
    "G" : stamp_voltage_controlled_current_source,
    "F" : stamp_current_controlled_current_source,
    "H" : stamp_current_controlled_volatage_source,
    "K" : stamp_mutual_inductor,
    "D" : stamp_diode,
    "-V": rev_stamp_volt_source,
    "-I" : rev_stamp_current_source,
    "-D" : rev_stamp_diode

    
}