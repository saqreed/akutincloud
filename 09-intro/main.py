def find_min(arr):
    if not arr:
        return None
    return min(arr)


def fib(n):
    if n < 0:
        return None
    if n == 0:
        return 0
    if n == 1:
        return 1
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b


class LinkedList:
    def __init__(self):
        self.head = None
        self._size = 0

    class Node:
        def __init__(self, value):
            self.value = value
            self.next = None

    def append(self, value):
        new_node = self.Node(value)
        if not self.head:
            self.head = new_node
        else:
            current = self.head
            while current.next:
                current = current.next
            current.next = new_node
        self._size += 1

    def count(self):
        return self._size

    def find(self, value):
        current = self.head
        while current:
            if current.value == value:
                return True
            current = current.next
        return False


if __name__ == "__main__":
    print(f"find_min([2,2,4,1]) == {find_min([2,2,4,1])}")
    print(f"fib(7) == {fib(7)}")
    print(f"fib(6) == {fib(6)}")

    ll = LinkedList()
    ll.append(1)
    ll.append(2)
    ll.append(3)
    print(f"LinkedList count: {ll.count()}")
    print(f"LinkedList find(2): {ll.find(2)}")
