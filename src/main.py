import json
from typing import Callable, Set
from itertools import chain
from random import randrange
import time

from coordinate import Coordinate, Located, Rectangle, squared_distance
from geojson import FeatureCollection
from quadtree import QuadTreeCell
from util import is_approx, mean

with open("datasets/countries.geojson") as f:
    obj = json.load(f)
    fc = FeatureCollection.parse(obj)
    countries = {f.properties["ISO3166-1-Alpha-3"]: f for f in fc}


def find_country_v1(coord: Coordinate) -> str | None:
    for code, feature in countries.items():
        if coord in feature:
            return code

    return None


SPLIT_BOUND = 32
qtree: QuadTreeCell[str] = QuadTreeCell(None, Rectangle((-180, -90), (180, 90)))
for code, feature in countries.items():
    for c in feature.geometry.coordinates():
        added_to = qtree.add(Located(c, code))
        if len(added_to) > SPLIT_BOUND:
            added_to.split()
print("depth =", qtree.depth())
print("avg len =", mean(map(len, qtree.leaves())))


def find_country_v2(coord: Coordinate) -> str | None:
    cell = qtree.locate(coord)
    if cell is None:
        return None

    closest: Set[Located[str]] = set()
    min_sq_dist = float("inf")

    for c in chain([cell], cell.donut_around()):
        for p in c:
            sq_dist = squared_distance(coord, p.coord)
            if sq_dist < min_sq_dist:
                closest, min_sq_dist = {p}, sq_dist
            elif is_approx(sq_dist, min_sq_dist):
                closest.add(p)

    for loc in closest:
        if coord in countries[loc.value]:
            return loc.value

    return None


def time_funct(f: Callable[[Coordinate], str | None], n=1000) -> float:
    start = time.time()

    for i in range(0, n):
        if i % 100 == 0:
            print(i)
        p = random_coordinate()
        code = f(p)

    end = time.time()

    return (end - start) / n


def random_coordinate() -> Coordinate:
    return (randrange(-180, 180), randrange(-90, 90))


if __name__ == "__main__":
    print("v1", time_funct(find_country_v1))
    print("v2", time_funct(find_country_v2))
