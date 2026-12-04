"""YOUR PART: a circular queue (array-based), written from scratch.

BFS uses it as the frontier: states go in at the tail, come out at the head.

Idea: keep a fixed-size list `data`, plus two indexes.
  head = where the next dequeue reads
  tail = where the next enqueue writes
Both wrap around with  % capacity.

  empty:  head == tail
  full:   (tail + 1) % capacity == head      <- so capacity n holds at most
                                                n - 1 items (this matches the
                                                note in the project topic list)

If the queue is full: raise OverflowError("queue overflow") when
auto_grow is False. When auto_grow is True (BFS uses this), double the
capacity and copy the items over in order, starting from head.

If the queue is empty: dequeue raises IndexError("queue underflow").

Big-O for the slides: enqueue and dequeue are O(1) (a grow is O(n) but rare).

Run the tests with:  python3 -m unittest test_rushhour.TestCircularQueue
"""


class CircularQueue:
    def __init__(self, capacity=16, auto_grow=True):
        self.capacity = capacity
        self.auto_grow = auto_grow
        self.data = [None] * capacity
        self.head = 0
        self.tail = 0

    def __len__(self):
        # TODO: number of items currently stored (hint: use % capacity)
        return (self.tail - self.head) % self.capacity
    

    def is_empty(self):
        # TODO
        if self.head == self.tail:
            return True
        else:
            return False
    def is_full(self):
        # TODO
        if (self.tail + 1) % self.capacity == self.head:
            return True
        else:
            return False

    def enqueue(self, item):
        # TODO: handle full (grow or overflow), write at tail, move tail
        if self.is_full():
            print("Queue is full")
            if self.auto_grow:
                self._grow()
            else:
                raise OverflowError("queue overflow")
            
        self.data[self.tail] = item
        self.tail = (self.tail + 1) % self.capacity


    def dequeue(self):
        # TODO: handle empty (underflow), read at head, move head
        if self.is_empty():
            print("Queue is empty")
            raise IndexError("queue underflow")
        item = self.data[self.head]
        self.head = (self.head + 1) % self.capacity
        return item

    def _grow(self):
        # TODO: double capacity, copy items in order, reset head to 0
        self.tail = len(self)
        new_capacity = self.capacity * 2
        new_data = [None] * new_capacity
        for i in range(len(self)):
            new_data[i] = self.data[(self.head + i) % self.capacity]
        self.data = new_data
        self.head = 0
        self.tail = len(self)
        self.capacity = new_capacity
        