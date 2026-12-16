import json
from typing import Any, Callable
from random import randrange
import time

from coordinate import Coordinate
from geojson import FeatureCollection
from util import is_approx, mean

with open("datasets/countries.geojson") as f:
    obj = json.load(f)
    fc = FeatureCollection.parse(obj)


def time_funct(f: Callable[[Coordinate], Any | None], n=10000) -> float:
    start = time.time()

    for i in range(0, n):
        c = random_coordinate()
        at_c = f(c)
        # print(c, at_c)

    end = time.time()

    return (end - start) / n


def random_coordinate() -> Coordinate:
    return (randrange(-180, 180), randrange(-90, 90))


if __name__ == "__main__":
    print("v2", time_funct(fc.feature_at))
