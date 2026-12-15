import json

from geojson import FeatureCollection

if __name__ == "__main__":
    with open("datasets/countries.geojson") as f:
        obj = json.load(f)
        print(FeatureCollection.parse(obj))
