#!/usr/bin/env python
"""Apply pending SQL migrations using DATABASE_URL from .env/environment.

Usage (from repository root, backend venv active):
    python scripts/apply_migrations.py
    python scripts/apply_migrations.py --dry-run

The runner records applied filenames in ``meta.schema_migration``. It never
prints the DSN or credentials.
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.core.config import get_settings  # noqa: E402
from app.db.migrations import apply_migrations  # noqa: E402

logger = logging.getLogger("apply_migrations")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    dsn = get_settings().database_url
    if not dsn:
        logger.error("DATABASE_URL is not set; fill .env first.")
        return 2
    if args.dry_run:
        for filename in apply_migrations(dsn, dry_run=True):
            logger.info("%s (dry-run)", filename)
        return 0
    applied = apply_migrations(dsn)
    if applied:
        logger.info("Applied: %s", ", ".join(applied))
    else:
        logger.info("No pending migrations.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
