"""Pydantic schemas for API responses."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class Meta(BaseModel):
    indicator: str | None = None
    unit: str | None = None
    year: int | None = None
    n: int | None = None
    flags: dict[str, int] = Field(default_factory=dict)
    source: str = "Galura Jabar (Pemerintah Provinsi Jawa Barat)"
    data_version: int
    computed_at: datetime
    cache: dict[str, bool] = Field(default_factory=lambda: {"hit": False})
    pagination: dict[str, int] | None = None


class Envelope(BaseModel, Generic[T]):  # noqa: UP046
    data: T
    meta: Meta


class ErrorDetail(BaseModel):
    code: str
    message: str
    details: dict[str, Any] = Field(default_factory=dict)


class ErrorEnvelope(BaseModel):
    error: ErrorDetail


class DatasetOut(BaseModel):
    key: str
    seq: int
    slug: str
    title: str
    group: str
    role: str
    value_type: str
    direction: str
    unit: str | None = None
    api_url: str
    page_url: str | None = None
    value_field: str | None = None
    category_field: str | None = None
    schema_verified: bool
    notes: str | None = None
    year_min: int | None = None
    year_max: int | None = None
    rows: int | None = None


class RegionOut(BaseModel):
    code: int
    province_code: int
    name: str
    type: str


class ObservationOut(BaseModel):
    id: int
    region_code: int
    year: int
    category: str
    value: float | None
    unit: str | None
    flags: list[str]
    source_row_id: int | None


class InsightOut(BaseModel):
    id: str
    title: str
    statement: str
    evidence: dict[str, Any]
    method: str
    n_obs: int | None
    confidence: str
    chart_id: str | None
    status: str
    data_version: int | None
    computed_at: datetime


class SyncInfo(BaseModel):
    id: int
    dataset_key: str | None
    started_at: datetime
    finished_at: datetime | None
    status: str
    pages_fetched: int | None
    rows_fetched: int | None
    rows_upserted: int | None
    source_hash: str | None
    error: str | None
