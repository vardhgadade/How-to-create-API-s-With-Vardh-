import time
from collections import defaultdict


class LeakyBucket:
    def __init__(self, capacity: int, leak_rate: float):

        # Maximum requests allowed in bucket
        self.capacity = capacity

        # Requests processed per second
        self.leak_rate = leak_rate

        # Current queued requests per client
        self.requests = defaultdict(float)

        # Last leak time per client
        self.last_leak = defaultdict(time.time)

    def allow_request(self, key: str) -> bool:

        now = time.time()

        # Time since last request
        elapsed = now - self.last_leak[key]

        # Calculate leaked requests
        leaked = elapsed * self.leak_rate

        # Remove leaked requests
        self.requests[key] = max(
            0,
            self.requests[key] - leaked
        )

        # Update timestamp
        self.last_leak[key] = now

        # If bucket has space, accept request
        if self.requests[key] < self.capacity:
            self.requests[key] += 1
            return True

        # Bucket full
        return False