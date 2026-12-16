from typing import Iterable, Iterator, Set

from coordinate import Coordinate, Rectangle, Located


class QuadTreeCellChildren[T]:
    __slots__ = ("nw", "ne", "sw", "se")

    def __init__(self, nw: QuadTreeCell[T], ne: QuadTreeCell[T], sw: QuadTreeCell[T], se: QuadTreeCell[T]) -> None:
        self.nw = nw
        self.ne = ne
        self.sw = sw
        self.se = se

    def __iter__(self):
        yield from self.nw
        yield from self.ne
        yield from self.sw
        yield from self.se

    def cells(self) -> Iterator[QuadTreeCell[T]]:
        """Yields all four quadrant cells"""
        yield self.nw
        yield self.ne
        yield self.sw
        yield self.se

    def __len__(self):
        return len(self.nw) + len(self.ne) + len(self.sw) + len(self.se)

    def add(self, element: Located[T], /) -> QuadTreeCell[T]:
        if element in self.nw.bounds:
            return self.nw.add(element)
        elif element in self.ne.bounds:
            return self.ne.add(element)
        elif element in self.sw.bounds:
            return self.sw.add(element)
        elif element in self.se.bounds:
            return self.se.add(element)

        raise ValueError("value out of bounds")

    def update(self, *s: Iterable[Located[T]]):
        for values in s:
            for v in values:
                self.add(v)

    def locate(self, coord: Coordinate) -> QuadTreeCell[T] | None:
        if coord in self.nw.bounds:
            return self.nw.locate(coord)
        elif coord in self.ne.bounds:
            return self.ne.locate(coord)
        elif coord in self.sw.bounds:
            return self.sw.locate(coord)
        elif coord in self.se.bounds:
            return self.se.locate(coord)

        return None

    def __repr__(self) -> str:
        return f"QTNodeChildren({repr(self.nw)}, {repr(self.ne)}, {repr(self.sw)}, {repr(self.se)})"


