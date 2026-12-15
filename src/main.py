import json

from geojson import FeatureCollection

if __name__ == "__main__":
    p = (6.855859, 52.238722)  # UT campus

    with open("datasets/countries.geojson") as f:
        obj = json.load(f)
        fc = FeatureCollection.parse(obj)
        for f in fc:
            if p in f:
                print(f.properties["name"])
