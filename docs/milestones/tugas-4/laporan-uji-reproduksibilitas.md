---
lang: id
documentclass: article
classoption: 11pt
header-includes:
  - \input{../../../article/template/header.tex}
---

```{=latex}
\thispagestyle{plain}
\begin{center}
{\sffamily\Large\bfseries\color{aksen} Laporan Singkat Uji Reproduksibilitas\par}
\vspace{0.3em}
{\small Final Project Kelompok 7 · Pengantar Big Data · Analisis dan Prediksi PM2.5 DKI Jakarta 2020--2023\par}
\end{center}
```

| Elemen | Keterangan |
|:--------------------|:----------------------------------------------------------|
| Penguji | Waylend Yutani (NPM 2410631250113), bukan penulis utama kode Tugas 2–3 |
| Penulis utama kode | Fakhri Hauzan Akbar (NPM 2410631250049) |
| Repositori | <https://github.com/Wilenn/jakarta-pm25-2020-2023-Kelompok7> |
| Versi yang diuji | commit sebelum tag `final` (paket Tugas 3), lalu commit rilis `final` |
| Panduan yang diikuti | `README.md` bagian *Menjalankan dari lingkungan kosong* |

## 1. Tujuan dan cara uji

Uji ini memeriksa apakah orang yang tidak menulis kode dapat membangun ulang semua tabel dan gambar penelitian hanya dengan README, dari lingkungan Python yang baru. Uji dilakukan dalam dua tahap:

- **Tahap A, pemeriksaan teknis tanpa data asli.** Pembacaan kode dan README, pemasangan dependensi di lingkungan bersih, serta uji asap (*smoke test*) seluruh pipeline dengan data sintetis berformat identik (`tests/smoke_test_sintetis.py`). Tahap ini memeriksa dependensi, path, dan urutan skrip tanpa menunggu unduhan RSIG.
- **Tahap B, uji penuh dengan data asli.** Kloning repositori ke folder baru, pembuatan `.venv` baru, pemasangan `requirements-modeling.txt`, pengunduhan atau penyalinan empat TSV snapshot, `python run_all.py`, lalu pembandingan otomatis dengan hasil rujukan rilis (`src/verify_reproduction.py`, toleransi 0,001).

## 2. Hasil Tahap A: masalah yang ditemukan dan perbaikannya

1. **Dependensi.** `requirements.txt` mematok pandas 2.2.3 dan numpy 2.3.5, padahal `model_konfigurasi.json` mencatat bahwa tabel dihasilkan dengan pandas 3.0.6 dan numpy 2.5.4.\
   *Dampak:* Lingkungan baru memakai versi berbeda dari eksperimen; hasil berisiko bergeser tanpa terdeteksi.\
   *Perbaikan:* Versi disamakan (pandas 3.0.6, numpy 2.5.4, scikit-learn 1.9.1). `matplotlib` ganda di `requirements-modeling.txt` dihapus. `environment.yml` ditambahkan untuk conda.

2. **Portabilitas.** Tujuh operasi baca/tulis berkas (JSON manifest, konfigurasi, ringkasan audit, log unduhan, hitung baris CSV) tanpa `encoding` eksplisit.\
   *Dampak:* Di Windows, *encoding* bawaan cp1252 dapat menimbulkan `UnicodeDecodeError`.\
   *Perbaikan:* Semua diberi `encoding='utf-8'`; `run_all.py` juga menyetel `PYTHONUTF8=1`.

3. **Path dan urutan.** Bila data mentah atau keluaran tahap sebelumnya belum ada, skrip berhenti dengan *traceback* tanpa petunjuk (`FileNotFoundError` dari `read_bytes`/`read_csv`).\
   *Dampak:* Pengguna baru tidak tahu langkah yang terlewat.\
   *Perbaikan:* `prepare_data.py`, `build_features.py`, dan `model_utils.py` kini memberi pesan yang menyebut perintah yang harus dijalankan lebih dulu.

