from typing import Tuple

Coordinate = Tuple[float, float]
"""(longitude, latitude pair)"""


def squared_distance(a: Coordinate, b: Coordinate):
    """Computes the square or the Euclidean distance between the two coordinates"""
    dx = a[0] - b[0]
    dy = a[1] - b[1]
    return dx * dx + dy * dy


class Located[T]:
    """Value found at a certain location"""

    __slots__ = ("coord", "value")

    def __init__(self, coord: Coordinate, value: T) -> None:
        self.coord = coord
        self.value = value

    def __repr__(self) -> str:
        return f"Located({repr(self.coord)}, {repr(self.value)})"


class Rectangle:
    """Rectangular bounded area"""

    def __init__(self, sw_corner: Coordinate, ne_corner: Coordinate) -> None:
        self.w, self.s = sw_corner
        self.e, self.n = ne_corner
        self.cx, self.cy = (self.w + self.e) / 2, (self.s + self.n) / 2

    def north_west(self) -> Coordinate:
        """Gives the north-western most point of the Rectangle"""
        return (self.w, self.n)

    def north_center(self) -> Coordinate:
        """Gives the north-center point of the Rectangle"""
        return (self.cx, self.n)

    def north_east(self) -> Coordinate:
        """Gives the north-eastern most point of the Rectangle"""
        return (self.e, self.n)

    def middle_west(self) -> Coordinate:
        """Gives the middle-west point of the Rectangle"""
        return (self.w, self.cy)

    def middle_center(self) -> Coordinate:
        """Gives the exact center of the Rectangle"""
        return (self.cx, self.cy)

    def middle_east(self) -> Coordinate:
        """Gives the middle-east point of the Rectangle"""
        return (self.e, self.cy)

    def south_west(self) -> Coordinate:
        """Gives the south-western most point of the Rectangle"""
        return (self.w, self.s)

    def south_center(self) -> Coordinate:
        """Gives the south-center point of the Rectangle"""
        return (self.cx, self.s)

    def south_east(self) -> Coordinate:
        """Gives the south-eastern most point of the Rectangle"""
        return (self.e, self.s)

    def __contains__(self, item: Coordinate | Located) -> bool:
        if isinstance(item, Located):
            return item.coord in self

        return self.w <= item[0] <= self.e and self.s <= item[1] <= self.n

    def __repr__(self) -> str:
        return f"Rectangle({self.south_west()}, {self.north_east()})"
