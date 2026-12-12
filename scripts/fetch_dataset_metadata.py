#!/usr/bin/env python
"""Fetch dataset-level metadata for the 22 Galura datasets.

The portal has no per-dataset license field; this script records producer,
classification, validation status, and last update date so the site-wide
Ketentuan Penggunaan can be applied with evidence.
"""

from __future__ import annotations

import argparse
import json
import logging
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml
from curl_cffi import requests

ROOT = Path(__file__).resolve().parents[1]
logger = logging.getLogger("fetch_dataset_metadata")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=ROOT / "config" / "datasets.yaml")
    parser.add_argument(
        "--output-json",
        type=Path,
        default=ROOT / "notebooks" / "dataset_metadata.json",
    )
    parser.add_argument(
        "--output-md",
        type=Path,
        default=ROOT / "notebooks" / "dataset_metadata.md",
    )
    parser.add_argument("--min-interval", type=float, default=0.5)
    return parser.parse_args(argv)


def render_markdown(records: list[dict[str, Any]], generated_at: str) -> str:
    lines = [
        "# Metadata Dataset Galura",
        "",
        f"Dibuat: {generated_at}; sumber endpoint `/api/datasets/{{slug}}`.",
        "Tidak ada field lisensi per dataset; berlaku Ketentuan Penggunaan portal "
        "(non-komersial, atribusi).",
        "",
        "| Dataset | Produsen | Klasifikasi | Status | Skor | Diperbarui | Lisensi |",
        "|---|---|---|---|---|---|---|",
    ]
    for record in records:
        lines.append(
            f"| {record['key']} | {record['organisasi_name']} | {record['klasifikasi']} | "
            f"{record['validate']} | {record['data_score_status']} | "
            f"{record['mdate'][:10]} | tidak ada field |"
        )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    args = parse_args(argv)
    manifest = yaml.safe_load(args.manifest.read_text(encoding="utf-8"))
    session = requests.Session(impersonate="chrome")
    records: list[dict[str, Any]] = []

    for dataset in manifest["datasets"]:
        url = f"https://galura.jabarprov.go.id/api/datasets/{dataset['slug']}"
        response = session.get(url, timeout=30)
        if response.status_code != 200:
            logger.error("%s: HTTP %s", dataset["key"], response.status_code)
            return 1
        payload = response.json()
        data = payload.get("data", {})
        records.append(
            {
                "key": dataset["key"],
                "slug": dataset["slug"],
                "name": data.get("name"),
                "organisasi_name": data.get("organisasi_name"),
                "klasifikasi": data.get("klasifikasi"),
                "kategori": data.get("kategori"),
                "data_tetap": data.get("data_tetap"),
                "data_score_status": data.get("data_score_status"),
                "validate": data.get("validate"),
                "mdate": data.get("mdate"),
                "cdate": data.get("cdate"),
                "topik_name": data.get("topik_name"),
                "nama_wilayah": data.get("nama_wilayah"),
                "count_download_opendata": data.get("count_download_opendata"),
                "tags": data.get("tags"),
                "license": data.get("license"),
            }
        )
        logger.info("%s: %s, %s", dataset["key"], data.get("klasifikasi"), data.get("mdate"))
        time.sleep(args.min_interval)

    generated_at = datetime.now(UTC).isoformat()
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(
        json.dumps(
            {"generated_at": generated_at, "datasets": records},
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    args.output_md.write_text(render_markdown(records, generated_at), encoding="utf-8")
    logger.info("Wrote %s and %s", args.output_json, args.output_md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
