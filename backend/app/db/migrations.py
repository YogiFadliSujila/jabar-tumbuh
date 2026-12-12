"""Apply SQL migrations in order, tracked in ``meta.schema_migration``."""

from __future__ import annotations

import logging
from pathlib import Path

import psycopg

logger = logging.getLogger(__name__)
ROOT = Path(__file__).resolve().parents[3]
MIGRATIONS_DIR = ROOT / "supabase" / "migrations"


def normalize_dsn(dsn: str) -> str:
    if dsn.startswith("postgresql+psycopg://"):
        return dsn.replace("postgresql+psycopg://", "postgresql://", 1)
    if dsn.startswith("postgres://"):
        return dsn.replace("postgres://", "postgresql://", 1)
    return dsn


def split_sql(sql: str) -> list[str]:
    """Split a SQL file on semicolons outside strings and comments."""
    statements: list[str] = []
    buffer: list[str] = []
    in_single = False
    in_line_comment = False
    in_block_comment = False
    index = 0
    while index < len(sql):
        char = sql[index]
        next_char = sql[index + 1] if index + 1 < len(sql) else ""
        if in_line_comment:
            if char == "\n":
                in_line_comment = False
                buffer.append(char)
            index += 1
            continue
        if in_block_comment:
            if char == "*" and next_char == "/":
                in_block_comment = False
                index += 2
                continue
            index += 1
            continue
        if in_single:
            buffer.append(char)
            if char == "'":
                if next_char == "'":
                    buffer.append(next_char)
                    index += 2
                    continue
                in_single = False
            index += 1
            continue
        if char == "-" and next_char == "-":
            in_line_comment = True
            index += 2
            continue
        if char == "/" and next_char == "*":
            in_block_comment = True
            index += 2
            continue
        if char == "'":
            in_single = True
            buffer.append(char)
        elif char == ";":
            statement = "".join(buffer).strip()
            if statement:
                statements.append(statement)
            buffer = []
        else:
            buffer.append(char)
        index += 1
    if in_single:
        raise ValueError("Unterminated string in SQL file")
    remaining = "".join(buffer).strip()
    if remaining:
        statements.append(remaining)
    return statements


def migration_files(directory: Path | None = None) -> list[Path]:
    base = directory or MIGRATIONS_DIR
    return sorted(base.glob("*.sql"))


def _ledger_exists(connection: psycopg.Connection) -> bool:
    with connection.cursor() as cursor:
        cursor.execute("select to_regclass('meta.schema_migration')")
        return cursor.fetchone()[0] is not None


def _is_applied(connection: psycopg.Connection, filename: str) -> bool:
    if not _ledger_exists(connection):
        return False
    with connection.cursor() as cursor:
        cursor.execute(
            "select 1 from meta.schema_migration where filename = %s",
            (filename,),
        )
        return cursor.fetchone() is not None


def _mark_applied(connection: psycopg.Connection, filename: str) -> None:
    with connection.cursor() as cursor:
        cursor.execute(
            "insert into meta.schema_migration (filename) values (%s) "
            "on conflict (filename) do nothing",
            (filename,),
        )


def apply_migrations(
    dsn: str,
    *,
    directory: Path | None = None,
    dry_run: bool = False,
) -> list[str]:
    """Apply pending migrations and return the filenames that were executed."""
    files = migration_files(directory)
    if not files:
        raise RuntimeError(f"No migrations found in {directory or MIGRATIONS_DIR}")
    if dry_run:
        return [path.name for path in files]

    applied: list[str] = []
    with psycopg.connect(normalize_dsn(dsn)) as connection:
        for path in files:
            if path.name != "0001_init.sql" and not _ledger_exists(connection):
                raise RuntimeError("meta.schema_migration is missing; run 0001_init.sql first")
            if _is_applied(connection, path.name):
                logger.info("%s: already applied", path.name)
                continue
            statements = split_sql(path.read_text(encoding="utf-8"))
            logger.info("%s: applying %d statement(s)", path.name, len(statements))
            with connection.transaction():
                with connection.cursor() as cursor:
                    for statement in statements:
                        cursor.execute(statement)
                _mark_applied(connection, path.name)
            applied.append(path.name)
    return applied
