from dataclasses import dataclass
from typing import Iterable


def is_approx(a: float, b: float, tol=0.001) -> bool:
    return abs(a - b) <= tol


def mean(xs: Iterable[float]) -> float:
    n = 0
    sum = 0

    for x in xs:
        n += 1
        sum += x

    return sum / n


@dataclass
class Range:
    lower: float
    upper: float

    def __contains__(self, item: float):
        return self.lower <= item <= self.upper
