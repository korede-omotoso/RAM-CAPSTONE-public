import string

"""

Stamps for all cases
comparing to achar notes 
i = k
j = k'
x = j
y = j'

"""
MULTIPLIERS = {
    "k": 1000,
    "n": 1e-9,
    "m": 1e-3,
    "" : 1,

}


NUMBERS_ONLY = str.maketrans("","",string.ascii_letters)
LETTERS_ONLY = str.maketrans("","",string.digits)



def stamp_resistor(comp,G,C,b,CMN,lib): # CMN = current_modified_node
    i = int(comp.node1.translate(NUMBERS_ONLY))
    j = int(comp.node2.translate(NUMBERS_ONLY))
    units = comp.value.translate(LETTERS_ONLY)
    val = float(comp.value.translate(NUMBERS_ONLY)) * MULTIPLIERS[units]

    
    G[i,i] += val
    G[j,j] += val 
    G[i,j] -= val
    G[j,i] -= val

def stamp_capacitor(comp,G,C,b,CMN,lib):
    i = int(comp.node1.translate(NUMBERS_ONLY))
    j = int(comp.node2.translate(NUMBERS_ONLY))
    units = comp.value.translate(LETTERS_ONLY)
    val = float(comp.value.translate(NUMBERS_ONLY)) * MULTIPLIERS[units]


    
    C[i,i] += val
    C[j,j] += val 
    C[i,j] -= val
    C[j,i] -= val

def stamp_inductor (comp,G,C,b,CMN,lib): 
    i = int(comp.node1.translate(NUMBERS_ONLY)) 
    j = int(comp.node2.translate(NUMBERS_ONLY)) 
    units = comp.value.translate(LETTERS_ONLY)
    
    val = float(comp.value.translate(NUMBERS_ONLY)) * MULTIPLIERS[units]

    G[i,CMN] += 1
    G[CMN,i] += 1
    C[CMN,CMN] -= val
    G[j,CMN] -= 1
    G[CMN,j] -= 1
    

def stamp_volt_source(comp,G,C,b,CMN,lib):
    i = int(comp.node1.translate(NUMBERS_ONLY)) 
    j = int(comp.node2.translate(NUMBERS_ONLY)) 
    units = comp.value.translate(LETTERS_ONLY)
    
    val = float(comp.value.translate(NUMBERS_ONLY)) * MULTIPLIERS[units]
    G[i,CMN] += 1
    G[CMN,i] += 1
    b[CMN] += val
    G[j,CMN] -= 1
    G[CMN,j] -= 1
def stamp_current_source(comp,G,C,b,CMN,lib):
    i = int(comp.node1.translate(NUMBERS_ONLY)) 
    j = int(comp.node2.translate(NUMBERS_ONLY)) 
    units = comp.value.translate(LETTERS_ONLY)
    val = float(comp.value.translate(NUMBERS_ONLY)) * MULTIPLIERS[units]
    b[i] += val
    b[j] -= val

def stamp_voltage_controlled_voltage_source(comp,G,C,b,CMN,lib):
    i = int(comp.node1.translate(NUMBERS_ONLY)) 
    j = int(comp.node2.translate(NUMBERS_ONLY)) 
    x = int(comp.control_node1.translate(NUMBERS_ONLY)) 
    y = int(comp.control_node2.translate(NUMBERS_ONLY)) 
    units = comp.gain.translate(LETTERS_ONLY)
    gain = float(comp.gain.translate(NUMBERS_ONLY)) * MULTIPLIERS[units]
    G[i,CMN] += 1
    G[j,CMN] -= 1
    G[CMN,x] -= gain
    G[CMN,y] += gain
    G[CMN,i] += 1
    G[CMN,j] -= 1




    
def stamp_voltage_controlled_current_source(comp,G,C,b,CMN,lib):
    i = int(comp.node1.translate(NUMBERS_ONLY)) 
    j = int(comp.node2.translate(NUMBERS_ONLY)) 
    x = int(comp.control_node1.translate(NUMBERS_ONLY)) 
    y = int(comp.control_node2.translate(NUMBERS_ONLY)) 
    units = comp.gain.translate(LETTERS_ONLY)
    gain = float(comp.gain.translate(NUMBERS_ONLY)) * MULTIPLIERS[units]

    G[i,x] += gain
    G[i,y] -= gain
    G[j,x] -= gain
    G[j,y] += gain

def stamp_current_controlled_current_source(comp,G,C,b,CMN,lib):
    i = int(comp.node1.translate(NUMBERS_ONLY)) 
    j = int(comp.node2.translate(NUMBERS_ONLY)) 
    x = int(comp.control_node1.translate(NUMBERS_ONLY)) 
    y = int(comp.control_node2.translate(NUMBERS_ONLY)) 
    units = comp.gain.translate(LETTERS_ONLY)
    gain = float(comp.gain.translate(NUMBERS_ONLY)) * MULTIPLIERS[units]

    G[i,CMN] += gain
    G[j,CMN] -= gain
    G[x,CMN] -= 1
    G[y,CMN] += 1
    G[CMN,x] += 1
    G[CMN,y] -= 1

def stamp_current_controlled_volatage_source(comp,G,C,b,CMN,lib):
    i = int(comp.node1.translate(NUMBERS_ONLY)) 
    j = int(comp.node2.translate(NUMBERS_ONLY)) 
    x = int(comp.control_node1.translate(NUMBERS_ONLY)) 
    y = int(comp.control_node2.translate(NUMBERS_ONLY)) 
    units = comp.gain.translate(LETTERS_ONLY)
    gain = float(comp.gain.translate(NUMBERS_ONLY)) * MULTIPLIERS[units]

    G[i,CMN+1] += 1
    G[j,CMN+1] -= 1
    G[x,CMN] += 1
    G[y,CMN] -= 1
    G[CMN,x] += 1
    G[CMN,y] -= 1
    G[CMN+1,i] += 1
    G[CMN+1,j] -= 1
    G[CMN+1,CMN] -= gain

def stamp_mutual_inductor(comp,G,C,b,CMN,lib):
    induct1 = lib.get(comp.induct1)
    induct2 = lib.get(comp.induct2)
    a = int(induct1.node1.translate(NUMBERS_ONLY))
    b = int(induct1.node2.translate(NUMBERS_ONLY))
    c = int(induct2.node1.translate(NUMBERS_ONLY))
    d = int(induct2.node2.translate(NUMBERS_ONLY))
    units = comp.mutual.translate(LETTERS_ONLY)
    mutual = float(comp.mutual.translate(NUMBERS_ONLY)) * MULTIPLIERS[units]
    G[a,CMN] += 1
    G[b,CMN] -= 1
    G[c,CMN+1] += 1
    G[d,CMN+1] -= 1
    G[CMN,a] += 1
    G[CMN,b] -= 1
    C[CMN,CMN] -= induct1.value
    C[CMN,CMN+1] -= mutual
    G[CMN+1,c] += 1
    G[CMN+1,d] -= 1
    C[CMN+1,CMN] -= mutual
    C[CMN+1,CMN+1] -= induct2.value


   
 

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


    
}