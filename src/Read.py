
import linkedlist
import components
import string
from pathlib import Path

# constances
# e and E are 10^x in python so there techinically numbers
NUMBERS_ONLY = str.maketrans("","",string.ascii_letters.replace("e","").replace("E","")+"=")
LETTERS_ONLY = str.maketrans("", "", string.digits + ".+-")
REPLACE_PARENTHESES = str.maketrans("(),","   ")
MULTIPLIERS = {
    "T": 1e12,
    "G": 1e9,
    "MEG": 1e6,
    "K": 1e3,
    "F": 1e-15,
    "P": 1e-12,
    "N": 1e-9,
    "NS" : 1e-9,
    "U": 1e-6,
    "M": 1e-3,
    "" : 1,

}


def transient_components(net,nodes,line,setup,later,non_linear_comp,transient_comps,models):
    complex_parameters = []
    splits = line.split() # splis = always assumes its (X, n+, n- ....) 
    nodes.setdefault(splits[1],[len(nodes),"V"])
    nodes.setdefault(splits[2],[len(nodes),"V"])

    # types are PULSE, SIN, EXP, PWL, SFFM, and AM
    """
    Convetions
    PULSE (V_initial, V_pulse, T_rise, T_fall, Pulse_width, periode_or_repitition)
    SIN   (V_offset, V_amplitude, frequency)
    EXP   (V_initial, V_peak, rise_delay, rise_time_constant) 
    PWL   (time1, V1) these repeat mutliple times 
    
    
    """
   

    if splits[4] in {"SIN", "PULSE", "EXP","PWL"}:
    
        p = 5
    else:
        p = 4 
    for i in range(len(splits[p:])):
        value = float(splits[i+p].translate(NUMBERS_ONLY))
        units = splits[i+p].translate(LETTERS_ONLY)
        value = float (value * MULTIPLIERS.get(units,1))

        complex_parameters.append(value) 
    new_component = components.Transient(splits[0],nodes[splits[1]][0],nodes[splits[2]][0],splits[p-1],complex_parameters)

    transient_comps.append(new_component)

    



def regular_comp(net,nodes,line,setup,later,non_linear_comp,transient_comps,models):
    splits = line.split() # splis = [ "Name of componant","node+" , "node-", value]
    
    nodes.setdefault(splits[1],[len(nodes),"V"])
    nodes.setdefault(splits[2],[len(nodes),"V"])
    value = float(splits[3].translate(NUMBERS_ONLY))
    units = splits[3].translate(LETTERS_ONLY)
    value = float(value * MULTIPLIERS.get(units,1))
    new_component = components.Regular(splits[0],nodes[splits[1]][0],nodes[splits[2]][0],value)
    if line.startswith("V") or line.startswith("L"):
        nodes.setdefault(("I_" + splits[0]),[len(nodes),"A"])
        net.appendleft(new_component)
    else:
        net.append(new_component)

def controlled_comp(net,nodes,line,setup,later,non_linear_comp,transient_comps,models):
    splits = line.split() # splis = [ "Name of componant","node+" , "node-","control_node+", "control_node-", value]
        
    nodes.setdefault(splits[1],[len(nodes),"V"])
    nodes.setdefault(splits[2],[len(nodes),"V"])
    nodes.setdefault(splits[3],[len(nodes),"V"])
    nodes.setdefault(splits[4],[len(nodes),"V"])
    gain = float(splits[5].translate(NUMBERS_ONLY))
    units = splits[5].translate(LETTERS_ONLY)
    gain = float(gain * MULTIPLIERS.get(units,1))
    new_component = components.Controlled(splits[0],nodes[splits[1]][0],nodes[splits[2]][0],nodes[splits[3]][0],nodes[splits[4]][0],gain)
    net.append(new_component)
    if line.startswith("E") or line.startswith("F"):
        nodes.setdefault(("I_" + splits[0]),[len(nodes),"A"])
    elif line.startswith("H"):
        nodes.setdefault(("I_" + splits[0]+"_1"),[len(nodes),"A"])
        nodes.setdefault(("I_" + splits[0]+"_2"),[len(nodes),"A"])

