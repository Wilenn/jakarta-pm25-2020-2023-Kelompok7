# Catatan eksperimen Tugas 3

Kelompok 7 · peramalan PM2.5 harian satu hari ke depan, dua stasiun. Seluruh nilai di bawah ditulis oleh `src/run_experiment.py` ke `tables/model_konfigurasi.json`.

## Data dan unit evaluasi

| Elemen | Nilai |
| --- | --- |
| Versi data | Snapshot AirNow/EPA RSIG 6 September 2026; empat berkas diverifikasi SHA-256 (`metadata/download_manifest.json`) |
| Unit evaluasi | Satu hari kalender WIB pada satu stasiun; prediksi dibuat setelah hari t−1 tersedia |
| Target | `pm25_daily_ug_m3` (rata-rata harian, ≥ 18 jam valid) |
| Fitur (11) | lag 1, 2, 3, 7, 14 hari; rata-rata 7 hari sebelumnya; bulan dan hari dalam minggu (sin/cos); indikator stasiun |
| Pembagian (menurut tahun hari target) | Latih 2020–2021: 1.269 · Validasi 2022: 593 · Latih ulang 2020–2022: 1.862 · Uji 2023: 546 |
| Seed | 42 (Random Forest, bootstrap, permutasi); sensitivitas seed: 0, 1, 2, 3, 4, 42 |
| Perangkat lunak | Python 3.12.3, scikit-learn 1.9.1, numpy 2.5.4, pandas 3.0.6 |

## Model dan parameter

| Model | Keterangan |
| --- | --- |
| Persistensi | Prediksi = nilai hari sebelumnya (`lag_1`) |
| Rata-rata latih | Rata-rata target valid per stasiun pada periode latih (dihitung ulang pada 2020–2022 untuk uji) |
| Regresi linear | `StandardScaler` pada lag dan rata-rata 7 hari di dalam pipeline, lalu `LinearRegression` |
| Random Forest | `RandomForestRegressor`, `random_state=42`; grid 18 konfigurasi: `n_estimators` ∈ {200, 500}, `max_depth` ∈ {5, 10, None}, `min_samples_leaf` ∈ {1, 3, 5} |

Kandidat dipilih memakai **skor utama = rata-rata MAE kedua stasiun (bobot sama) pada validasi 2022**; model dilatih hanya pada 2020–2021. Bila MAE sama hingga tiga desimal, dipilih model yang lebih sederhana (regresi linear < Random Forest yang lebih dangkal dan lebih kecil).

## Keputusan model

| Langkah | Hasil |
| --- | --- |
| Random Forest terbaik di validasi | `n_estimators=200`, `max_depth=5`, `min_samples_leaf=3` (skor utama validasi 8,336) |
| Regresi linear di validasi | 8,285 |
| **Model terpilih** | **Regresi linear** (selisih 0,051 µg/m³, jauh di atas batas seri 0,001) |
| Perlakuan uji | Semua model dilatih ulang pada 2020–2022 dan diuji sekali pada 2023; parameter tidak dipilih ulang berdasarkan hasil uji. Random Forest terbaik validasi tetap dilaporkan sebagai pembanding. |

Prediksi dibuat satu hari ke depan secara berurutan: setiap fitur hanya memakai observasi hari-hari sebelum hari target, dan model dibekukan selama pengujian. Evaluasi ini simulasi berbasis arsip dengan asumsi data hari sebelumnya tersedia saat prediksi.

## Kestabilan dan sensitivitas

- **Lipatan jendela meluas** (latih = semua tahun sebelumnya): tahun target 2021, 2022, dan 2023 (`tables/model_kestabilan_lipatan.csv`). Lipatan 2022 adalah validasi dan 2023 adalah uji; lipatan 2021 hanya pemeriksaan tambahan, bukan dasar pemilihan.
- **Seed Random Forest** (`model_kestabilan_seed.csv`): MAE skor utama uji berkisar 6,739–6,781.
- **Bootstrap blok** 7 hari kalender, 2.000 ulangan, tanggal diambil bersama untuk kedua stasiun (`model_bootstrap_uji.csv`).
- **Sensitivitas data** (`model_sensitivitas.csv`): tanpa Jakarta Pusat 1–26 Juli 2022 (anomali dan efek lag) dan tanpa Januari–Juni 2020 pada data latih.
- **Kepentingan fitur** (`model_pentingnya_fitur.csv`): permutasi pada validasi, 30 pengulangan; bersifat deskriptif.

## Menjalankan ulang

```bash
pip install -r requirements.txt -r requirements-modeling.txt
python src/run_experiment.py
python src/error_analysis.py
```

Prediksi tingkat baris ditulis ke `data/processed/predictions/` dan tidak diunggah ke GitHub (lihat penilaian risiko, bagian redistribusi). Skrip yang sama menghasilkan ulang prediksi dengan seed 42.
