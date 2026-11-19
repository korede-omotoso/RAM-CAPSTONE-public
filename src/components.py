import math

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
        

    @property
    def nodes(self):
        return [self.node1,self.node2]
    def __str__(self):
        return f"Component: Name: {self.name}, N+: {self.node1}, N-: {self.node2}"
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

class diodes(Component):
    def __init__(self, name, node1, node2,IS=0,N=1,vt=25.86e-3):
        super().__init__(name, node1, node2)
        self.IS = IS
        self.N = N
        self.vt = vt
        self.V_guess = 0.7
        self.gd = 0
        self.Id = 0
        self.Ieq = 0
              
        
    def calc_gd(self,Vd):

        self.gd = (self.IS/(self.N*self.vt))*(math.e**(Vd/(self.N*self.vt)))
        return self.gd
    def calc_Id(self,Vd):
        self.Id = self.IS*(math.e**(Vd/(self.N*self.vt))-1)
        return  self.Id
    def calc_Ieq(self,gd,Vd,Id):
        self.Ieq = Id - Vd * gd
        return self.Ieq
        
class MODEL(Component):
    def __init__(self, name, node1, node2, MODEL_NAME):
        super().__init__(name, node1, node2)
        self.MODEL_NAME = MODEL_NAME

    

        