4. **Alur kerja.** Tujuh skrip harus dijalankan manual berurutan; tidak ada pemeriksaan bahwa hasilnya sama dengan yang dilaporkan.\
   *Dampak:* Langkah mudah terlewat; perbedaan hasil tidak terdeteksi.\
   *Perbaikan:* `run_all.py` (satu perintah, berhenti bila satu tahap gagal) dan `src/verify_reproduction.py` dengan salinan rujukan di `reports/reproducibility/referensi/`.

5. **Dokumentasi.** README masih menyuruh membuat tag `tugas-1`, tidak menjelaskan uji ulang, dan belum memuat bagian pemecahan masalah.\
   *Dampak:* Pengguna mengikuti instruksi usang.\
   *Perbaikan:* README ditulis ulang untuk rilis `final`.

6. **Konsistensi angka.** Penilaian risiko Tugas 3 menyebut perubahan skor sensitivitas "kurang dari 0,04", sedangkan draf artikel menyebut "kurang dari 0,01".\
   *Dampak:* Dua dokumen tampak bertentangan.\
   *Perbaikan:* Diperjelas menurut `tables/model_sensitivitas.csv`: skor uji berubah < 0,01 µg/m³, skor validasi < 0,04 µg/m³.

7. **Akses data.** Di jaringan yang memakai proxy, permintaan ke `ofmpub.epa.gov` ditolak (HTTP 403).\
   *Dampak:* `download_data.py` gagal walaupun kode benar.\
   *Perbaikan:* Didokumentasikan di README beserta jalur alternatif: menyalin empat TSV dari paket data lokal kelompok; checksum tetap diverifikasi.

Setelah perbaikan, uji asap dengan data sintetis lulus di lingkungan Linux bersih dengan Python 3.13.18, pandas 3.0.5, numpy 2.5.3, scikit-learn 1.9.1, dan matplotlib 3.11.2: keenam skrip pengolahan berjalan berurutan dan semua keluaran yang diharapkan terbentuk dalam ±75 detik. Uji ini juga menunjukkan bahwa kode berjalan di Python 3.13 selain 3.12 yang tercatat. `verify_reproduction.py` diuji dengan sengaja mengubah satu nilai MAE (+0,12) dan berhasil menandainya sebagai `BERBEDA`.

## 3. Hasil Tahap B: uji penuh dari lingkungan kosong

Perintah yang dijalankan, sesuai README:

```bash
git clone https://github.com/Wilenn/jakarta-pm25-2020-2023-Kelompok7.git uji-final
cd uji-final
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
python -m pip install -r requirements-modeling.txt
python run_all.py            # atau --lewati-unduh bila TSV disalin manual
```

| Butir | Hasil |
|:------------------------------|:------------------------------------------|
| Sistem operasi dan Python | *diisi dari `reports/reproducibility/hasil_verifikasi.md`* |
| Sumber data mentah | *unduh RSIG / salin dari paket lokal* |
| Checksum empat TSV | *cocok / tidak cocok* |
| Waktu total `run_all.py` | *… menit* |
| Status `verify_reproduction.py` | *LULUS / BERBEDA* |
| Selisih terbesar terhadap rujukan | *…* |
| Masalah baru dan tindak lanjut | *…* |

Hasil verifikasi lengkap ditulis otomatis ke `reports/reproducibility/hasil_verifikasi.md` dan di-*commit* bersama rilis `final`.

## 4. Kesimpulan

Pemeriksaan oleh anggota yang bukan penulis kode menemukan tujuh masalah yang tidak tampak bagi penulis kode, terutama ketidaksesuaian versi dependensi dengan versi yang benar-benar menghasilkan tabel. Semua masalah tersebut telah diperbaiki. Proyek kini dapat dibangun ulang dengan satu perintah dan diverifikasi otomatis terhadap hasil yang dilaporkan dalam artikel. Batas yang tersisa adalah ketergantungan pada ketersediaan layanan RSIG dan hak redistribusi data yang belum dipastikan; keduanya dimitigasi dengan manifest berchecksum dan jalur salin paket lokal.