def simple_source(net,nodes,line,setup,later,non_linear_comp,transient_comps,models): # only DC and AC no stransient
    splits = line.split() # splis = always assumes its (V, n+, n- AC/DC, value) no AC and DC plus no phase
    if len(splits) == 4:
        regular_comp(net,nodes,line,setup,later,non_linear_comp,transient_comps,models)
        return
    else:
        nodes.setdefault(splits[1],[len(nodes),"V"])
        nodes.setdefault(splits[2],[len(nodes),"V"])
        Vi = 4
        if (splits[3] not in {"AC", "DC"}):
            transient_components(net,nodes,line,setup,later,non_linear_comp,transient_comps,models)
            if splits[3] == "PWL": Vi = 5 
        else:
            value = float(splits[Vi].translate(NUMBERS_ONLY))
            units = splits[Vi].translate(LETTERS_ONLY)
            value = float(value * MULTIPLIERS.get(units,1))
            
            new_component = components.Regular(splits[0],nodes[splits[1]][0],nodes[splits[2]][0],value)
            net.append(new_component)
            later.setdefault(new_component.name,new_component)
    

    if line.startswith("V"):
        nodes.setdefault(("I_" + splits[0]),[len(nodes),"A"])

def skip_line(net,nodes,line,setup,later,non_linear_comp,transient_comps,models):
    return

def period(net,nodes,line,setup,later,non_linear_comp,transient_comps,models): # needs to be changes
    
    if line.lower() == ".end":
       return
    else:
        splits = line.split()
        line_op = CASE.get(splits[0])
        line_op(net,nodes,line,setup,later,non_linear_comp,transient_comps,models)

       


def ac_analysis(net,nodes,line,setup,later,non_linear_comp,transient_comps,models):
    splits = line.split()
    setup.append(".ac")
    setup.append(splits[1].lower())
    setup.append(float(splits[2]))
    f_start = float(splits[3].translate(NUMBERS_ONLY))
    units_start = splits[3].translate(LETTERS_ONLY)
    f_end   = float(splits[4].translate(NUMBERS_ONLY))
    units_end = splits[4].translate(LETTERS_ONLY)
    f_start = float(f_start * MULTIPLIERS.get(units_start,1))
    f_end = float(f_end * MULTIPLIERS.get(units_end,1))
    setup.append(f_start)
    setup.append(f_end)

def dc_analysis(net,nodes,line,setup,later,non_linear_comp,transient_comps,models):
    splits = line.split()
    setup.append(".dc")
    setup.append(splits[1])
    S_start = float(splits[2].translate(NUMBERS_ONLY)) 
    S_end   = float(splits[3].translate(NUMBERS_ONLY))
    S_step  = float(splits[4].translate(NUMBERS_ONLY))
    units_start = splits[2].translate(LETTERS_ONLY)
    units_end = splits[3].translate(LETTERS_ONLY)
    units_step = splits[4].translate(LETTERS_ONLY)
    S_start = float(S_start * MULTIPLIERS.get(units_start,1))
    S_end = float(S_end * MULTIPLIERS.get(units_end,1))
    S_step = float(S_step * MULTIPLIERS.get(units_step,1))
    setup.append(S_start)
    setup.append(S_end)
    setup.append(S_step)

def trans_analysis(net,nodes,line,setup,later,non_linear_comp,transient_comps,models):
    splits = line.split()
    setup.append(".tran")
    try: 
        T_start = float(splits[3].translate(NUMBERS_ONLY)) 
        units_start = splits[3].translate(LETTERS_ONLY)
        T_start = float(T_start * MULTIPLIERS.get(units_start,1))
    except IndexError:
        T_start = 0 
        
    T_end   = float(splits[2].translate(NUMBERS_ONLY))
    T_step  = float(splits[1].translate(NUMBERS_ONLY))
    
    units_end = splits[2].translate(LETTERS_ONLY)
    units_step = splits[1].translate(LETTERS_ONLY)
    
    T_end = float(T_end * MULTIPLIERS.get(units_end,1))
    T_step = float(T_step * MULTIPLIERS.get(units_step,1))
    setup.append(T_step)
    setup.append(T_end)
    setup.append(T_start)

