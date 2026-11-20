class Node:
    def __init__(self, name, nodek, nodek_conj, nodej_conj, nodej, value):
        self.name = name
        self.nodek = nodek
        self.nodek_conj = nodek_conj
        self.nodej_conj = nodej_conj
        self.nodej = nodej
        self.value = value
        self.next = None


class LinkedList_CTRL:
    def __init__(self):
        self.head = None

    def push_front(self, name, nodek, nodek_conj, nodej_conj, nodej, value):
        """Insert a new node at the front of the list."""
        new_node = Node(name, nodek, nodek_conj, nodej_conj, nodej, value)
        new_node.next = self.head
        self.head = new_node

    def append(self, name, nodek, nodek_conj, nodej_conj, nodej, value):
        """Insert a new node at the end of the list."""
        new_node = Node(name, nodek, nodek_conj, nodej_conj, nodej, value)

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
            return

        if prev is None:
            self.head = current.next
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
        """Convert linked list to a Python list of dictionaries."""
        result = []
        current = self.head

        while current:
            result.append({
                "name": current.name,
                "nodek": current.nodek,
                "nodek_conj": current.nodek_conj,
                "nodej_conj": current.nodej_conj,
                "nodej": current.nodej,
                "value": current.value
            })

            current = current.next

        return result

    def display(self):
        """Print the linked list."""
        current = self.head

        while current:
            print(
                f"{current.name}("
                f"{current.nodek},"
                f"{current.nodek_conj},"
                f"{current.nodej_conj},"
                f"{current.nodej},"
                f"{current.value})",
                end=" -> "
            )

            current = current.next

        print("None")

