# Pemetaan Lampiran A (Proyek Akhir) ke artefak proyek

Kelompok 7 · Tugas Besar Pengantar Big Data. Final project = Tugas 1 + 2 + 3 + 4 sebagai **satu penelitian**: satu dataset (snapshot AirNow/EPA RSIG 6 September 2026), satu rumusan masalah (PA1–PA4), satu pipeline (`run_all.py`), dan satu sumber angka (`tables/`, `reports/audit/`). Artikel, dasbor, dan presentasi membaca angka yang sama.

## Luaran wajib

| Luaran | Isi minimum | Artefak |
| --- | --- | --- |
| Proposal | Masalah, sumber, lisensi, metode, risiko, jadwal | `docs/milestones/tugas-1/` (proposal PDF dan sumber, BAB V memuat risiko dan jadwal) |
| Kamus/katalog | Skema, definisi, unit, periode, sensitivitas | `docs/milestones/tugas-1/data-card.md`, `docs/milestones/tugas-2/kamus-data.md`, `tables/profil_*` |
| Kode/workflow | Akuisisi, cleaning, analisis, evaluasi, visualisasi | `src/`, `run_all.py`, `tests/smoke_test_sintetis.py` |
| Laporan | Metode, hasil, risiko, keterbatasan, rekomendasi | `article/tugas-besar/artikel_tugas_besar.pdf` (format template) dan `.docx` |
| Dashboard/visual | Grafik, KPI, sumber, periode, definisi | `dashboard/index.html` (dibangun `src/build_dashboard.py`), `figures/` |
| Penilaian risiko | Lisensi, privasi, keamanan, bias, etika | `docs/milestones/tugas-3/penilaian-risiko.md`; ringkasan di artikel bagian 4.6 |
| Presentasi | Masalah, proses, temuan, demo, refleksi | `presentation/Presentasi_Kelompok07.pdf` (19 slide: tujuan, perencanaan, implementasi, hasil, demo di slide 16–17, peran tim dan refleksi di slide 18, kesimpulan) |

## Ruang lingkup minimum

| No. | Ruang lingkup | Di artikel | Bukti di repositori |
| --- | --- | --- | --- |
| 1 | Rumusan masalah, pertanyaan analitik, pengguna hasil | Bagian 1 | proposal Tugas 1 |
| 2 | Sumber, lisensi, unit, cakupan, periode | Bagian 3.1 | `metadata/download_manifest.json`, data card |
| 3 | Profil kualitas, cleaning, integrasi, transformasi | Bagian 3.2 | `tables/profil_*`, `docs/milestones/tugas-2/catatan-cleaning.md`, `reports/audit/` |
| 4 | EDA dan visualisasi | Bagian 4.1–4.3 | `tables/eda_*`, `figures/01`–`07` |
| 5 | Metode lanjutan | Bagian 3.3, 4.4 | `src/run_experiment.py`, `tables/model_*` |
| 6 | Evaluasi, bias, keamanan, privasi, etika, keterbatasan | Bagian 4.4–4.6 | `tables/model_bootstrap_uji.csv`, `error_*`, penilaian risiko |
| 7 | Rekomendasi sesuai kekuatan bukti | Bagian 5 | — |

## Struktur laporan (12 butir)

| Butir | Lokasi |
| --- | --- |
| 1. Ringkasan eksekutif | Abstract/Abstrak artikel; ringkasan hasil di README |
| 2. Latar belakang dan pertanyaan | Artikel bagian 1 |
| 3. Sumber, lisensi, sitasi | Artikel 3.1 dan Daftar Pustaka (termasuk sitasi dataset); data card |
| 4. Kamus data dan profiling | Artikel 3.2; `kamus-data.md`; `tables/profil_*` |
| 5. Cleaning, transformasi, lineage | Artikel 3.2; `catatan-cleaning.md`; urutan skrip di README |
| 6. Metode dan alasan pemilihan | Artikel 2.3 dan 3.3; `catatan-eksperimen.md` |
| 7. Hasil, evaluasi, visualisasi | Artikel bagian 4; dasbor; `figures/` |
| 8. Keamanan, privasi, bias, etika | Artikel 4.6; `penilaian-risiko.md` |
| 9. Keterbatasan dan validitas | Artikel 4.6 |
| 10. Rekomendasi dan implementasi | Artikel bagian 5 |
| 11. Petunjuk reproduksi | README; laporan uji reproduksibilitas (`docs/milestones/tugas-4/`) |
| 12. Daftar pustaka dan sitasi dataset | Daftar Pustaka artikel (APA, urut abjad) |

## Rubrik penilaian

| Komponen | Bobot | Bukti utama |
| --- | --- | --- |
| Masalah dan relevansi | 10% | PA1–PA4, batasan, pengguna hasil (artikel bagian 1) |
| Sumber, lisensi, dokumentasi | 10% | manifest SHA-256, data card, rujukan lisensi ScienceHub EPA, sitasi dataset |
| Kualitas dan persiapan | 15% | profiling, aturan 18 jam, kalender lengkap tanpa imputasi, audit celah |
| Analisis dan evaluasi | 25% | dua baseline, pemilihan di validasi, uji sekali, bootstrap blok, lipatan tahunan, galat per tingkat, sensitivitas |
| Visualisasi dan komunikasi | 15% | 12 gambar, dasbor interaktif dengan tabel alternatif, presentasi |
| Risiko dan etika | 10% | penilaian risiko (privasi, keamanan, bias, fairness, penyalahgunaan, residual risk) |
| Reproduksi dan teknis | 10% | `run_all.py`, verifikasi otomatis, uji asap, versi terkunci, uji oleh anggota non-penulis kode |
| Presentasi dan refleksi | 5% | 19 slide mengikuti alur proses, naskah video, peran tim, refleksi individu |

## Daftar periksa pengumpulan

- [x] URL, lisensi, versi, dan tanggal akses tercatat (`metadata/download_manifest.json`).
- [x] Data mentah dipertahankan tanpa perubahan (checksum diverifikasi setiap kali dijalankan).
- [x] Transformasi dan parameter terdokumentasi (`catatan-cleaning.md`, `model_konfigurasi.json`).
- [x] Angka konsisten pada semua artefak (artikel, dasbor, dan presentasi membaca `tables/`).
- [x] Sitasi dataset dan pustaka lengkap (APA).
- [x] Data terbatas tidak dipublikasikan ulang (`.gitignore`).
- [x] Kode bebas token dan kredensial.
- [x] Bias dan keterbatasan dijelaskan.
- [ ] Petunjuk reproduksi diuji penuh dengan data asli (`python run_all.py`; isi bagian 3 laporan uji reproduksibilitas).
- [ ] Seluruh anggota memahami alur proyek (latihan presentasi bersama).
