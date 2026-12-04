# Analisis dan Prediksi PM2.5 Jakarta 2020–2023

Final project mata kuliah **Pengantar Big Data**, Kelompok 7, Program Studi Sistem Informasi, Fakultas Ilmu Komputer, Universitas Singaperbangsa Karawang.
Anggota: **Waylend Yutani** (2410631250113) dan **Fakhri Hauzan Akbar** (2410631250049).

**Judul:** Analisis dan Prediksi Konsentrasi PM2.5 di DKI Jakarta Berdasarkan Data Historis Kualitas Udara Tahun 2020–2023.

Penelitian memakai konsentrasi PM2.5 per jam (µg/m³) dari dua lokasi pemantauan Kedutaan Amerika Serikat di Jakarta Pusat dan Jakarta Selatan, yang disalurkan AirNow melalui EPA RSIG (snapshot 6 September 2026). Dua stasiun ini tidak mewakili seluruh DKI Jakarta.

## Ringkasan hasil

| Pertanyaan | Temuan utama |
| --- | --- |
| PA1 Distribusi dan pola | Rata-rata harian 37,4 µg/m³ (Selatan) dan 33,0 µg/m³ (Pusat); puncak Juni–Agustus, terendah Januari–Februari; tertinggi pada malam hari. |
| PA2 Perbandingan stasiun | 1.256 hari berpasangan, korelasi 0,87; Pusat rata-rata 5,9 µg/m³ lebih rendah. |
| PA3 Riwayat konsentrasi | Korelasi lag 1 hari 0,72–0,73, turun ke 0,40–0,44 pada lag 14 hari. |
| PA4 Peramalan 1 hari | Regresi linear terpilih di validasi 2022; uji 2023: MAE 6,85 µg/m³ vs 7,31 persistensi (−6,2%). Hari > 50 µg/m³ diremehkan. |

## Luaran final

| Luaran | Lokasi |
| --- | --- |
| **Artikel tugas besar (format template UAS)** | [`article/tugas-besar/`](article/tugas-besar/): sumber `.md`, PDF, dan Word |
| Artikel jurnal Tugas 4 (sumber dan PDF) | [`article/artikel_final.md`](article/artikel_final.md), [`article/artikel_final.pdf`](article/artikel_final.pdf) |
| **Dasbor** (KPI, grafik interaktif, sumber, definisi) | [`dashboard/index.html`](dashboard/index.html), dibangun oleh `src/build_dashboard.py` |
| Pemetaan Lampiran A (luaran, struktur laporan, rubrik) | [`docs/milestones/tugas-besar/pemetaan-lampiran-a.md`](docs/milestones/tugas-besar/pemetaan-lampiran-a.md) |
| Presentasi final | [`presentation/Presentasi_Kelompok07.pdf`](presentation/Presentasi_Kelompok07.pdf) (sumber `.pptx` di folder yang sama) |
| Naskah video presentasi | [`docs/milestones/tugas-besar/naskah-video.md`](docs/milestones/tugas-besar/naskah-video.md) |
| Laporan uji reproduksibilitas | [`docs/milestones/tugas-4/`](docs/milestones/tugas-4/laporan-uji-reproduksibilitas.md) |
| Revisi Tugas 1–3 dan catatan rilis | [`docs/milestones/tugas-4/`](docs/milestones/tugas-4/) |
| Kode | [`src/`](src/), [`run_all.py`](run_all.py) |
| Tabel dan gambar | [`tables/`](tables/), [`figures/`](figures/) |
| Audit mutu data | [`reports/audit/`](reports/audit/) |
| Data card, kamus data, catatan cleaning, catatan eksperimen, penilaian risiko | [`docs/milestones/`](docs/milestones/) |

## Menjalankan dari lingkungan kosong

Dibutuhkan Python 3.12 (diuji juga pada 3.13) dan Git. Semua perintah dijalankan dari akar repositori.

```bash
git clone https://github.com/Wilenn/jakarta-pm25-2020-2023-Kelompok7.git
cd jakarta-pm25-2020-2023-Kelompok7
python -m venv .venv
source .venv/bin/activate              # Windows CMD: .venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements-modeling.txt
python run_all.py
```

Pengguna conda dapat memakai `conda env create -f environment.yml` lalu `conda activate pm25-jakarta`.

`run_all.py` menjalankan tahap berikut secara berurutan dan berhenti bila satu tahap gagal:

| Tahap | Skrip | Keluaran |
| --- | --- | --- |
| 1. Unduh dan verifikasi SHA-256 | `src/download_data.py` | `data/raw/*.tsv` |
| 2. Profiling data mentah | `src/profile_data.py` | `tables/profil_*` |
| 3. Cleaning, kalender WIB, target harian | `src/prepare_data.py` | `data/processed/`, `reports/audit/` |
| 4. Fitur lag dan kelayakan | `src/build_features.py` | `data/processed/forecast_features.csv` |
| 5. EDA | `src/eda.py` | `tables/eda_*`, `figures/01`–`07` |
| 6. Model dan evaluasi | `src/run_experiment.py` | `tables/model_*` |
| 7. Analisis galat | `src/error_analysis.py` | `tables/error_*`, `figures/08`–`12` |
| 8. Dasbor | `src/build_dashboard.py` | `dashboard/index.html` |
| 9. Verifikasi | `src/verify_reproduction.py` | `reports/reproducibility/hasil_verifikasi.md` |