class QuadTreeCell[T]:
    __slots__ = ("parent", "bounds", "children")

    def __init__(
        self,
        parent: QuadTreeCell[T] | None,
        bounds: Rectangle,
        children: Set[Located[T]] | QuadTreeCellChildren[T] | None = None,
    ) -> None:
        self.parent = parent
        self.bounds = bounds
        self.children = set[Located[T]]() if children is None else children

    def __iter__(self):
        return iter(self.children)

    def leaves(self) -> Iterator[QuadTreeCell[T]]:
        """Yields all leaf nodes/cells"""
        if isinstance(self.children, QuadTreeCellChildren):
            for c in self.children.cells():
                yield from c.leaves()
        else:
            yield self

    def __len__(self):
        return len(self.children)

    def depth(self):
        """Gives the maximum depth, i.e. the distance to the furthest leaf node farthest"""
        if isinstance(self.children, set):
            return 0
        else:
            return 1 + max(
                self.children.nw.depth(), self.children.ne.depth(), self.children.se.depth(), self.children.sw.depth()
            )

    def add(self, value: Located[T]) -> QuadTreeCell[T]:
        """Adds the given value to the appropriate leaf node, returning that node"""
        return self.children.add(value) or self

    def update(self, values: Iterable[Located[T]]):
        """Adds all values from the given Iterable to the appropriate leaf nodes"""
        self.children.update(values)

    def split(self):
        """Subdivides this cell into four quadrants"""
        assert isinstance(self.children, set)

        values = self.children
        self.children = QuadTreeCellChildren(
            QuadTreeCell(self, Rectangle(self.bounds.middle_west(), self.bounds.north_center())),
            QuadTreeCell(self, Rectangle(self.bounds.middle_center(), self.bounds.north_east())),
            QuadTreeCell(self, Rectangle(self.bounds.south_west(), self.bounds.middle_center())),
            QuadTreeCell(self, Rectangle(self.bounds.south_center(), self.bounds.middle_east())),
        )
        self.children.update(values)

    def locate(self, coord: Coordinate) -> QuadTreeCell[T] | None:
        """Finds the leaf node whose bounds contain the given coordinate"""
        if isinstance(self.children, QuadTreeCellChildren):
            return self.children.locate(coord)
        elif coord in self.bounds:
            return self

        return None

    def north_edge(self) -> Iterator[QuadTreeCell[T]]:
        """Yields all leaf nodes along the cell's northern edge"""
        if isinstance(self.children, QuadTreeCellChildren):
            yield from self.children.nw.north_edge()
            yield from self.children.ne.north_edge()
        else:
            yield self

    def east_edge(self) -> Iterator[QuadTreeCell[T]]:
        """Yields all leaf nodes along the cell's eastern edge"""
        if isinstance(self.children, QuadTreeCellChildren):
            yield from self.children.ne.east_edge()
            yield from self.children.se.east_edge()
        else:
            yield self

    def south_edge(self) -> Iterator[QuadTreeCell[T]]:
        """Yields all leaf nodes along the cell's southern edge"""
        if isinstance(self.children, QuadTreeCellChildren):
            yield from self.children.se.south_edge()
            yield from self.children.sw.south_edge()
        else:
            yield self

    def west_edge(self) -> Iterator[QuadTreeCell[T]]:
        """Yields all leaf nodes along the cell's western edge"""
        if isinstance(self.children, QuadTreeCellChildren):
            yield from self.children.sw.west_edge()
            yield from self.children.nw.west_edge()
        else:
            yield self

    def north_cell(self) -> QuadTreeCell[T] | None:
        """Finds the cell directly to the north of this one, that is greater or equal in size"""
        # base case: root node
        if self.parent is None:
            return None

        # has sibling north of self
        assert isinstance(self.parent.children, QuadTreeCellChildren)
        if self == self.parent.children.sw:
            return self.parent.children.nw
        elif self == self.parent.children.se:
            return self.parent.children.ne

        # self is on north edge
        north_of_parent = self.parent.north_cell()
        if north_of_parent is None:
            return None
        elif isinstance(north_of_parent.children, set):
            return north_of_parent
        elif self == self.parent.children.nw:
            return north_of_parent.children.sw
        elif self == self.parent.children.ne:
            return north_of_parent.children.se

    def east_cell(self) -> QuadTreeCell[T] | None:
        """Finds the cell directly to the east of this one, that is greater or equal in size"""
        # base case: root node
        if self.parent is None:
            return None

        # has sibling east of self
        assert isinstance(self.parent.children, QuadTreeCellChildren)
        if self == self.parent.children.nw:
            return self.parent.children.ne
        elif self == self.parent.children.sw:
            return self.parent.children.se

        # self is on east edge
        east_of_parent = self.parent.east_cell()
        if east_of_parent is None:
            return None
        elif isinstance(east_of_parent.children, set):
            return east_of_parent
        elif self == self.parent.children.ne:
            return east_of_parent.children.nw
        elif self == self.parent.children.se:
            return east_of_parent.children.sw

    def south_cell(self) -> QuadTreeCell[T] | None:
        """Finds the cell directly to the south of this one, that is greater or equal in size"""
        # base case: root node
        if self.parent is None:
            return None

        # has sibling south of self
        assert isinstance(self.parent.children, QuadTreeCellChildren)
        if self == self.parent.children.nw:
            return self.parent.children.sw
        elif self == self.parent.children.ne:
            return self.parent.children.se

        # self is on south edge
        south_of_parent = self.parent.south_cell()
        if south_of_parent is None:
            return None
        elif isinstance(south_of_parent.children, set):
            return south_of_parent
        elif self == self.parent.children.sw:
            return south_of_parent.children.nw
        elif self == self.parent.children.se:
            return south_of_parent.children.ne

    def west_cell(self) -> QuadTreeCell[T] | None:
        """Finds the cell directly to the west of this one, that is greater or equal in size"""
        # base case: root node
        if self.parent is None:
            return None

        # has sibling west of self
        assert isinstance(self.parent.children, QuadTreeCellChildren)
        if self == self.parent.children.ne:
            return self.parent.children.nw
        elif self == self.parent.children.se:
            return self.parent.children.sw

        # self is on west edge
        west_of_parent = self.parent.west_cell()
        if west_of_parent is None:
            return None
        elif isinstance(west_of_parent.children, set):
            return west_of_parent
        elif self == self.parent.children.nw:
            return west_of_parent.children.ne
        elif self == self.parent.children.sw:
            return west_of_parent.children.se

    def donut_around(self) -> Iterator[QuadTreeCell[T]]:
        """Yields all leaf nodes in a rectangular shape (including corners) around this one"""

        n_cells = self.north_edge()
        n_cells_next = next(n_cells)
        if n_cells_next:
            nw_corner = n_cells_next.west_cell()
            if nw_corner is not None:
                yield nw_corner
            yield n_cells_next
            yield from n_cells

        e_cells = self.east_edge()
        e_cells_next = next(e_cells)
        if e_cells_next:
            ne_corner = e_cells_next.north_cell()
            if ne_corner is not None:
                yield ne_corner
            yield e_cells_next
            yield from e_cells

        s_cells = self.south_edge()
        s_cells_next = next(s_cells)
        if s_cells_next:
            se_corner = s_cells_next.east_cell()
            if se_corner is not None:
                yield se_corner
            yield s_cells_next
            yield from s_cells

        w_cells = self.west_edge()
        w_cells_next = next(w_cells)
        if w_cells_next:
            sw_corner = w_cells_next.south_cell()
            if sw_corner is not None:
                yield sw_corner
            yield w_cells_next
            yield from w_cells

    def __repr__(self) -> str:
        return f"QTNode({repr(self.bounds)}, {repr(self.children)})"
