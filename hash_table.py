"""YOUR PART: a hash table written from scratch (no dict, no set).

Keys are strings (board states, 36 characters). We use it in BFS as the
"visited" table: state -> (parent_state, move).

Plan (separate chaining):
  - self.buckets is a list of `capacity` slots; each slot is None or a list
    of [key, value] pairs. Two different keys that land in the same slot just
    share that list (that is a "collision").
  - hash function: turn the string into a number, e.g.
        h = 0
        for ch in key:
            h = h * 31 + ord(ch)
    then use  h % capacity  as the slot index.
  - when size / capacity gets bigger than max_load, double the capacity and
    re-insert every pair (a "resize"), so chains stay short.

Big-O to put in the slides: put/get/contains are O(1) on average,
O(n) worst case (everything in one chain). Resize is O(n) but rare.

Run the tests with:  python3 -m unittest test_rushhour.TestHashTable
"""


class HashTable:
    def __init__(self, capacity=64, max_load=0.75):
        self.capacity = capacity
        self.max_load = max_load
        self.buckets = [None] * capacity
        self.size = 0
        # For the empirical check later: count key comparisons.
        self.probes = 0
        self.lookups = 0

    def __len__(self):
        return self.size

    def load_factor(self):
        # TODO: return size / capacity
        return self.size / self.capacity

    def _index(self, key):
        # TODO: hash the string and return a slot number 0..capacity-1
        h = 0
        for ch in key:
            h = h * 31 + ord(ch)
        return h % self.capacity

    

    def put(self, key, value):
        # TODO: if key already exists, overwrite its value.
        #       otherwise append [key, value] to its bucket, size += 1,
        #       and resize if the load factor is now too high.
        index = self._index(key)
        if self.buckets[index] is None:
            self.buckets[index] = []
            self.buckets[index].append([key, value])
            self.size += 1
        else:
            for pair in self.buckets[index]:
                if pair[0] == key:
                    pair[1] = value
                    return
            self.buckets[index].append([key, value])
            self.size += 1
        if self.load_factor() > self.max_load:
            self._resize(self.capacity * 2)

    def get(self, key, default=None):
        # TODO: return the value for key, or `default` if it is not there.
        index = self._index(key)
        if self.buckets[index] is None:
            return default
        for pair in self.buckets[index]:
            if pair[0] == key:
                return pair[1]
        return default

    def contains(self, key):
        # TODO: True if key is in the table, else False.
        index = self._index(key)
        if self.buckets[index] is None:
            return False
        for pair in self.buckets[index]:
            if pair[0] == key:
                return True
        return False
    

    def _resize(self, new_capacity):
        # TODO: make a new bucket list and re-insert every existing pair.
        #       (indexes change because capacity changed!)
        old_buckets = self.buckets
        self.capacity = new_capacity
        self.buckets = [None] * new_capacity
        self.size = 0
        for bucket in old_buckets:
            if bucket is not None:
                for pair in bucket:
                    self.put(pair[0], pair[1])
                    
