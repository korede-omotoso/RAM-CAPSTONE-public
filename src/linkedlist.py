
"""

This file will have all the classes used to create the struture
of the linked list that will be used in the actual scrypt


"""
class Node:
    def __init__(self,element):
        self.element = element
        self.next = None

class LinkedList:
    def __init__(self):
        self.head = None
        self.tail = None
        self._size = 0
    
    def append(self,element):
        new_node = Node(element)
        if self.head is None:
            self.head = new_node
            
        else:

            self.tail.next = new_node
            
        self.tail = new_node
        self._size +=1

    def appendleft(self,element):
        new_node = Node(element)
        if self.head is None:
            self.head = new_node
            self.tail = new_node
        else: 
            new_node.next = self.head
            self.head = new_node
        self._size += 1    
    def __len__(self):
        return self._size 
    
    def __iter__(self): # This allows it to be used in a loop without messing with elements
        current = self.head
        while current:
            yield current.element
            current = current.next
    def __str__(self):
        return f"LinkedList({list(self)})"
        #    __repr__ = __str__  is needed to print structs