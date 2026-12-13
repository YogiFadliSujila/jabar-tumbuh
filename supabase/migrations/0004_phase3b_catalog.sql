-- 0004_phase3b_catalog.sql - Phase 3b: theme groups, ceiling flag, derived registry.
-- Forward-only: 0001-0003 are already applied and must not be edited.
--
-- Scope:
--   * loosen meta.dataset.grp so both legacy and theme groups are valid;
--   * backfill the five theme groups (incl. #22 -> layanan_pemantauan);
--   * backfill ceiling_100 on sanitation 2025 (normalization owns future rows);
--   * register derived indicators for generic API endpoints;
--   * add a complement view for indicators near 100%.
--
-- Planned 0005 (not applied here): after the UI no longer reads legacy groups,
-- replace dataset_grp_check with only the five theme groups.

-- ---------------------------------------------------------------------------
-- 1. Loosen the historical grp constraint, then backfill theme groups.
-- ---------------------------------------------------------------------------
alter table meta.dataset drop constraint if exists dataset_grp_check;
alter table meta.dataset
  add constraint dataset_grp_check check (
    grp in (
      'outcome', 'maternal', 'infant', 'environment', 'capacity',
      'status_gizi', 'ibu_hamil_persalinan', 'bayi_asi',
      'sanitasi_infeksi', 'layanan_pemantauan'
    )
  );

update meta.dataset
set grp = case
  when seq between 1 and 4 then 'status_gizi'
  when seq between 5 and 9 then 'ibu_hamil_persalinan'
  when seq between 10 and 14 then 'bayi_asi'
  when seq between 15 and 16 then 'sanitasi_infeksi'
  when seq between 17 and 22 then 'layanan_pemantauan'
  else grp
end
where seq between 1 and 22;

-- ---------------------------------------------------------------------------
-- 2. Backfill ceiling_100 for sanitation 2025.
--    Normalization (normalize.py + config ceiling_years) owns future syncs.
-- ---------------------------------------------------------------------------
update core.observation
set flags = array_append(flags, 'ceiling_100')
where dataset_key = 'sanitasi_layak_pct'
  and year = 2025
  and value = 100
  and not ('ceiling_100' = any(flags));

update meta.dataset
set notes = concat(
  notes,
  ' 2025: 27/27 wilayah = 100,00%; ditandai ceiling_100 dan dikeluarkan dari tren/KPI.'
)
where key = 'sanitasi_layak_pct'
  and notes not like '%ceiling_100%';

-- ---------------------------------------------------------------------------
-- 3. Derived-indicator registry.
-- ---------------------------------------------------------------------------
create table if not exists meta.derived_indicator (
  key            text primary key,
  title          text not null,
  grp            text not null check (
    grp in ('status_gizi','ibu_hamil_persalinan','bayi_asi','sanitasi_infeksi','layanan_pemantauan')
  ),
  role           text not null check (
    role in ('outcome','determinant','service','capacity','denominator')
  ),
  unit           text,
  value_type     text not null check (value_type in ('count','percent','ratio','per_1000')),
  direction      text not null check (direction in ('lower_better','higher_better','neutral')),
  source_view    text not null,
  value_column   text not null,
  category_column text,
  filter_column  text,
  filter_value   text,
  description    text,
  created_at     timestamptz not null default now()
);

alter table meta.derived_indicator enable row level security;

create or replace view mart.v_sanitasi_gap_pct as
select
  o.region_code,
  r.nama as region_name,
  o.year,
  o.category,
  100 - o.value as gap_pct,
  o.flags
from core.observation o
join core.region r on r.kode_kabupaten_kota = o.region_code
where o.dataset_key = 'sanitasi_layak_pct';

create or replace view mart.v_capacity_per_1000_births as
select
  n.region_code,
  r.nama as region_name,
  n.year,
  case n.dataset_key
    when 'puskesmas_count' then 'puskesmas_per_1000_births'
    when 'nakes_gizi_count' then 'nakes_gizi_per_1000_births'
  end as indicator,
  n.value as numerator,
  b.value as births,
  case when b.value > 0 then n.value / b.value * 1000 end as per_1000_births,
  n.flags || b.flags as flags
from core.observation n
join core.observation b
  on b.dataset_key = 'bayi_lahir_count'
 and b.region_code = n.region_code
 and b.year = n.year
 and b.category = ''
join core.region r on r.kode_kabupaten_kota = n.region_code
where n.dataset_key in ('puskesmas_count', 'nakes_gizi_count')
  and n.category = '';

insert into meta.derived_indicator (
  key, title, grp, role, unit, value_type, direction,
  source_view, value_column, category_column, filter_column, filter_value, description
) values
  (
    'underweight_pct',
    'Persentase Balita Underweight (BB/U)',
    'status_gizi', 'outcome', 'persen', 'percent', 'lower_better',
    'mart.v_underweight_pct', 'pct', null, null, null,
    'Turunan underweight_bbu_count / balita_ditimbang_count x 100; flag penyebut merambat.'
  ),
  (
    'gizi_buruk_per_1000',
    'Kasus Gizi Buruk per 1.000 Balita Ditimbang',
    'status_gizi', 'outcome', 'per 1.000 balita ditimbang', 'per_1000', 'lower_better',
    'mart.v_gizi_buruk_per_1000', 'per_1000', 'category', null, null,
    'Tiga kategori tidak saling eksklusif; jangan dijumlahkan.'
  ),
  (
    'diare_per_1000',
    'Kasus Diare per 1.000 Balita Ditimbang',
    'sanitasi_infeksi', 'determinant', 'per 1.000 balita ditimbang', 'per_1000', 'lower_better',
    'mart.v_diare_per_1000', 'per_1000', null, null, null,
    'Kasus yang dilayani, bukan incidence; penyebut penimbangan.'
  ),
  (
    'fe_coverage_pct',
    'Cakupan Tablet Fe per Jenis',
    'ibu_hamil_persalinan', 'service', 'persen', 'percent', 'higher_better',
    'mart.v_fe_coverage', 'coverage_pct', 'tablet_type', null, null,
    'Cakupan = jumlah penerima / ibu_hamil_count x 100; FE1 berakhir 2018.'
  ),
  (
    'bblr_absolute',
    'Beban BBLR Absolut',
    'bayi_asi', 'determinant', 'bayi', 'count', 'lower_better',
    'mart.v_bblr_absolute', 'bblr_absolute', null, null, null,
    'BBLR% x bayi_lahir_count / 100; 2023 tidak lengkap (7 nol BBLR).'
  ),
  (
    'puskesmas_per_10000_balita',
    'Puskesmas per 10.000 Balita Ditimbang',
    'layanan_pemantauan', 'capacity', 'per 10.000 balita ditimbang', 'ratio', 'higher_better',
    'mart.v_capacity_ratios', 'ratio', null, 'indicator', 'puskesmas_per_10000_balita',
    'Penyebut = balita ditimbang (cakupan), BUKAN populasi balita; lihat ADR-012.'
  ),
  (
    'posyandu_aktif_per_10000_balita',
    'Posyandu Aktif per 10.000 Balita Ditimbang',
    'layanan_pemantauan', 'capacity', 'per 10.000 balita ditimbang', 'ratio', 'higher_better',
    'mart.v_capacity_ratios', 'ratio', null, 'indicator', 'posyandu_aktif_per_10000_balita',
    'Penyebut cakupan, bukan populasi; nilai persentase aktif tidak reliabel.'
  ),
  (
    'nakes_gizi_per_10000_balita',
    'Tenaga Gizi per 10.000 Balita Ditimbang',
    'layanan_pemantauan', 'capacity', 'per 10.000 balita ditimbang', 'ratio', 'higher_better',
    'mart.v_capacity_ratios', 'ratio', null, 'indicator', 'nakes_gizi_per_10000_balita',
    'Penyebut cakupan, bukan populasi; lihat ADR-012.'
  ),
  (
    'bidan_per_1000_ibu_hamil',
    'Bidan per 1.000 Ibu Hamil',
    'layanan_pemantauan', 'capacity', 'per 1.000 ibu hamil', 'ratio', 'higher_better',
    'mart.v_capacity_ratios', 'ratio', null, 'indicator', 'bidan_per_1000_ibu_hamil',
    'Penyebut ibu_hamil_count; konsisten dengan angka sasaran, bukan terbukti.'
  ),
  (
    'posyandu_active_pct',
    'Persentase Posyandu Aktif',
    'layanan_pemantauan', 'capacity', 'persen', 'percent', 'higher_better',
    'mart.v_posyandu_active_pct', 'pct_active', null, null, null,
    'Denominator posyandu_count tidak konsisten; jangan dipakai sebagai KPI sebelum verifikasi.'
  ),
  (
    'sanitasi_gap_pct',
    'Gap Sanitasi Layak (100 - x)',
    'sanitasi_infeksi', 'determinant', 'poin persen', 'percent', 'lower_better',
    'mart.v_sanitasi_gap_pct', 'gap_pct', null, null, null,
    'Dipakai untuk indikator mendekati 100%; 2025 ber-flag ceiling_100.'
  ),
  (
    'puskesmas_per_1000_births',
    'Puskesmas per 1.000 Bayi Lahir',
    'layanan_pemantauan', 'capacity', 'per 1.000 bayi lahir', 'ratio', 'higher_better',
    'mart.v_capacity_per_1000_births', 'per_1000_births', null, 'indicator', 'puskesmas_per_1000_births',
    'Bayi lahir bukan populasi balita; hanya untuk perbandingan antarwilayah satu tahun (ADR-012).'
  ),
  (
    'nakes_gizi_per_1000_births',
    'Tenaga Gizi per 1.000 Bayi Lahir',
    'layanan_pemantauan', 'capacity', 'per 1.000 bayi lahir', 'ratio', 'higher_better',
    'mart.v_capacity_per_1000_births', 'per_1000_births', null, 'indicator', 'nakes_gizi_per_1000_births',
    'Bayi lahir bukan populasi balita; hanya untuk perbandingan antarwilayah satu tahun (ADR-012).'
  )
on conflict (key) do update set
  title = excluded.title,
  grp = excluded.grp,
  role = excluded.role,
  unit = excluded.unit,
  value_type = excluded.value_type,
  direction = excluded.direction,
  source_view = excluded.source_view,
  value_column = excluded.value_column,
  category_column = excluded.category_column,
  filter_column = excluded.filter_column,
  filter_value = excluded.filter_value,
  description = excluded.description;
