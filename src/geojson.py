from typing import Any, Iterable, List, Tuple

Coordinate = Tuple[float, float]


def parse_Coordinate(v: Any) -> Coordinate:
    assert isinstance(v, list)
    long, lat = v
    assert isinstance(long, float)
    assert isinstance(lat, float)

    return (long, lat)


def parse_Coordinates(v: Any) -> Iterable[Coordinate]:
    assert isinstance(v, list)
    return map(parse_Coordinate, v)


class Geometry:
    def __init__(self) -> None:
        pass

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


class Point(Geometry):
    def __init__(self, coord: Coordinate) -> None:
        super().__init__()
        self.coord = coord

    def __repr__(self) -> str:
        return f"Point({repr(self.coord)})"

    @staticmethod
    def parse(v: Any) -> Point:
        assert isinstance(v, dict)
        assert "type" in v
        assert v["type"] == "Point"
        assert "coordinates" in v

        return Point(parse_Coordinate(v["type"]))


class LineString(Geometry):
    def __init__(self, coords: Iterable[Coordinate]) -> None:
        super().__init__()
        self.coords = list(coords)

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


class Polygon(Geometry):
    def __init__(self, coords: Iterable[Coordinate], cutouts: Iterable[Iterable[Coordinate]] = []) -> None:
        super().__init__()
        self.coords = list(coords)
        self.cutouts = [list(c) for c in cutouts]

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

        return Polygon(parse_Coordinates(v["coordinates"][0]), map(parse_Coordinates, v["coordinates"][1:]))


class MultiPoint(Geometry):
    def __init__(self, points: Iterable[Point]) -> None:
        super().__init__()
        self.points = list(points)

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

        return MultiPoint(map(Point, parse_Coordinates(v["coordinates"])))


class MultiLineString(Geometry):
    def __init__(self, lines: Iterable[LineString]) -> None:
        super().__init__()
        self.lines = list(lines)

    def __iter__(self):
        iter(self.lines)

    def __len__(self):
        return len(self.lines)

    def __repr__(self) -> str:
        return f"MultiLineString({repr(self.lines)})"

    @staticmethod
    def parse(v: Any) -> MultiLineString:
        assert isinstance(v, dict)
        assert "type" in v
        assert v["type"] == "MultiLineString"
        assert "coordinates" in v
        assert isinstance(v["coordinates"], list)

        return MultiLineString(LineString(parse_Coordinates(c)) for c in v["coordinates"])


class MultiPolygon(Geometry):
    def __init__(self, polygons: Iterable[Polygon]) -> None:
        super().__init__()
        self.polygons = list(polygons)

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
            Polygon(parse_Coordinates(coords[0]), map(parse_Coordinates, coords[1:])) for coords in v["coordinates"]
        )


class GeometryCollection(Geometry):
    def __init__(self, geometries: Iterable[Geometry]) -> None:
        super().__init__()
        self.geometries = list(geometries)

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

        return GeometryCollection(map(Geometry.parse, v["geometries"]))


class Feature:
    def __init__(self, geometry: Geometry, properties: dict) -> None:
        self.geometry = geometry
        self.properties = properties

    def __repr__(self) -> str:
        return f"Feature({repr(self.geometry)}, {repr(self.properties)})"

    @staticmethod
    def parse(v: Any) -> Feature:
        assert isinstance(v, dict)
        assert "type" in v
        assert v["type"] == "Feature"
        assert "geometry" in v

        return Feature(Geometry.parse(v["geometry"]), v.get("properties", {}))


class FeatureCollection:
    def __init__(self, features: Iterable[Feature]) -> None:
        self.features = list(features)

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

        return FeatureCollection(map(Feature.parse, v["features"]))
