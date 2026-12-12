-- 0003_derived_views.sql — indikator turunan & ketersediaan.
-- Semua view membawa flags dari pembilang dan penyebut; baris ber-flag tidak
-- dihapus. Aturan turunan mengikuti docs/02-DATA-CATALOG.md dan docs/05.
-- View dibuat ulang (create or replace) agar migrasi idempoten.

-- Stunting resmi vs hitung-ulang; irisan 2019-2024 pada data saat ini.
create or replace view mart.v_stunting_recompute as
select
  p.region_code,
  r.nama as region_name,
  p.year,
  p.value as reported_pct,
  c.value as stunting_count,
  b.value as weighed,
  case when b.value > 0 then c.value / b.value * 100 end as computed_pct,
  case when b.value > 0 then p.value - (c.value / b.value * 100) end as diff_pp,
  p.flags || c.flags || b.flags as flags
from core.observation p
join core.observation c
  on c.dataset_key = 'stunting_count'
 and c.region_code = p.region_code
 and c.year = p.year
 and c.category = ''
join core.observation b
  on b.dataset_key = 'balita_ditimbang_count'
 and b.region_code = p.region_code
 and b.year = p.year
 and b.category = ''
join core.region r on r.kode_kabupaten_kota = p.region_code
where p.dataset_key = 'stunting_pct'
  and p.category = '';

-- Gizi buruk per 1.000 balita ditimbang, per kategori.
create or replace view mart.v_gizi_buruk_per_1000 as
select
  g.region_code,
  r.nama as region_name,
  g.year,
  g.category,
  g.value as cases,
  b.value as weighed,
  case when b.value > 0 then g.value / b.value * 1000 end as per_1000,
  g.flags || b.flags as flags
from core.observation g
join core.observation b
  on b.dataset_key = 'balita_ditimbang_count'
 and b.region_code = g.region_code
 and b.year = g.year
 and b.category = ''
join core.region r on r.kode_kabupaten_kota = g.region_code
where g.dataset_key = 'gizi_buruk_by_category';

-- Underweight BB/U sebagai persen balita ditimbang.
create or replace view mart.v_underweight_pct as
select
  u.region_code,
  r.nama as region_name,
  u.year,
  u.value as underweight_count,
  b.value as weighed,
  case when b.value > 0 then u.value / b.value * 100 end as pct,
  u.flags || b.flags as flags
from core.observation u
join core.observation b
  on b.dataset_key = 'balita_ditimbang_count'
 and b.region_code = u.region_code
 and b.year = u.year
 and b.category = ''
join core.region r on r.kode_kabupaten_kota = u.region_code
where u.dataset_key = 'underweight_bbu_count'
  and u.category = '';

-- Diare per 1.000 balita ditimbang.
create or replace view mart.v_diare_per_1000 as
select
  d.region_code,
  r.nama as region_name,
  d.year,
  d.value as cases,
  b.value as weighed,
  case when b.value > 0 then d.value / b.value * 1000 end as per_1000,
  d.flags || b.flags as flags
from core.observation d
join core.observation b
  on b.dataset_key = 'balita_ditimbang_count'
 and b.region_code = d.region_code
 and b.year = d.year
 and b.category = ''
join core.region r on r.kode_kabupaten_kota = d.region_code
where d.dataset_key = 'diare_balita_count'
  and d.category = '';

-- Cakupan tablet Fe per jenis terhadap ibu hamil.
create or replace view mart.v_fe_coverage as
select
  f.region_code,
  r.nama as region_name,
  f.year,
  f.category as tablet_type,
  f.value as ibu_mendapat,
  i.value as ibu_hamil,
  case when i.value > 0 then f.value / i.value * 100 end as coverage_pct,
  f.flags || i.flags as flags
from core.observation f
join core.observation i
  on i.dataset_key = 'ibu_hamil_count'
 and i.region_code = f.region_code
 and i.year = f.year
 and i.category = ''
join core.region r on r.kode_kabupaten_kota = f.region_code
where f.dataset_key = 'tablet_fe_by_type';

-- Komplikasi (estimasi) per 100 ibu hamil.
create or replace view mart.v_komplikasi_per_100 as
select
  k.region_code,
  r.nama as region_name,
  k.year,
  k.value as estimated_cases,
  i.value as ibu_hamil,
  case when i.value > 0 then k.value / i.value * 100 end as per_100,
  k.flags || i.flags as flags
