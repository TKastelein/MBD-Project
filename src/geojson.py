from dataclasses import dataclass
from itertools import chain, pairwise
from typing import Any, Iterable, List, Set

from coordinate import Coordinate, Located, Rectangle, squared_distance
from quadtree import QuadTreeCell
from util import is_approx


def parse_Coordinate(v: Any) -> Coordinate:
    """Parses a 2D coordinate tuple"""
    assert isinstance(v, list)
    long, lat = v
    assert isinstance(long, float)
    assert isinstance(lat, float)

    return (long, lat)


def parse_Coordinates(v: Any) -> List[Coordinate]:
    """Parses a list of 2D coordinate tuples"""
    assert isinstance(v, list)
    return [parse_Coordinate(c) for c in v]


@dataclass(frozen=True)
class Geometry:
    """Geometric shape of a Feature"""

    def coordinates(self) -> Iterable[Coordinate]:
        """Yields all Coordinate tuples that make up this shape"""
        raise NotImplementedError("method not implemented by subclass")

    def __contains__(self, item: Coordinate):
        raise NotImplementedError("method not implemented by subclass")

    @staticmethod
    def parse(v: Any) -> Geometry:
        assert isinstance(v, dict)
        assert "type" in v

        match v["type"]:
            case "Point":
                return Point.parse(v)
            case "LineString":
                return LineString.parse(v)
            case "Polygon":
                return Polygon.parse(v)
            case "MultiPoint":
                return MultiPoint.parse(v)
            case "MultiLineString":
                return MultiLineString.parse(v)
            case "MultiPolygon":
                return MultiPolygon.parse(v)
            case "GeometryCollection":
                return GeometryCollection.parse(v)

        raise SyntaxError(f"invalid type: {v["type"]}")


@dataclass(frozen=True)
class Point(Geometry):
    """Singular 2D point"""

    coord: Coordinate

    def coordinates(self) -> Iterable[Coordinate]:
        yield self.coord

    def __contains__(self, item: Coordinate):
        return item == self.coord

    def __repr__(self) -> str:
        return f"Point({repr(self.coord)})"

    @staticmethod
    def parse(v: Any) -> Point:
        assert isinstance(v, dict)
        assert "type" in v
        assert v["type"] == "Point"
        assert "coordinates" in v

        return Point(parse_Coordinate(v["coordinates"]))


@dataclass(frozen=True)
class LineString(Geometry):
    """Multiple points strung together"""

    coords: List[Coordinate]

    def __post_init__(self):
        assert len(self.coords) >= 2

    def coordinates(self) -> Iterable[Coordinate]:
        yield from self.coords

    def __contains__(self, item: Coordinate):
        for i in range(0, len(self.coords) - 1):
            curr, nxt = self.coords[i], self.coords[i + 1]
            dx, dy = nxt[0] - curr[0], nxt[1] - curr[1]
            fx, fy = (item[0] - curr[0]) / dx, (item[1] - curr[1]) / dy

            if is_approx(fx, fy) and fx >= 0 and fx <= 1:
                return True

        return False

    def __iter__(self):
        return iter(self.coords)

    def __len__(self):
        return len(self.coords)

    def __repr__(self) -> str:
        return f"LineString({repr(self.coords)})"

    @staticmethod
    def parse(v: Any) -> LineString:
        assert isinstance(v, dict)
        assert "type" in v
        assert v["type"] == "LineString"
        assert "coordinates" in v

        return LineString(parse_Coordinates(v["coordinates"]))


def is_left_of_line_segment(p: Coordinate, a: Coordinate, b: Coordinate) -> bool:
    """
    Checks whether P is left of the line segment AB. I.e. whether shooting a ray to the right of P will hit AB.
    """
    px, py = p
    ax, ay = a
    bx, by = b

    if (ay > py) == (by > py):
        return False

    x_intersect = ax + (py - ay) * (bx - ax) / (by - ay)
    return x_intersect > px


