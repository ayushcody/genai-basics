"""Retry with exponential backoff and jitter. (Chapter 10)

Shows: retrying only transient errors, waiting longer each time, adding random
jitter, and giving up after a fixed number of attempts. No dependencies.

Use it around any API call:
    answer = retry(lambda: client.chat.completions.create(...))
"""

import random
import time


class TransientError(Exception):
    """An error worth retrying: rate limit, timeout, temporary server error."""


def retry(fn, attempts=4, base_delay=1.0, retry_on=(TransientError,), sleep=time.sleep):
    """Call fn(); on a retryable error wait base_delay * 2**n plus jitter, then retry.

    Errors not listed in retry_on are raised immediately. After the last
    attempt the final error is raised.
    """
    for attempt in range(attempts):
        try:
            return fn()
        except retry_on:
            if attempt == attempts - 1:
                raise
            delay = base_delay * (2 ** attempt) + random.uniform(0, base_delay / 2)
            sleep(delay)


if __name__ == "__main__":
    calls = {"n": 0}

    def flaky():
        calls["n"] += 1
        if calls["n"] < 3:
            raise TransientError("rate limited")
        return "ok"

    print(retry(flaky, base_delay=0.1), "after", calls["n"], "calls")
