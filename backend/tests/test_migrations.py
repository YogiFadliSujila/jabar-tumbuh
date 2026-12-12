"""Tests for the migration runner helpers (no database required)."""

from app.db.migrations import migration_files, normalize_dsn, split_sql


def test_split_sql_respects_strings_and_comments() -> None:
    sql = """
    -- a comment; with a semicolon
    insert into t (x) values ('a;b');
    /* block; comment */
    select 1;
    """

    statements = split_sql(sql)

    assert len(statements) == 2
    assert "'a;b'" in statements[0]
    assert statements[1].strip() == "select 1"


def test_normalize_dsn_variants() -> None:
    assert normalize_dsn("postgresql+psycopg://u:p@h:5432/db").startswith("postgresql://")
    assert normalize_dsn("postgres://u:p@h:5432/db").startswith("postgresql://")
    assert normalize_dsn("postgresql://u:p@h:5432/db") == "postgresql://u:p@h:5432/db"


def test_migration_files_are_ordered() -> None:
    names = [path.name for path in migration_files()]

    assert names[:3] == [
        "0001_init.sql",
        "0002_seed_catalog.sql",
        "0003_derived_views.sql",
    ]
    assert names == sorted(names)
