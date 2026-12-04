# Analisis dan prediksi PM2.5 Jakarta 2020–2023

Proyek Pengantar Big Data, Kelompok 7. Anggota: Waylend Yutani dan Fakhri Hauzan Akbar. Laporan individual yang tersedia pada Tugas 1 adalah milik Waylend Yutani, NIM 2410631250113.

**Judul penelitian:** Analisis dan Prediksi Konsentrasi PM2.5 di DKI Jakarta Berdasarkan Data Historis Kualitas Udara Tahun 2020–2023.

Studi menggunakan konsentrasi PM2.5 dalam µg/m³ pada dua lokasi pemantauan di Jakarta Pusat dan Jakarta Selatan. Sumbernya AirNow melalui EPA RSIG, dengan snapshot 6 September 2026. Cakupan dua stasiun tidak mewakili seluruh DKI Jakarta.

## Status Tugas 1

Proposal, data card, draf artikel, dan kode audit awal tersedia. Audit memperoleh 65.060 pengamatan per jam dari 70.128 slot kalender; sebanyak 2.700 stasiun–hari memenuhi aturan minimal 18 jam. Persyaratan fitur menghasilkan 1.269 baris latih, 593 validasi, dan 546 uji. Model belum dilatih dan tidak ada hasil akurasi yang diklaim. Dataset serta pertanyaan penelitian diajukan untuk persetujuan sebelum Tugas 2.

## Pertanyaan dan rancangan

Penelitian mengkaji distribusi serta pola temporal PM2.5, perbedaan dua stasiun pada tanggal yang sama, hubungan dengan riwayat konsentrasi, dan kemampuan model memprediksi satu hari ke depan. Baseline persistensi dan rata-rata latih dibandingkan dengan regresi linear serta Random Forest. Periode latih 2020–2021, validasi 2022, dan uji akhir 2023. Metrik utama adalah rata-rata MAE dua stasiun dengan bobot sama.

## Dokumen

- [Proposal PDF](docs/milestones/tugas-1/Tugas1_2410631250113_Waylend_Yutani_Kelompok07.pdf)
- [Data card](docs/milestones/tugas-1/data-card.md)
- [Draf Pendahuluan dan Tinjauan Pustaka artikel](docs/milestones/tugas-1/draf-artikel.md)
- [Panduan push GitHub](docs/Panduan_Push_GitHub.md)
- [Ringkasan audit](reports/audit/summary.json)

## Status Tugas 2

Kode akuisisi, profiling, cleaning, dan EDA tersedia (`src/`). Dokumen Tugas 2: [laporan PDF](docs/milestones/tugas-2/Tugas2_2410631250049_Fakhri_Hauzan_Akbar_Kelompok07.pdf), [kamus data](docs/milestones/tugas-2/kamus-data.md), [catatan cleaning](docs/milestones/tugas-2/catatan-cleaning.md), [revisi Tugas 1](docs/milestones/tugas-2/revisi-tugas-1.md), [draf artikel: Data dan Persiapan Data](docs/milestones/tugas-2/draf-artikel-data-dan-persiapan-data.md). Tabel ringkasan ada di `tables/`, gambar di `figures/`.

## Status Tugas 3

Peramalan PM2.5 harian: baseline, regresi linear, dan Random Forest dengan pemilihan di validasi 2022 dan uji 2023. Kode: `src/model_utils.py`, `src/run_experiment.py`, `src/error_analysis.py`. Dokumen: [catatan eksperimen](docs/milestones/tugas-3/catatan-eksperimen.md), [penilaian risiko](docs/milestones/tugas-3/penilaian-risiko.md), [draf artikel: Metode dan Hasil](docs/milestones/tugas-3/draf-artikel-metode-hasil.md), [revisi Tugas 1 dan 2](docs/milestones/tugas-3/revisi-tugas-1-2.md). Laporan PDF Tugas 3 berada di folder yang sama.