def diode_comp(net,nodes,line,setup,later,non_linear_comp,transient_comps,models):
    splits = line.split()
    nodes.setdefault(splits[1],[len(nodes),"V"])
    nodes.setdefault(splits[2],[len(nodes),"V"])
    try: 
        IS = float(splits[3].translate(NUMBERS_ONLY))
        IS_units = splits[3].translate(LETTERS_ONLY)
        IS = IS * MULTIPLIERS[IS_units]
        N = float(splits[4].translate(NUMBERS_ONLY))
        N_units = splits[4].translate(LETTERS_ONLY)
        N = N * MULTIPLIERS[N_units]
        new_component  = components.diodes(splits[0],nodes[splits[1]][0],nodes[splits[2]][0],IS,N)
        if len(splits) >=6:
            vt = float(splits[5].translate(NUMBERS_ONLY))
            vt_units = splits[5].translate(LETTERS_ONLY)
            vt = vt * MULTIPLIERS[vt_units]
            new_component.vt = vt
            
        net.append(new_component)
        
    except ValueError: 
        MODEL_NAME = splits[3]
        new_component = components.MODEL(splits[0],nodes[splits[1]][0],nodes[splits[2]][0],MODEL_NAME)
        models.append(new_component)
    

    


def mutual_inductance(net,nodes,line,setup,later,non_linear_comp,transient_comps,models):
    splits = line.split()
    mutual = float(splits[3].translate(NUMBERS_ONLY))
    units = splits[3].translate(LETTERS_ONLY)
    mutual = float(mutual * MULTIPLIERS.get(units,1))
    later.setdefault(splits[1],splits[0])
    later.setdefault(splits[2],splits[0])
    new_compoenet = components.MutualInductor(splits[0],splits[1],splits[2],mutual)
    net.append(new_compoenet)

def models(net,nodes,line,setup,later,non_linear_comp,transient_comps,models):

    splits = line.split()

    values = []
    for i in range(len(splits[3:])):
        value = float(splits[i+3].translate(NUMBERS_ONLY))
        units = splits[i+3].translate(LETTERS_ONLY)
        value = float (value * MULTIPLIERS.get(units,1))
        values.append(value)
        
    
    later.setdefault(splits[1],values)
    
    return

def op_analysis(net,nodes,line,setup,later,non_linear_comp,transient_comps,models):
    setup.append(".op")

def probe(net,nodes,line,setup,later,non_linear_comp,transient_comps,models):
    splits = line.split()
    
    current_probes = later.get("PROBE")
    current_probes[0] += 1
    current_probes.append(splits[1])
    current_probes.append(splits[2])
    later.update( PROBE= current_probes)
    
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
    "K" : mutual_inductance,
    "V" : simple_source,
    "I" : simple_source,
    "D" : diode_comp,
    ".MODEL" : models,
    ".AC" : ac_analysis,
    ".DC" : dc_analysis,
    ".TRAN" : trans_analysis,
    ".PROBE": probe,
    ".OP" : op_analysis,
}



def  build_models(models,netlist,comps_for_later,non_linear_comp,transient_comp):
     for comp in models:

        name = comp.name
        values = comps_for_later.get(comp.MODEL_NAME)
        Is = values[0]
        N = values[1]
        new_comp = components.diodes(name,comp.node1,comp.node2,Is,N) 
        non_linear_comp.append(new_comp)
        






def reading_file(file_name):

    netlist = linkedlist.LinkedList()
    non_linear_comp = linkedlist.LinkedList()
    models = linkedlist.LinkedList()
    transient_comps = linkedlist.LinkedList()
    comps_for_later = {}
    
    nodes = { "0": [0,"V"]} # Key = name of node, Value1 = index num, Value two is unit type
    setup_parameters = []
    comps_for_later.setdefault("PROBE", [])

    full_path = Path(__file__).parent / file_name

    with open(full_path,"r",encoding="utf-8-sig",newline="") as f:
        
        
        for raw in f:
            line = raw.strip()
            #print(line) #debug
            if not line:
                continue
            line_op = CASE.get(line[:1].upper())
            if line_op == None:
                print("no cases for " + line[:1])
                continue
            line = line.translate(REPLACE_PARENTHESES).upper()
            line_op(netlist,nodes,line,setup_parameters,comps_for_later,non_linear_comp,transient_comps,models)


    
    build_models(models,netlist,comps_for_later,non_linear_comp,transient_comps)
    #print(f"The later comps: {comps_for_later}" )#debug
    #print(f"The netlist: {netlist}") #debug
    print(setup_parameters) #debug
    return netlist, nodes, setup_parameters, comps_for_later, transient_comps, non_linear_comp


