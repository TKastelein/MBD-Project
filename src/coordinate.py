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

    def __init__(self, coord: Coordinate, value: T) -> None:
        self.coord = coord
        self.value = value

    def __repr__(self) -> str:
        return f"Located({repr(self.coord)}, {repr(self.value)})"


class Rectangle:
    """Rectangular bounded area"""

    def __init__(self, sw_corner: Coordinate, ne_corner: Coordinate) -> None:
        self.sw_corner = sw_corner
        self.ne_corner = ne_corner

    def _center(self) -> float:
        # horizontal center
        return (self.sw_corner[0] + self.ne_corner[0]) / 2

    def _middle(self) -> float:
        # vertical middle
        return (self.sw_corner[1] + self.ne_corner[1]) / 2

    def north_west(self) -> Coordinate:
        """Gives the north-western most point of the Rectangle"""
        return (self.sw_corner[0], self.ne_corner[1])

    def north_center(self) -> Coordinate:
        """Gives the north-center point of the Rectangle"""
        return (self._center(), self.ne_corner[1])

    def north_east(self) -> Coordinate:
        """Gives the north-eastern most point of the Rectangle"""
        return self.ne_corner

    def middle_west(self) -> Coordinate:
        """Gives the middle-west point of the Rectangle"""
        return (self.sw_corner[0], self._middle())

    def middle_center(self) -> Coordinate:
        """ "Gives the exact center of the Rectangle"""
        return (self._center(), self._middle())

    def middle_east(self) -> Coordinate:
        """Gives the middle-east point of the Rectangle"""
        return (self.ne_corner[0], self._middle())

    def south_west(self) -> Coordinate:
        """Gives the south-western most point of the Rectangle"""
        return self.sw_corner

    def south_center(self) -> Coordinate:
        """Gives the south-center point of the Rectangle"""
        return (self._center(), self.sw_corner[1])

    def south_east(self) -> Coordinate:
        """Gives the south-eastern most point of the Rectangle"""
        return (self.ne_corner[0], self.sw_corner[1])

    def __contains__(self, item: Coordinate | Located):
        if isinstance(item, Located):
            return item.coord in self

        return (
            item[0] >= self.sw_corner[0]
            and item[1] >= self.sw_corner[1]
            and item[0] <= self.ne_corner[0]
            and item[1] <= self.ne_corner[1]
        )

    def __repr__(self) -> str:
        return f"Rectangle({self.sw_corner}, {self.ne_corner})"