@dataclass(frozen=True)
class Polygon(Geometry):
    """Closed 2D area, potentially with holes cut out of it"""

    coords: List[Coordinate]
    cutouts: List[List[Coordinate]]

    def __post_init__(self):
        assert len(self.coords) >= 3
        for cutout in self.cutouts:
            assert len(cutout) >= 4

    def coordinates(self) -> Iterable[Coordinate]:
        yield from self.coords

    def __contains__(self, item: Coordinate):
        # count number of sides to the right
        contains = False

        for curr, nxt in chain(pairwise(self.coords), [(self.coords[-1], self.coords[0])]):
            if is_left_of_line_segment(item, curr, nxt):
                contains = not contains

        for cutout in self.cutouts:
            for curr, nxt in chain(pairwise(cutout), [(cutout[-1], cutout[0])]):
                if is_left_of_line_segment(item, curr, nxt):
                    contains = not contains

        return contains

    def __len__(self):
        return len(self.coords)

    def __repr__(self) -> str:
        return f"Polygon({repr(self.coords)}, {repr(self.cutouts)})"

    @staticmethod
    def parse(v: Any) -> Polygon:
        assert isinstance(v, dict)
        assert "type" in v
        assert v["type"] == "Polygon"
        assert "coordinates" in v
        assert isinstance(v["coordinates"], list)

        # see https://www.rfc-editor.org/info/rfc7946/#section-3.1.6
        coords = parse_Coordinates(v["coordinates"][0])
        assert coords[0] == coords[-1]
        coords.pop()
        cutouts = [parse_Coordinates(c) for c in v["coordinates"][1:]]
        for cutout in cutouts:
            assert cutout[0] == cutout[-1]
            cutout.pop()

        return Polygon(coords, cutouts)


@dataclass(frozen=True)
class MultiPoint(Geometry):
    """A collection of multiple points"""

    points: List[Point]

    def __post_init__(self):
        assert len(self.points) != 0

    def coordinates(self) -> Iterable[Coordinate]:
        for p in self:
            yield from p.coordinates()

    def __contains__(self, item: Coordinate):
        return any(item in p for p in self)

    def __iter__(self):
        return iter(self.points)

    def __len__(self):
        return len(self.points)

    def __repr__(self) -> str:
        return f"MultiPoint({repr(self.points)})"

    @staticmethod
    def parse(v: Any) -> MultiPoint:
        assert isinstance(v, dict)
        assert "type" in v
        assert v["type"] == "MultiPoint"
        assert "coordinates" in v

        return MultiPoint([Point(c) for c in parse_Coordinates(v["coordinates"])])


@dataclass(frozen=True)
class MultiLineString(Geometry):
    """A collection of multiple line strings"""

    line_strings: List[LineString]

    def __post_init__(self):
        assert len(self.line_strings) != 0

    def coordinates(self) -> Iterable[Coordinate]:
        for l in self:
            yield from l.coordinates()

    def __contains__(self, item: Coordinate):
        return any(item in ls for ls in self)

    def __iter__(self):
        return iter(self.line_strings)

    def __len__(self):
        return len(self.line_strings)

    def __repr__(self) -> str:
        return f"MultiLineString({repr(self.line_strings)})"

    @staticmethod
    def parse(v: Any) -> MultiLineString:
        assert isinstance(v, dict)
        assert "type" in v
        assert v["type"] == "MultiLineString"
        assert "coordinates" in v
        assert isinstance(v["coordinates"], list)

        return MultiLineString([LineString(parse_Coordinates(cs)) for cs in v["coordinates"]])


