
"""

This file will have all the classes used to create the struture
of the linked list that will be used in the actual scrypt


"""
class Node:
    def __init__(self,component):
        self.component = component
        self.next = None

class LinkedList:
    def __init__(self):
        self.head = None
        self.tail = None
        self._size = 0
    
    def append(self,component):
        new_node = Node(component)
        if self.head is None:
            self.head = new_node
            
        else:

            self.tail.next = new_node
            self.tail = new_node
        self.tail = new_node
        self._size +=1
    def __len__(self):
        return self._size 
    
    def __iter__(self): # This is allows it to be used in a loop without messing with elements
        current = self.head
        while current:
            yield current.component
            current = current.next
