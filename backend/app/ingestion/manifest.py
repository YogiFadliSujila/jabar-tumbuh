"""Load dataset and region manifests from ``config/``."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DATASETS = ROOT / "config" / "datasets.yaml"
DEFAULT_REGIONS = ROOT / "config" / "regions.yaml"


@dataclass(frozen=True)
class Dataset:
    key: str
    seq: int
    slug: str
    title: str
    group: str
    role: str
    value_type: str
    direction: str
    unit: str | None
    api_url: str
    page_url: str | None
    value_field: str
    category_field: str | None
    years: tuple[int, int] | None
    ceiling_years: tuple[int, ...] | None
    schema_verified: bool
    notes: str | None


@dataclass(frozen=True)
class Region:
    kode: int
    nama: str
    tipe: str


@dataclass(frozen=True)
class Regions:
    province_kode: int
    province_nama: str
    regions: tuple[Region, ...]


def load_datasets(path: Path | None = None) -> list[Dataset]:
    config_path = path or Path(os.environ.get("DATASETS_CONFIG", DEFAULT_DATASETS))
    raw = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    datasets: list[Dataset] = []
    for item in raw["datasets"]:
        years = item.get("years")
        datasets.append(
            Dataset(
                key=item["key"],
                seq=int(item["seq"]),
                slug=item["slug"],
                title=item["title"],
                group=item["group"],
                role=item["role"],
                value_type=item["value_type"],
                direction=item["direction"],
                unit=item.get("unit"),
                api_url=item["api_url"],
                page_url=item.get("page_url"),
                value_field=item["value_field"],
                category_field=item.get("category_field"),
                years=(int(years[0]), int(years[1])) if years else None,
                ceiling_years=(
                    tuple(int(year) for year in item["ceiling_years"])
                    if item.get("ceiling_years")
                    else None
                ),
                schema_verified=bool(item.get("schema_verified")),
                notes=item.get("notes"),
            )
        )
    return datasets


def load_regions(path: Path | None = None) -> Regions:
    config_path = path or Path(os.environ.get("REGIONS_CONFIG", DEFAULT_REGIONS))
    raw: dict[str, Any] = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    return Regions(
        province_kode=int(raw["province"]["kode"]),
        province_nama=raw["province"]["nama"],
        regions=tuple(
            Region(
                kode=int(region["kode"]),
                nama=region["nama"],
                tipe=region["tipe"],
            )
            for region in raw["regions"]
        ),
    )
