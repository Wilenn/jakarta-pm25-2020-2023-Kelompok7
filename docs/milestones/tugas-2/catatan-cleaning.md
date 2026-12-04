# Catatan cleaning, integrasi, dan transformasi

Tugas 2 Kelompok 7. Semua langkah dijalankan oleh kode dan dapat diulang. Data di `data/raw/` tidak diedit; setiap berkas diverifikasi dengan SHA-256 terhadap `metadata/download_manifest.json` sebelum dipakai.

## Urutan menjalankan

| Langkah | Perintah | Hasil |
| --- | --- | --- |
| 1. Akuisisi | `python src/download_data.py` | `data/raw/*.tsv`, `data/raw/retrieval_log.json` |
| 2. Profiling data mentah | `python src/profile_data.py` | `tables/profil_*.csv` |
| 3. Cleaning, integrasi, transformasi | `python src/prepare_data.py` | `data/processed/pm25_hourly_*.csv`, `pm25_daily_*.csv`, `reports/audit/*` |
| 4. Fitur dan kelayakan sampel | `python src/build_features.py` | `data/processed/forecast_features.csv`, `reports/audit/model_eligibility.csv` |
| 5. EDA | `python src/eda.py` | `tables/eda_*.csv`, `figures/*.png` |

## Keputusan cleaning

| No. | Masalah yang diperiksa | Keputusan | Alasan |
| --- | --- | --- | --- |
| 1 | Integritas berkas | Proses berhenti bila SHA-256 atau jumlah baris tidak cocok dengan manifest. | Mencegah snapshot tertukar. |
| 2 | Nama kolom | Spasi di tepi nama kolom dibuang; makna kolom tidak diubah. | Konsistensi pembacaan. |
| 3 | Identitas stasiun | `site_code`, kode parameter, dan kode QC diurai dari `SITE_NAME`; kode situs dipetakan ke nama stasiun lewat koordinat acuan DLH 2023. | Satu kolom teks memuat tiga informasi. |
| 4 | Zona waktu | `Timestamp(UTC)` dikonversi ke Asia/Jakarta (WIB). Hari kalender mengikuti WIB. | Pola harian dan kalender di Indonesia mengikuti WIB. |
| 5 | Duplikasi | Pasangan (kode situs, waktu) duplikat menghentikan proses dan ditulis ke berkas tinjauan. | Tidak ada dasar memilih salah satu baris. |
| 6 | Celah waktu | Kalender jam lengkap dibentuk; slot tanpa rekaman ditandai kosong, **tidak diisi**. | Menjaga jarak waktu lag dan jumlah sampel yang jujur. |
| 7 | Kualitas nilai | Nilai dipakai bila numerik, tidak negatif, dan QC 0. | Sesuai aturan proyek. |
| 8 | Nilai nol | 49 nilai nol dipertahankan. | Tidak ada bukti bahwa nol adalah data hilang. |
| 9 | Outlier | **Tidak dihapus otomatis.** Profiling hanya menandai (pagar IQR, z-score, lonjakan antarjam, nilai identik berulang) untuk ditinjau. | Nilai tinggi PM2.5 dapat nyata; penghapusan butuh bukti mutu. |
| 10 | Agregasi harian | Rata-rata jam usable bila ≥ 18 dari 24 jam; selain itu kosong. | Mengurangi bias hari dengan data sangat sedikit. |
| 11 | Integrasi dua stasiun | Digabung dalam satu tabel dengan kunci (`site_code`, tanggal); perbandingan memakai irisan tanggal yang tersedia pada keduanya. | Perbandingan pada kondisi yang sama. |
| 12 | Fitur | Lag dihitung per stasiun pada kalender lengkap; hanya informasi hari sebelum target. | Mencegah kebocoran informasi masa depan. |

## Perubahan skema

Skema diperiksa antar-berkas tahunan oleh `profile_data.py` (`tables/profil_skema.csv`): nama kolom, jumlah kolom, dan format penulisan header. Hasilnya dicantumkan dalam laporan.

## Batasan redistribusi

Data mentah dan olahan tingkat baris tidak diunggah ke GitHub karena izin redistribusi snapshot RSIG belum dipastikan (lihat data card). Yang dibagikan: kode, manifest dengan URL dan checksum, serta tabel ringkasan agregat dan gambar di `tables/` dan `figures/`. Siapa pun dapat memperoleh data yang sama dengan `python src/download_data.py`.