from core.observation k
join core.observation i
  on i.dataset_key = 'ibu_hamil_count'
 and i.region_code = k.region_code
 and i.year = k.year
 and i.category = ''
join core.region r on r.kode_kabupaten_kota = k.region_code
where k.dataset_key = 'komplikasi_ibu_hamil_est'
  and k.category = '';

-- Persentase posyandu aktif.
create or replace view mart.v_posyandu_active_pct as
select
  a.region_code,
  r.nama as region_name,
  a.year,
  a.value as active,
  p.value as total,
  case when p.value > 0 then a.value / p.value * 100 end as pct_active,
  a.flags || p.flags as flags
from core.observation a
join core.observation p
  on p.dataset_key = 'posyandu_count'
 and p.region_code = a.region_code
 and p.year = a.year
 and p.category = ''
join core.region r on r.kode_kabupaten_kota = a.region_code
where a.dataset_key = 'posyandu_aktif_count'
  and a.category = '';

-- BBLR absolut = persen x bayi lahir / 100.
create or replace view mart.v_bblr_absolute as
select
  b.region_code,
  r.nama as region_name,
  b.year,
  b.value as bblr_pct,
  y.value as births,
  b.value * y.value / 100 as bblr_absolute,
  b.flags || y.flags as flags
from core.observation b
join core.observation y
  on y.dataset_key = 'bayi_lahir_count'
 and y.region_code = b.region_code
 and y.year = b.year
 and y.category = ''
join core.region r on r.kode_kabupaten_kota = b.region_code
where b.dataset_key = 'bblr_pct'
  and b.category = '';

-- Rasio kapasitas: fasilitas/tenaga per 10.000 balita atau per 1.000 ibu hamil.
create or replace view mart.v_capacity_ratios as
select
  'puskesmas_per_10000_balita'::text as indicator,
  n.region_code,
  r.nama as region_name,
  n.year,
  n.value as numerator,
  d.value as denominator,
  case when d.value > 0 then n.value / d.value * 10000 end as ratio,
  n.flags || d.flags as flags
from core.observation n
join core.observation d
  on d.dataset_key = 'balita_ditimbang_count'
 and d.region_code = n.region_code
 and d.year = n.year
 and d.category = ''
join core.region r on r.kode_kabupaten_kota = n.region_code
where n.dataset_key = 'puskesmas_count' and n.category = ''
union all
select
  'posyandu_aktif_per_10000_balita',
  n.region_code,
  r.nama,
  n.year,
  n.value,
  d.value,
  case when d.value > 0 then n.value / d.value * 10000 end,
  n.flags || d.flags
from core.observation n
join core.observation d
  on d.dataset_key = 'balita_ditimbang_count'
 and d.region_code = n.region_code
 and d.year = n.year
 and d.category = ''
join core.region r on r.kode_kabupaten_kota = n.region_code
where n.dataset_key = 'posyandu_aktif_count' and n.category = ''
union all
select
  'nakes_gizi_per_10000_balita',
  n.region_code,
  r.nama,
  n.year,
  n.value,
  d.value,
  case when d.value > 0 then n.value / d.value * 10000 end,
  n.flags || d.flags
from core.observation n
join core.observation d
  on d.dataset_key = 'balita_ditimbang_count'
 and d.region_code = n.region_code
 and d.year = n.year
 and d.category = ''
join core.region r on r.kode_kabupaten_kota = n.region_code
where n.dataset_key = 'nakes_gizi_count' and n.category = ''
union all
select
  'bidan_per_1000_ibu_hamil',
  n.region_code,
  r.nama,
  n.year,
  n.value,
  d.value,
  case when d.value > 0 then n.value / d.value * 1000 end,
  n.flags || d.flags
from core.observation n
join core.observation d
  on d.dataset_key = 'ibu_hamil_count'
 and d.region_code = n.region_code
 and d.year = n.year
 and d.category = ''
join core.region r on r.kode_kabupaten_kota = n.region_code
where n.dataset_key = 'bidan_count' and n.category = '';

-- Matriks ketersediaan dari data yang benar-benar dimuat.
create or replace view mart.v_indicator_availability as
select
  dataset_key,
  year,
  count(*) as rows,
  count(distinct region_code) as regions,
  count(distinct category) as categories
from core.observation
group by dataset_key, year;

-- Baris ber-flag untuk halaman kualitas data.
create or replace view mart.v_quality_flags as
select dataset_key, region_code, year, category, value, flags
from core.observation
where cardinality(flags) > 0;
