class Node:
    def __init__(self, name, nodei, nodej, value):
        self.name = name
        self.nodei = nodei
        self.nodej = nodej
        self.value = value
        self.next = None


class LinkedList:
    def __init__(self):
        self.head = None

    def push_front(self, name, nodei, nodej, value):
        """Insert a new node at the front of the list."""
        new_node = Node(name, nodei, nodej, value)
        new_node.next = self.head
        self.head = new_node

    def append(self, name, nodei, nodej, value):
        """Insert a new node at the end of the list."""
        new_node = Node(name, nodei, nodej, value)
        if self.head is None:
            self.head = new_node
            return

        current = self.head
        while current.next:
            current = current.next

        current.next = new_node

    def delete(self, name):
        """Delete the first node containing 'name'."""
        current = self.head
        prev = None

        while current and current.name != name:
            prev = current
            current = current.next

        if current is None:
            return  # Not found

        if prev is None:
            self.head = current.next  # Delete head
        else:
            prev.next = current.next

    def search(self, name):
        """Return True if a node with 'name' exists."""
        current = self.head
        while current:
            if current.name == name:
                return True
            current = current.next
        return False

    def to_list(self):
        """Convert linked list to a Python list of dicts."""
        result = []
        current = self.head
        while current:
            result.append({
                "name": current.name,
                "nodei": current.nodei,
                "nodej": current.nodej
            })
            current = current.next
        return result

    def display(self):
        """Print the linked list."""
        current = self.head
        while current:
            print(
                f"{current.name}({current.nodei},{current.nodej},{current.value})",
                end=" -> ")
            current = current.next
        print("None")
