import sys
from collections.abc import Iterator


def solve(tokens: Iterator[bytes]) -> str:
    """Return the output for one input. Read tokens with next(tokens)."""
    raise NotImplementedError("Implement the solution for your problem.")


if __name__ == "__main__":
    tokens = iter(sys.stdin.buffer.read().split())
    print(solve(tokens))
