"""

This file holds the Netlist format 
Component is [type,node1,node2] is abstract for linkedlist implementation 
Regular is [type,node1,node2,value]
Controlled is [type,node1,node2,Cnode1,Cnode2,gain]
node1 = positive node : node2 = negitive node 


"""
class Component:
    def __init__(self,_type,node1,node2):
        self._type = _type
        self.node1 = node1
        self.node2 = node2
        

    @property
    def nodes(self):
        return [self.node1,self.node2]

class Controlled(Component):
    def __init__(self,_type,node1,node2,control_node1,control_node2,gain):
        super().__init__(_type,node1,node2)
        self.control_node1 = control_node1
        self.control_node2 = control_node2
        self.gain = gain

    @property
    def control_nodes(self):
        return [self.control_node1,self.control_node2]

class Regular(Component):
    def __init__(self, _type, node1, node2,value):
        super().__init__(_type, node1, node2)
        self.value = value

class MutualInductor(Component):
    def __init__(self, _type, induct1, induct2, mutual):
        super().__init__(_type, induct1, induct2)
        self.mutual = mutual



    

        