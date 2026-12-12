-- 0001_init.sql — skema awal. Sumber kebenaran skema = folder ini (bukan auto-create ORM).
create schema if not exists meta;
create schema if not exists raw;
create schema if not exists core;
create schema if not exists mart;

-- ===== meta: katalog & jejak sinkronisasi =====
create table if not exists meta.dataset (
  key            text primary key,                -- mis. stunting_pct (lihat config/datasets.yaml)
  seq            smallint not null unique,
  slug           text not null unique,
  title          text not null,
  grp            text not null check (grp in ('outcome','maternal','infant','environment','capacity')),
  role           text not null check (role in ('outcome','determinant','service','capacity','denominator')),
  value_type     text not null check (value_type in ('count','percent','ratio')),
  direction      text not null check (direction in ('lower_better','higher_better','neutral')),
  unit           text,
  api_url        text not null,
  page_url       text,
  value_field    text,
  category_field text,
  schema_verified boolean not null default false,
  notes          text
);

create table if not exists meta.sync_run (
  id            bigserial primary key,
  dataset_key   text references meta.dataset(key),
  started_at    timestamptz not null default now(),
  finished_at   timestamptz,
  status        text not null check (status in ('running','success','failed','skipped')),
  pages_fetched int,
  rows_fetched  int,
  rows_upserted int,
  source_hash   text,
  error         text
);
create index if not exists ix_sync_run_dataset on meta.sync_run (dataset_key, started_at desc);

-- Jejak migrasi yang sudah diterapkan oleh scripts/apply_migrations.py.
create table if not exists meta.schema_migration (
  filename    text primary key,
  applied_at  timestamptz not null default now()
);

-- ===== raw: salinan mentah sebelum transformasi =====
create table if not exists raw.snapshot (
  id          bigserial primary key,
  dataset_key text not null references meta.dataset(key),
  fetched_at  timestamptz not null default now(),
  source_hash text not null,
  total_rows  int not null,
  payload     jsonb not null              -- array seluruh baris (semua halaman digabung)
);
create index if not exists ix_snapshot_dataset on raw.snapshot (dataset_key, fetched_at desc);

-- ===== core: model analitik (tidy / long) =====
create table if not exists core.region (
  kode_kabupaten_kota int primary key,    -- 3201..3218 (kabupaten), 3271..3279 (kota)
  kode_provinsi       int not null,
  nama                text not null,
  tipe                text not null check (tipe in ('KABUPATEN','KOTA'))
);

create table if not exists core.observation (
  id            bigserial primary key,
  dataset_key   text not null references meta.dataset(key),
  region_code   int  not null references core.region(kode_kabupaten_kota),
  year          smallint not null,
  category      text not null default '', -- '' bila dataset tanpa dimensi kategori
  value         numeric,                  -- nilai asli apa adanya; JANGAN diubah/dibulatkan di sini
  unit          text,
  flags         text[] not null default '{}',  -- suspect_zero | over_100 | outlier | missing | inconsistent
  source_row_id int,
  unique (dataset_key, region_code, year, category)
);
create index if not exists ix_obs_dataset_year on core.observation (dataset_key, year);
create index if not exists ix_obs_region_year  on core.observation (region_code, year);

-- Pandangan "bersih": hanya baris tanpa flag yang membuat nilai tak layak dipakai.
create or replace view core.v_observation_clean as
  select * from core.observation
  where not (flags && array['suspect_zero','missing']);

-- ===== mart: hasil analitik pra-hitung =====
create table if not exists mart.insight (
  id          text primary key,           -- INS-001, ...
  title       text not null,              -- kalimat temuan, bukan nama topik
  statement   text not null,
  evidence    jsonb not null,             -- angka, n, CI, referensi skrip/query
  method      text not null,
  n_obs       int,
  confidence  text check (confidence in ('low','medium','high')),
  chart_id    text,
  status      text not null default 'candidate' check (status in ('candidate','validated','rejected')),
  data_version bigint,                    -- id sync_run terakhir saat dihitung
  computed_at timestamptz not null default now()
);

create table if not exists mart.analytic_result (
  id           bigserial primary key,
  kind         text not null,             -- inequality | convergence | correlation | typology | ...
  params       jsonb not null default '{}',
  result       jsonb not null,
  data_version bigint,
  computed_at  timestamptz not null default now(),
  unique (kind, params, data_version)
);

-- ===== keamanan: RLS aktif; tidak ada policy publik. Backend memakai kredensial DB sisi-server. =====
alter table meta.dataset         enable row level security;
alter table meta.sync_run        enable row level security;
alter table meta.schema_migration enable row level security;
alter table raw.snapshot         enable row level security;
alter table core.region          enable row level security;
alter table core.observation     enable row level security;
alter table mart.insight         enable row level security;
alter table mart.analytic_result enable row level security;
