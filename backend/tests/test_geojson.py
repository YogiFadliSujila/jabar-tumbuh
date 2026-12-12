"""Shape checks for the committed West Java GeoJSON."""

import json
from pathlib import Path

from app.ingestion.manifest import load_regions

ROOT = Path(__file__).resolve().parents[2]
GEOJSON = ROOT / "frontend" / "public" / "geojson" / "jabar-kabkota.geojson"


def test_geojson_has_27_matching_regions() -> None:
    payload = json.loads(GEOJSON.read_text(encoding="utf-8"))
    features = payload["features"]
    regions = {region.kode for region in load_regions().regions}

    assert len(features) == 27
    codes = {int(feature["properties"]["kode"]) for feature in features}
    assert codes == regions
    assert all(
        feature["properties"]["name"] == str(feature["properties"]["kode"]) for feature in features
    )
