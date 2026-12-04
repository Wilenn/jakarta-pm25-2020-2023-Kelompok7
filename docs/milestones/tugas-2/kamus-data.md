# Kamus data PM2.5 Jakarta 2020–2023

Versi 1.0 · Tugas 2 Kelompok 7. Kamus ini mencakup tiga lapisan: berkas mentah (`data/raw/`), tabel olahan (`data/processed/`), dan tabel fitur. Data mentah tidak pernah diedit; semua kolom turunan dibuat oleh kode di `src/`.

## 1. Data mentah (`data/raw/airnow_jakarta_<tahun>.tsv`)

Grain: **satu baris = satu pengamatan per jam pada satu stasiun**. Kunci alami: (`kode situs` dari `SITE_NAME`, `Timestamp(UTC)`). Format TSV, enam kolom, empat berkas tahunan (satu berkas per tahun WIB).

| Kolom | Tipe | Satuan | Kategori | Keterangan | Missing value |
| --- | --- | --- | --- | --- | --- |
| `Timestamp(UTC)` | datetime (UTC) | — | waktu, bagian kunci | Waktu pengamatan per jam. Dikonversi ke WIB (UTC+7) saat pengolahan. | Tidak ada baris tanpa waktu; jam yang tidak diterima tidak muncul sama sekali (celah). |
| `LONGITUDE(deg)` | desimal | derajat BT | atribut lokasi | Koordinat stasiun; dipakai memeriksa identitas lokasi. | Diperiksa pada profiling. |
| `LATITUDE(deg)` | desimal | derajat (negatif = LS) | atribut lokasi | Koordinat stasiun. | Diperiksa pada profiling. |
| `STATION(-)` | bilangan bulat | — | identitas | ID numerik stasiun di RSIG (4057 = Selatan, 4058 = Pusat). | Diperiksa pada profiling. |
| `pm25(ug/m3)` | desimal | µg/m³ | **bahan target** | Konsentrasi PM2.5 per jam. | Tidak ada nilai kosong pada baris yang diterima (audit Tugas 1); 49 nilai nol dipertahankan. |
| `SITE_NAME` | teks | — | metadata, bagian kunci | Memuat kode situs, kode parameter (88101), dan kode kendali mutu (`qc:`). | Diperiksa pada profiling. |

## 2. Tabel olahan jam (`data/processed/pm25_hourly_wib_2020_2023.csv`)

Grain: satu baris = satu stasiun pada satu slot jam WIB dalam **kalender lengkap** (2 stasiun × 35.064 jam = 70.128 baris). Kunci: (`site_code`, `timestamp_wib`).

| Kolom | Tipe | Satuan | Keterangan |
| --- | --- | --- | --- |
| `site_code` | teks | — | `360JK1010001` (Selatan) atau `360JK1010002` (Pusat). Diturunkan dari `SITE_NAME`. |
| `station_name` | teks (kategori) | — | Label analisis hasil pemadanan koordinat dengan laporan DLH 2023. |
| `timestamp_utc`, `timestamp_wib` | datetime | — | Waktu UTC dan WIB (Asia/Jakarta). |
| `pm25_ug_m3` | desimal | µg/m³ | Nilai asli per jam; **kosong** pada 5.068 slot tanpa rekaman. |
| `qc_code` | bilangan bulat | — | Kode kendali mutu dari `SITE_NAME`; kosong pada slot tanpa rekaman. |
| `record_present` | boolean | — | Benar bila ada rekaman pada slot tersebut. |
| `usable_for_daily` | boolean | — | Benar bila nilai numerik, tidak negatif, dan QC 0. |
| `longitude`, `latitude`, `rsig_station_id` | desimal/bilangan bulat | derajat | Dari berkas mentah (kosong pada slot tanpa rekaman). |
| `source_file`, `source_site_metadata` | teks | — | Penelusuran ke berkas dan teks asal. |

## 3. Tabel olahan harian (`data/processed/pm25_daily_wib_2020_2023.csv`)

Grain: satu baris = satu stasiun pada satu hari kalender WIB (2 × 1.461 = 2.922 baris). Kunci: (`site_code`, `date_wib`).

| Kolom | Tipe | Satuan | Keterangan |
| --- | --- | --- | --- |
| `site_code`, `station_name`, `date_wib` | teks | — | Kunci dan label. |
| `hours_received` | bilangan bulat | jam | Jumlah slot yang memiliki rekaman (0–24). |
| `hours_usable` | bilangan bulat | jam | Jumlah jam yang lolos syarat mutu. |
| `mean_available_hours_ug_m3` | desimal | µg/m³ | Rata-rata jam yang lolos, tanpa memandang aturan 18 jam. |
| `coverage_fraction` | desimal | pecahan | `hours_usable / 24`. |
| `meets_18_hour_rule` | boolean | — | Benar bila `hours_usable ≥ 18`. |
| **`pm25_daily_ug_m3`** | desimal | µg/m³ | **Target.** Rata-rata harian bila aturan 18 jam terpenuhi; **kosong pada 222 stasiun–hari** (tidak diisi/interpolasi). |
| `year_wib` | bilangan bulat | tahun | Tahun kalender WIB. |

## 4. Tabel fitur (`data/processed/forecast_features.csv`)

Grain sama dengan tabel harian. Dibuat per stasiun pada kalender harian lengkap sehingga lag bermakna hari kalender.

| Kolom | Tipe | Keterangan |
| --- | --- | --- |
| `lag_1`, `lag_2`, `lag_3`, `lag_7`, `lag_14` | desimal (µg/m³) | Target harian pada t−1, t−2, t−3, t−7, t−14; kosong bila hari tersebut tanpa target. |
| `mean_previous_7_days` | desimal (µg/m³) | Rata-rata t−7 sampai t−1; kosong bila ketujuh hari tidak lengkap. |
| `month_sin`, `month_cos`, `weekday_sin`, `weekday_cos` | desimal | Pengodean siklis bulan dan hari dalam minggu. |
| `station_central` | biner | 1 = Jakarta Pusat, 0 = Jakarta Selatan. |
| `split` | kategori | `train` (2020–2021), `validation` (2022), `test` (2023), berdasarkan tahun hari target. |
| `eligible` | boolean | Benar bila target dan 11 fitur lengkap (2.408 baris). |

## 5. Ringkasan missing value

| Lapisan | Jenis kekosongan | Jumlah | Perlakuan |
| --- | --- | --- | --- |
| Mentah → jam | Slot jam tanpa rekaman | 5.068 dari 70.128 | Dipertahankan sebagai kosong; tidak diinterpolasi. |
| Jam → hari | Stasiun–hari dengan < 18 jam usable | 222 dari 2.922 | Target dikosongkan. |
| Hari → fitur | Baris tanpa riwayat lengkap | 2.922 − 2.408 = 514 baris tidak `eligible` | Dikeluarkan dari pemodelan; jumlah dilaporkan. |

Sumber angka: `reports/audit/summary.json` dan `reports/audit/model_eligibility.csv` (snapshot 6 September 2026).
