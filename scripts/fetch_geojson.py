#!/usr/bin/env python
"""Fetch and normalize the official BIG district boundaries for West Java.

Source: Badan Informasi Geospasial (BIG), ArcGIS service "BATAS_KABKOTA_AR".
The output is simplified for web display, not a legal boundary. See
``frontend/public/geojson/SOURCE.md``.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.ingestion.manifest import load_regions  # noqa: E402

OUTPUT = ROOT / "frontend" / "public" / "geojson" / "jabar-kabkota.geojson"
URL = (
    "https://geoservices.big.go.id/rbi/rest/services/"
    "BATASWILAYAH/BATAS_KABKOTA_AR/MapServer/0/query"
)


def main() -> int:
    regions = {region.kode: region.nama for region in load_regions().regions}
    params = {
        "where": "KDPKAB LIKE '32.%'",
        "outFields": "NAMOBJ,WADMKK,KDPKAB",
        "returnGeometry": "true",
        "f": "geojson",
        "outSR": "4326",
        "geometryPrecision": "4",
        "maxAllowableOffset": "0.005",
    }
    response = httpx.get(URL, params=params, timeout=120)
    response.raise_for_status()
    payload = response.json()
    features = payload.get("features", [])
    if len(features) != 27:
        raise RuntimeError(f"Expected 27 features, got {len(features)}")
    for feature in features:
        props = feature["properties"]
        code = int(str(props["KDPKAB"]).replace(".", ""))
        if code not in regions:
            raise RuntimeError(f"Unknown region code in GeoJSON: {code}")
        props["kode"] = code
        props["name"] = str(code)
        props["nama"] = regions[code]
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(
        json.dumps(payload, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    print(f"Wrote {OUTPUT} ({OUTPUT.stat().st_size} bytes, {len(features)} features)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
