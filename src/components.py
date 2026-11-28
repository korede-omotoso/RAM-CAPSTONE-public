import numpy as np

"""

This file holds the Netlist format 
Component is [type,node1,node2] is abstract for linkedlist implementation 
Regular is [type,node1,node2,value]
Controlled is [type,node1,node2,Cnode1,Cnode2,gain]
node1 = positive node : node2 = negitive node 


"""
class Component:
    def __init__(self,name,node1,node2):
        self.name = name
        self.node1 = node1
        self.node2 = node2
        self.gain = 0 
        self.value = 0 
        

    @property
    def nodes(self):
        return [self.node1,self.node2]
    def __str__(self):
        return f"Component: Name: {self.name}, N+: {self.node1}, N-: {self.node2}, value = {self.value}, and gain = {self.gain}"
    __repr__ = __str__  
class Controlled(Component):
    def __init__(self,name,node1,node2,control_node1,control_node2,gain):
        super().__init__(name,node1,node2)
        self.control_node1 = control_node1
        self.control_node2 = control_node2
        self.gain = gain

    @property
    def control_nodes(self):
        return [self.control_node1,self.control_node2]

class Regular(Component):
    def __init__(self, name, node1, node2,value):
        super().__init__(name, node1, node2)
        self.value = value

class MutualInductor(Component):
    def __init__(self, name, induct1, induct2, mutual):
        super().__init__(name, induct1, induct2)  
        self.name = name
        self.induct1 = induct1
        self.induct2 = induct2
        self.mutual = mutual

class basic_source(Component): # this is not implemented yet but It migth need it later
    def __init__(self, name, node1, node2,value, AC_mag="0", AC_phase=0):
        super().__init__(name, node1, node2)
        
        self.value = value
        self.AC_mag = AC_mag
        self.AC_phase = AC_phase

class Transient(Component):
    def __init__(self, name, node1, node2, typ, values):
        super().__init__(name, node1, node2)
        self.typ = typ
        self.values =values

        self.index = 2
        self.value = 0
        self.func = {
            "SIN" : self.SIN,
            "PULSE" : self.PULSE,
            "EXP" : self.EXP,
            "PWL" : self.PWL,
        }[typ]
    """
    Convetions
    PULSE (V_initial, V_pulse, T_rise, Time_delay T_fall, Pulse_width, periode)
    SIN   (V_offset, V_amplitude, frequency)
    EXP   (V_initial, V_peak, rise_delay1, rise_time_constant1, rise_delay2, rise_time_constant2 ) 
    PWL   (time1, V1) these repeat mutliple times 
    """
    def SIN(self, time):
        self.value = self.values[0] + self.values[1]* np.sin(2* np.pi *time*self.values[2])
        return self.value
   
    def PULSE(self, time):

        V1, V2, TR, TD, TF, PW, PER = self.values
         
        time = time - TD % PER if PER > 0 else time 

        if time < 0: # TD is this 0 because it has been subbed out already
            self.value = V1
            return self.value           
        elif time < TR:
            self.value = V1 + (V2 - V1) * (time / TR) if TR else V2
            return self.value 
        elif time < TR + PW:
            self.value = V2
            return self.value 
        elif time < TR + PW + TF:
            self.value =  V2 + (V1 - V2) * (time - (TR + PW)) / TF if TF else V1
            return self.value 
        else:
            self.value = V1
            return self.value
    
    def EXP(self, time):  
        V1, V2, TD1, TAU1, TD2, TAU2 = self.values
        if time < TD1:
            self.value = V1
            return self.value
        rise = (V2 - V1) * (1 - np.exp(-(time - TD1) / TAU1)) if TAU1 else (V2 - V1)
        if time < TD2:
            self.value = V1 + rise
            return self.value
        fall = (V1 - V2) * (1 - np.exp(-(time - TD2) / TAU2)) if TAU2 else (V1 - V2)
        self.value = V1 + rise + fall
        return self.value
    def PWL(self, time):
        vals = self.values
        i = self.index
        last = len(vals) - 2


        if time <= vals[0]:
            self.value = vals[1]
            return self.value
        
        elif time >= vals[-2]:
            self.value = vals[-1]
            return self.value
            
        elif time < vals[i]:
            self.value = vals[i-1] + (vals[i+1] - vals[i-1])* ((time -vals[i-2])/(vals[i]-vals[i-2]))
            return self.value
        
        elif time >= vals[i]:
            while i < last and time >= vals[i]:
                i += 2
                self.index = i
            self.value = vals[i-1] + (vals[i+1] - vals[i-1])* ((time -vals[i-2])/(vals[i]-vals[i-2]))
            return self.value
        

    def eval(self,time):
        return self.func(time)
       
           






class diodes(Component):
    def __init__(self, name, node1, node2,IS,N=1,vt=25.86e-3):
        super().__init__(name, node1, node2)
        self.IS = IS

        self.N = N
    
        self.vt = vt
        self.V_guess = 0.7
        self.gd = 0
        self.Id = 0
        self.Ieq = 0
        self.Vcrit =  self.N * self.vt * np.log(self.N *self.vt / (np.sqrt(2)*self.IS))
        self.gd_crit = (self.IS / (self.N * self.vt)) * np.exp(self.Vcrit/(self.N * self.vt))
        self.Id_crit = self.IS * (np.exp(self.Vcrit / (self.N * self.vt)) -1)


    def calc_values(self, Vd):
        if Vd < self.Vcrit:
            ex = np.exp(Vd / (self.N * self.vt))      
            self.Id = self.IS * (ex-1.0)
            self.gd = (self.IS / (self.N * self.vt)) *ex
        else:
            self.Id = self.Id_crit + self.gd_crit * (Vd - self.Vcrit)
            self.gd = self.gd_crit 
        self.Ieq = self.Id - Vd * self.gd
            
        
    def calc_gd(self, Vd):
        self.gd = (self.IS / (self.N * self.vt)) * np.exp(Vd / (self.N * self.vt))
        return self.gd

    def calc_Id(self, Vd):
        self.Id = self.IS * (np.exp(Vd / (self.N * self.vt)) - 1)
        return self.Id

    def calc_Ieq(self, gd, Vd, Id):
        self.Ieq = Id - Vd * gd
        return self.Ieq
        
class MODEL(Component):
    def __init__(self, name, node1, node2, MODEL_NAME):
        super().__init__(name, node1, node2)
        self.MODEL_NAME = MODEL_NAME

    

        