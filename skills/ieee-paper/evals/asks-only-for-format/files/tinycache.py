"""A bounded in-memory cache that evicts by recency and expires entries lazily."""
import time
from collections import OrderedDict


class TinyCache:
    def __init__(self, capacity=128, ttl=60.0, clock=time.monotonic):
        self.capacity, self.ttl, self.clock = capacity, ttl, clock
        self._items = OrderedDict()

    def get(self, key, default=None):
        entry = self._items.get(key)
        if entry is None:
            return default
        value, expires = entry
        if self.clock() >= expires:
            del self._items[key]
            return default
        self._items.move_to_end(key)
        return value

    def put(self, key, value):
        self._items[key] = (value, self.clock() + self.ttl)
        self._items.move_to_end(key)
        while len(self._items) > self.capacity:
            self._items.popitem(last=False)
