
import linkedlist
import components
import string
from pathlib import Path

# constances
NUMBERS_ONLY = str.maketrans("","",string.ascii_letters)
LETTERS_ONLY = str.maketrans("", "", string.digits + ".+-")
MULTIPLIERS = {
    "T": 1e12,
    "G": 1e9,
    "M": 1e6,
    "k": 1e3,
    "p": 1e-12,
    "n": 1e-9,
    "u": 1e-6,
    "m": 1e-3,
    "" : 1,

}






def regular_comp(net,nodes,line,setup,later):
    splits = line.split() # splis = [ "Name of componant","node+" , "node-", value]
    
    nodes.setdefault(splits[1],[len(nodes),"V"])
    nodes.setdefault(splits[2],[len(nodes),"V"])
    value = int(splits[3].translate(NUMBERS_ONLY))
    units = splits[3].translate(LETTERS_ONLY)
    value = float(value * MULTIPLIERS[units])
    new_component = components.Regular(splits[0],nodes[splits[1]][0],nodes[splits[2]][0],value)
    if line.startswith("L"):
        nodes.setdefault(("I_" + splits[0]),[len(nodes),"A"])
        later.setdefault(new_component.name,new_component)
    net.append(new_component)

def controlled_comp(net,nodes,line,setup,later):
    splits = line.split() # splis = [ "Name of componant","node+" , "node-","control_node+", "control_node-", value]
        
    nodes.setdefault(splits[1],[len(nodes),"V"])
    nodes.setdefault(splits[2],[len(nodes),"V"])
    nodes.setdefault(splits[3],[len(nodes),"V"])
    nodes.setdefault(splits[4],[len(nodes),"V"])
    gain = int(splits[5].translate(NUMBERS_ONLY))
    units = splits[5].translate(LETTERS_ONLY)
    gain = float(gain * MULTIPLIERS[units])
    new_component = components.Controlled(splits[0],nodes[splits[1]][0],nodes[splits[2]][0],nodes[splits[3]][0],nodes[splits[4]][0],gain)
    net.append(new_component)
    if line.startswith("E") or line.startswith("F"):
        nodes.setdefault(("I_" + splits[0]),[len(nodes),"A"])
    elif line.startswith("H"):
        nodes.setdefault(("I_" + splits[0]+"_1"),[len(nodes),"A"])
        nodes.setdefault(("I_" + splits[0]+"_2"),[len(nodes),"A"])

def simple_source_comps(net,nodes,line,setup,later): # only DC and AC no stransient
    splits = line.split() # splis = always assumes its (V, n+, n- AC/DC, value) no AC and DC plus no phase
    nodes.setdefault(splits[1],[len(nodes),"V"])
    nodes.setdefault(splits[2],[len(nodes),"V"])

    value = int(splits[4].translate(NUMBERS_ONLY))
    units = splits[4].translate(LETTERS_ONLY)
    value = float(value * MULTIPLIERS[units])
    
    new_component = components.Regular(splits[0],nodes[splits[1]][0],nodes[splits[2]][0],value)
    net.append(new_component)
    later.setdefault(new_component.name,new_component)

    if line.startswith("V"):
        nodes.setdefault(("I_" + splits[0]),[len(nodes),"A"])

def skip_line(net,nodes,line,setup,later):
    return

def period(net,nodes,line,setup,later): # needs to be changes
    
    if line.lower() == ".end":
       return
    else:
        splits = line.split()
        if splits[0].lower() == ".ac":
            setup.append(".ac")
            setup.append(splits[1].lower())
            setup.append(int(splits[2]))
            f_start = float(splits[3].translate(NUMBERS_ONLY))
            units_start = splits[3].translate(LETTERS_ONLY)
            f_end   = float(splits[4].translate(NUMBERS_ONLY))
            units_end = splits[4].translate(LETTERS_ONLY)
            f_start = float(f_start * MULTIPLIERS[units_start])
            f_end = float(f_end * MULTIPLIERS[units_end])
            setup.append(f_start)
            setup.append(f_end)
        elif splits[0].lower() == ".dc":
            setup.append(".dc")
            setup.append(splits[1])
            S_start = float(splits[2].translate(NUMBERS_ONLY)) 
            S_end   = float(splits[3].translate(NUMBERS_ONLY))
            S_step  = float(splits[4].translate(NUMBERS_ONLY))
            units_start = splits[2].translate(LETTERS_ONLY)
            units_end = splits[3].translate(LETTERS_ONLY)
            units_step = splits[4].translate(LETTERS_ONLY)
            S_start = float(S_start * MULTIPLIERS[units_start])
            S_end = float(S_end * MULTIPLIERS[units_end])
            S_step = float(S_step * MULTIPLIERS[units_step])
            setup.append(S_start)
            setup.append(S_end)
            setup.append(S_step)
        elif splits[0].lower()== ".tran":
            setup.append(".tran")

            T_start = float(splits[4].translate(NUMBERS_ONLY)) 
            T_end   = float(splits[3].translate(NUMBERS_ONLY))
            T_step  = float(splits[2].translate(NUMBERS_ONLY))
            units_start = splits[4].translate(LETTERS_ONLY)
            units_end = splits[3].translate(LETTERS_ONLY)
            units_step = splits[2].translate(LETTERS_ONLY)
            T_start = float(T_start * MULTIPLIERS[units_start])
            T_end = float(T_end * MULTIPLIERS[units_end])
            T_step = float(T_step * MULTIPLIERS[units_step])
            setup.append(T_step)
            setup.append(T_end)
            setup.append(T_start)


def mutal_inductance(net,nodes,line,setup,later):
    splits = line.split()
    mutual = int(splits[3].translate(NUMBERS_ONLY))
    units = splits[3].translate(LETTERS_ONLY)
    mutual = float(mutual * MULTIPLIERS[units])
    nodes.setdefault(("I_" + splits[0]+"_1"),[len(nodes),"A"])
    nodes.setdefault(("I_" + splits[0]+"_2"),[len(nodes),"A"])
    new_compoenet = components.MutalInductor(splits[0],splits[1],splits[2],mutual)
    net.append(new_compoenet)

    
CASE = {
    "R" : regular_comp,
    "C" : regular_comp,
    "L" : regular_comp,
    "E" : controlled_comp,
    "H" : controlled_comp,
    "F" : controlled_comp,
    "G" : controlled_comp,
    "*" : skip_line,
    "" : skip_line,
    " ": skip_line,
    ".": period,
    "K" : mutal_inductance,
    "V" : simple_source_comps,
    "I" : simple_source_comps,
}

def reading_file(file_name):
    netlist = linkedlist.LinkedList()
    comps_for_later = {}
    nodes = { "0": [0,"V"]} # Key = name of node, Value1 = index num, Value two is unit type
    setup_parameters = []

    full_path = Path(__file__).parent / file_name
    with open(full_path,"r",encoding="utf-8-sig",newline="") as f:
        
        
        for raw in f:
            line = raw.strip()
            if not line:
                continue
            #print(line)
            line_op = CASE.get(line[:1])
            if line_op == None:
                print("no cases for " + line[:1])
                continue
            line_op(netlist,nodes,line,setup_parameters,comps_for_later)

    
    return netlist, nodes, setup_parameters, comps_for_later