@dataclass(frozen=True)
class MultiPolygon(Geometry):
    """A collection of multiple polygons"""

    polygons: List[Polygon]

    def __post_init__(self):
        assert len(self.polygons) != 0

    def coordinates(self) -> Iterable[Coordinate]:
        for p in self:
            yield from p.coordinates()

    def __contains__(self, item: Coordinate):
        return any(item in p for p in self)

    def __iter__(self):
        return iter(self.polygons)

    def __len__(self):
        return len(self.polygons)

    def __repr__(self) -> str:
        return f"MultiPolygon({repr(self.polygons)})"

    @staticmethod
    def parse(v: Any) -> MultiPolygon:
        assert isinstance(v, dict)
        assert "type" in v
        assert v["type"] == "MultiPolygon"
        assert "coordinates" in v
        assert isinstance(v["coordinates"], list)

        return MultiPolygon(
            [
                Polygon(parse_Coordinates(coords[0]), list(map(parse_Coordinates, coords[1:])))
                for coords in v["coordinates"]
            ]
        )


@dataclass(frozen=True)
class GeometryCollection(Geometry):
    """Union of multiple geometric shapes"""

    geometries: List[Geometry]

    def __post_init__(self):
        assert len(self.geometries) != 0

    def coordinates(self) -> Iterable[Coordinate]:
        for g in self:
            yield from g.coordinates()

    def __contains__(self, item: Coordinate):
        return any(item in g for g in self)

    def __iter__(self):
        return iter(self.geometries)

    def __len__(self):
        return len(self.geometries)

    def __repr__(self) -> str:
        return f"GeometryCollection({repr(self.geometries)})"

    @staticmethod
    def parse(v: Any) -> GeometryCollection:
        assert isinstance(v, dict)
        assert "type" in v
        assert v["type"] == "GeometryCollection"
        assert "geometries" in v
        assert isinstance(v["geometries"], list)

        return GeometryCollection([Geometry.parse(g) for g in v["geometries"]])


@dataclass(frozen=True)
class Feature:
    """Some place or object with a shape"""

    geometry: Geometry
    properties: dict[str, Any]

    def __contains__(self, item: Coordinate):
        return item in self.geometry

    def __repr__(self) -> str:
        return f"Feature({repr(self.geometry)}, {repr(self.properties)})"

    @staticmethod
    def parse(v: Any) -> Feature:
        assert isinstance(v, dict)
        assert "type" in v
        assert v["type"] == "Feature"
        assert "geometry" in v

        return Feature(Geometry.parse(v["geometry"]), v.get("properties", {}))


@dataclass
class FeatureCollection:
    """A collection of features"""

    features: List[Feature]
    qtree: QuadTreeCell[Feature] | None = None

    def __post_init__(self):
        assert len(self.features) != 0

    def __contains__(self, item: Coordinate):
        return any(item in f for f in self)

    # old implementation
    # def feature_at(self, coord:Coordinate) -> Feature|None:
    #     for f in self:
    #         if coord in f:
    #             return f

    #     return None

    def feature_at(self, coord: Coordinate) -> Feature | None:
        if self.qtree is None:  # lazy evaluation
            self.qtree = QuadTreeCell(None, Rectangle((-180, -90), (180, 90)))
            for f in self:
                for c in f.geometry.coordinates():
                    added_to = self.qtree.add(Located(c, f))
                    if len(added_to) > 32:  # split cell when too full
                        added_to.split()

        cell = self.qtree.locate(coord)
        if cell is None:
            return None

        closest: List[Located[Feature]] = []
        min_sq_dist = float("inf")

        for c in chain([cell], cell.donut_around()):
            for loc_feature in c:
                sq_dist = squared_distance(coord, loc_feature.coord)
                if sq_dist < min_sq_dist:
                    closest.clear()
                    closest.append(loc_feature)
                    min_sq_dist = sq_dist
                elif is_approx(sq_dist, min_sq_dist):
                    closest.append(loc_feature)

        for loc in closest:
            if coord in loc.value:
                return loc.value

        return None

    def __iter__(self):
        return iter(self.features)

    def __len__(self):
        return len(self.features)

    def __repr__(self) -> str:
        return f"FeatureCollection({repr(self.features)})"

    @staticmethod
    def parse(v: Any) -> FeatureCollection:
        assert isinstance(v, dict)
        assert "type" in v
        assert v["type"] == "FeatureCollection"
        assert "features" in v

        return FeatureCollection([Feature.parse(f) for f in v["features"]])
