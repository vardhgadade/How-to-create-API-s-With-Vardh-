# rate_limiter.py

# Used to get the current timestamp in seconds
import time

# defaultdict automatically creates default values for new keys
from collections import defaultdict


class TokenBucket:
    """
    Token Bucket Rate Limiter

    capacity:
        Maximum number of tokens a bucket can hold.

    refill_rate:
        Number of tokens added to the bucket every second.

    Example:
        capacity = 10
        refill_rate = 2

        Means:
        - Bucket can hold at most 10 tokens.
        - 2 new tokens are added every second.
    """

    def __init__(self, capacity: int, refill_rate: float):
        """
        Initialize the token bucket.

        Args:
            capacity (int):
                Maximum tokens allowed in the bucket.

            refill_rate (float):
                Tokens added per second.
        """

        # Maximum size of bucket
        self.capacity = capacity

        # Tokens added per second
        self.refill_rate = refill_rate

        """
        Stores available tokens for each user/key.

        defaultdict(lambda: capacity)

        If a key is accessed for the first time,
        it automatically gets 'capacity' tokens.

        Example:

        self.tokens["user1"]

        Output:
            10   (if capacity=10)

        Internal state:
            {
                "user1": 10
            }
        """
        self.tokens = defaultdict(lambda: capacity)

        """
        Stores the last refill timestamp for each key.

        defaultdict(time.time)

        When a new key is accessed,
        current timestamp is automatically stored.

        Example:

            self.last_refill["user1"]

        Output:
            1753031000.52

        Internal state:
            {
                "user1": 1753031000.52
            }
        """
        self.last_refill = defaultdict(time.time)

    def allow_request(self, key: str) -> bool:
        """
        Check whether a request is allowed.

        Args:
            key:
                Unique identifier.

                Can be:
                    - User ID
                    - API Key
                    - IP Address

        Returns:
            True  -> Request allowed
            False -> Rate limit exceeded
        """

        # Current timestamp
        now = time.time()

        """
        Calculate how much time has passed
        since the last refill.

        Example:

            last_refill = 100
            now = 105

            elapsed = 5 seconds
        """
        elapsed = now - self.last_refill[key]

        """
        Calculate how many tokens should be added.

        Formula:

            refill_tokens = elapsed_time × refill_rate

        Example:

            elapsed = 5 sec
            refill_rate = 2 tokens/sec

            refill = 10 tokens
        """
        refill = elapsed * self.refill_rate

        """
        Refill the bucket.

        Example:

            current_tokens = 4
            refill = 8

            4 + 8 = 12

        But bucket capacity is 10.

        So:

            min(10, 12)

        Result:

            tokens = 10

        Bucket can never exceed capacity.
        """
        self.tokens[key] = min(
            self.capacity,
            self.tokens[key] + refill
        )

        """
        Update last refill timestamp.

        Example:

            old = 100
            now = 105

            last_refill = 105
        """
        self.last_refill[key] = now

        """
        Check if at least 1 token exists.

        Each request consumes exactly 1 token.
        """
        if self.tokens[key] >= 1:

            """
            Consume one token.

            Example:

                tokens = 5

            After request:

                tokens = 4
            """
            self.tokens[key] -= 1

            # Request allowed
            return True

        # No tokens left -> reject request
        return False


# --------------------------------------------------
# Example Usage
# --------------------------------------------------

if __name__ == "__main__":

    """
    Create a bucket:

    Capacity = 5 tokens
    Refill Rate = 1 token/sec

    Meaning:
        User can make 5 immediate requests.
        Then must wait for tokens to refill.
    """

    bucket = TokenBucket(
        capacity=5,
        refill_rate=1
    )

    user = "192.168.1.10"

    print("Sending 7 requests...\n")

    for i in range(7):

        if bucket.allow_request(user):
            print(f"Request {i+1}: Allowed ✅")
        else:
            print(f"Request {i+1}: Blocked ❌")

    """
    Output:

    Request 1: Allowed
    Request 2: Allowed
    Request 3: Allowed
    Request 4: Allowed
    Request 5: Allowed
    Request 6: Blocked
    Request 7: Blocked
    """

    print("\nWaiting 3 seconds...\n")

    time.sleep(3)

    """
    After 3 seconds:

        refill_rate = 1 token/sec

        New tokens added:

            3 × 1 = 3 tokens
    """

    for i in range(3):

        if bucket.allow_request(user):
            print(f"New Request {i+1}: Allowed ✅")
        else:
            print(f"New Request {i+1}: Blocked ❌")