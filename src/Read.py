
import linkedlist
import components
import string
from pathlib import Path

# constances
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
    splits = line.split() # splis = [theres a few]
    nodes.setdefault(splits[1],[len(nodes),"V"])
    nodes.setdefault(splits[2],[len(nodes),"V"])
    DC_value = 0
    AC_mag = 0
    AC_phase = 0

    if "AC" in splits[3:]:
        a = splits.index("AC")
        AC_mag = int(splits[a+1].translate(NUMBERS_ONLY))
        units = splits[a+1].translate(LETTERS_ONLY)
        AC_mag = float(AC_mag * MULTIPLIERS[units])
        if len(splits) >= a+2 and splits(a+2) != "DC":
            AC_phase = int(splits(a+2))

    if "DC" in splits[3:]:
        d = splits.index("DC")
        DC_value = int(splits[d+1].translate(NUMBERS_ONLY))
        units = splits[d+1].translate(LETTERS_ONLY)
        DC_value = float(DC_value * MULTIPLIERS[units])
    
    new_component = components.basic_source(splits[0],nodes[splits[1]][0],nodes[splits[2]][0],DC_value,AC_mag,AC_phase)
    net.append(new_component)
    later.setdefault(new_component.name,new_component)

    if line.startswith("V"):
        nodes.setdefault(("I_" + splits[0]),[len(nodes),"A"])

def skip_line(net,nodes,line,setup,later):
    return

def period(net,nodes,line,setup,later): # needs to be changes
    if(line != ".end"):
        setup.append(line) 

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
}

def reading_file(file_name):
    netlist = linkedlist.LinkedList()
    comps_for_later = {}
    nodes = { "0": [0,"V"]} # Key = name of node, Value1 = index num, Value two is unit type
    setup_parameters =[]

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

    print(comps_for_later)
    print(nodes)
    return netlist, nodes, setup_parameters, comps_for_later

reading_file("inputs/Circuit_P69.sp")