"""Custom Statistical Utility Module.

Provides reusable functions for calculating arithmetic mean and
standard deviation from numeric sequences.
"""

import math
from typing import Sequence


def mean(numbers: Sequence[float]) -> float:
    """Return the arithmetic mean of a non-empty sequence of numbers."""
    if not numbers:
        raise ValueError("Cannot calculate mean of an empty dataset.")
    return sum(numbers) / len(numbers)


def standard_deviation(numbers: Sequence[float], sample: bool = False) -> float:
    """Return the standard deviation of a non-empty sequence of numbers.

    Uses population standard deviation by default (N). Set sample=True
    to compute sample standard deviation (N - 1).
    """
    if not numbers:
        raise ValueError("Cannot calculate standard deviation of an empty dataset.")
    if sample and len(numbers) < 2:
        raise ValueError("Sample standard deviation requires at least two numbers.")

    avg = mean(numbers)
    divisor = len(numbers) - 1 if sample else len(numbers)
    variance = sum((x - avg) ** 2 for x in numbers) / divisor
    return math.sqrt(variance)
