"""Convert the Census 2024 cartographic county boundaries (1:20,000,000) in
data_raw into a small GeoJSON file the website draws its map from.

Run from the project folder:  python scripts/build_county_shapes.py
Needs the pyshp package (a dev dependency only; the website does not import it).
"""

from pathlib import Path
import io
import json
import zipfile

import shapefile  # pyshp

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data_raw" / "cb_2024_us_county_20m.zip"
OUT = ROOT / "data_clean" / "counties_20m.geojson"


def rounded(obj, places=3):
    """Round every coordinate to about 100 m, which is plenty for a national map."""
    if isinstance(obj, (list, tuple)):
        return [rounded(o, places) for o in obj]
    return round(obj, places)


with zipfile.ZipFile(SRC) as zf:
    files = {ext: io.BytesIO(zf.read(f"cb_2024_us_county_20m.{ext}")) for ext in ("shp", "shx", "dbf")}

reader = shapefile.Reader(shp=files["shp"], shx=files["shx"], dbf=files["dbf"])
features = []
for rec in reader.iterShapeRecords():
    geom = rec.shape.__geo_interface__
    features.append({
        "type": "Feature",
        "id": rec.record["GEOID"],
        "properties": {"name": rec.record["NAME"]},
        "geometry": {"type": geom["type"], "coordinates": rounded(geom["coordinates"])},
    })

OUT.parent.mkdir(exist_ok=True)
OUT.write_text(json.dumps({"type": "FeatureCollection", "features": features}, separators=(",", ":")))
print(f"Saved {OUT.relative_to(ROOT)}: {len(features):,} counties, {OUT.stat().st_size / 1e6:.1f} MB")