## Struktur

```text
docs/milestones/tugas-1/  proposal, data card, artikel, catatan rilis
docs/milestones/tugas-2/  kamus data, catatan cleaning, revisi Tugas 1
docs/milestones/tugas-3/  catatan eksperimen, penilaian risiko, draf artikel
metadata/                 manifest sumber, koordinat, provenance
src/                      pengambilan data, pengolahan, fitur
data/raw/                 unduhan lokal, diabaikan Git
data/processed/           observasi olahan lokal, diabaikan Git
reports/audit/            ringkasan mutu dan kelayakan sampel
tables/                   tabel profiling dan EDA
figures/                  gambar EDA
notebooks/                ruang analisis tahap berikutnya
models/                   model lokal tahap berikutnya
```

## Menjalankan pengolahan

Gunakan Python 3.12. Langkah ini tidak diperlukan hanya untuk mengunggah proposal. Dari akar proyek, buat lingkungan terpisah:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Pada Windows, gunakan `py -3.12 -m venv .venv` dan aktifkan melalui `.venv\Scripts\activate` di Command Prompt atau `source .venv/Scripts/activate` di Git Bash.

Jika sudah memiliki paket data lokal, salin hanya empat TSV dari folder `raw` paket tersebut ke `data/raw/`. Jika belum, jalankan pengunduh. Pengunduh melewati berkas lokal yang checksum-nya cocok dan tidak memerlukan kunci API:

```bash
python src/download_data.py
python src/profile_data.py
python src/prepare_data.py
python src/build_features.py
python src/eda.py
# Tugas 3 (butuh: pip install -r requirements-modeling.txt)
python src/run_experiment.py
python src/error_analysis.py
```

Permintaan ke RSIG dilakukan berurutan dan dapat memerlukan beberapa menit per tahun. Jika snapshot sumber berubah, skrip menyimpan respons dengan akhiran `.changed.tsv` dan berhenti untuk pemeriksaan. Jangan mengganti manifest lama tanpa memperbarui audit serta laporan. Catatan unduhan baru disimpan di `data/raw/retrieval_log.json`; manifest snapshot tidak ditimpa.

`prepare_data.py` mengonversi UTC ke WIB, memeriksa duplikasi serta nilai, membentuk kalender lengkap, lalu menghasilkan target harian. `build_features.py` membentuk lag 1, 2, 3, 7, 14 hari, rata-rata tujuh hari sebelumnya, kalender siklis, dan indikator stasiun. Skrip fitur tidak melatih model.

Ketergantungan pengolahan telah dicatat pada `requirements.txt`. `requirements-modeling.txt` memuat kebutuhan pemodelan Tugas 3; versi perangkat lunak eksperimen dicatat di `tables/model_konfigurasi.json`.

## Asal, mutu, dan lisensi

Dokumentasi sumber: [EPA RSIG](https://www.epa.gov/hesc/web-access-rsig-data). URL unduhan dan SHA-256 berada dalam [manifest](metadata/download_manifest.json). Data AirNow bersifat awal menurut [keterangan penyedia](https://www.airnow.gov/about-the-data/).

Lisensi MIT pada [LICENSE](LICENSE) berlaku untuk kode orisinal proyek. Lisensi tersebut tidak melisensikan ulang data pihak ketiga atau menyatakan izin redistribusinya. Observasi mentah dan olahan tidak dimasukkan dalam paket repositori untuk GitHub; metadata dan ringkasan audit disediakan untuk penelusuran. Baca [data card](docs/milestones/tugas-1/data-card.md) sebelum menggunakan data.

## Versi pengumpulan

Gunakan tag `tugas-1` setelah dokumen final di-commit. Langkah lengkap ada pada panduan. Setiap anggota mengunggah laporan individual melalui LMS dengan URL repositori dan tag kelompok yang sama. Folder ini belum otomatis terhubung ke akun GitHub.