Waktu jalan sekitar 5–10 menit di laptop biasa, ditambah beberapa menit per tahun untuk unduhan RSIG. Seed acak tetap (42), sehingga hasil identik dengan rujukan. Verifikasi membandingkan 11 tabel kunci dengan salinan rujukan di `reports/reproducibility/referensi/` pada toleransi 0,001 dan menulis status **LULUS** atau **BERBEDA**.

Bila empat TSV sudah dimiliki (misalnya dari `Data_PM25_Untuk_Pengolahan_Lokal.zip` milik kelompok), salin keempatnya ke `data/raw/` lalu jalankan `python run_all.py --lewati-unduh`. Checksum tetap diperiksa.

Untuk sekadar memeriksa bahwa dependensi dan path benar tanpa data asli, jalankan `python tests/smoke_test_sintetis.py`. Skrip ini menjalankan seluruh pipeline pada data sintetis di folder sementara dan tidak mengubah isi repositori.

Untuk membangun ulang artikel (butuh pandoc dan TeX Live): `bash article/tugas-besar/build.sh` (PDF dan Word format template) atau `bash article/build_article.sh` (versi Tugas 4).

## Pemecahan masalah

| Gejala | Penyebab dan solusi |
| --- | --- |
| `download_data.py` gagal dengan HTTP 403 atau *timeout* | Jaringan kampus/kantor memblokir `ofmpub.epa.gov`. Coba jaringan lain, atau salin TSV dari paket lokal dan pakai `--lewati-unduh`. |
| `Local checksum differs` atau `Checksum ... tidak cocok` | Berkas di `data/raw/` bukan snapshot 6 September 2026. Jangan ganti manifest; hapus berkas tersebut dan unduh/salin ulang. |
| `Upstream snapshot changed` | Sumber RSIG mengubah isi. Respons disimpan sebagai `.changed.tsv` untuk ditinjau; pakai paket lokal untuk mereproduksi hasil artikel. |
| `... belum ada. Jalankan ...` | Tahap sebelumnya belum dijalankan. Gunakan `run_all.py`. |
| `UnicodeDecodeError` di Windows | Pastikan memakai versi rilis `final` atau jalankan `set PYTHONUTF8=1` sebelum skrip. |
| Verifikasi `BERBEDA` dengan selisih sangat kecil | Biasanya versi pustaka berbeda. Pasang ulang dengan `requirements-modeling.txt` dan catat versinya di laporan. |

## Struktur repositori

```text
article/                  artikel Tugas 4; article/tugas-besar/ artikel format template UAS
dashboard/                dasbor HTML statis dari tabel hasil
presentation/             presentasi final (PDF dan PPTX)
src/                      kode akuisisi, pengolahan, EDA, model, verifikasi
tests/                    uji asap pipeline dengan data sintetis
data/raw/, data/processed/ data lokal (diabaikan Git, hanya .gitkeep)
metadata/                 manifest unduhan + SHA-256, koordinat, provenance
reports/audit/            ringkasan mutu dan kelayakan sampel
reports/reproducibility/  rujukan hasil rilis dan hasil verifikasi
tables/, figures/         tabel ringkasan dan gambar
docs/milestones/          dokumen Tugas 1–4
run_all.py                satu perintah untuk seluruh pipeline
requirements*.txt, environment.yml   lingkungan
```

## Data, lisensi, dan sitasi

Sumber data: [EPA RSIG](https://www.epa.gov/hesc/web-access-rsig-data) dengan parameter `airnow.pm25`. URL permintaan dan SHA-256 tersimpan di [`metadata/download_manifest.json`](metadata/download_manifest.json). Data AirNow bersifat awal menurut [penyedia](https://www.airnow.gov/about-the-data/) dan bukan data regulatori tersertifikasi. Baca [data card](docs/milestones/tugas-1/data-card.md) sebelum memakai data.

Lisensi MIT pada [LICENSE](LICENSE) hanya berlaku untuk kode orisinal proyek, tidak untuk data pihak ketiga. Observasi mentah, olahan, dan prediksi tingkat baris tidak disertakan karena hak redistribusinya belum dipastikan.

Hasil ini adalah evaluasi akademik berbasis arsip, bukan sistem peringatan dini atau penilaian kepatuhan baku mutu. Cara mengutip tersedia di [`CITATION.cff`](CITATION.cff).

## Versi pengumpulan

Tag per tugas: `tugas-1`, `tugas-2`, `tugas-3`, dan **`final`** untuk final project. Setiap anggota mencantumkan URL repositori dan URL release `final` yang sama di LMS. Langkah membuat tag ada di [panduan GitHub](docs/Panduan_Push_GitHub.md).
