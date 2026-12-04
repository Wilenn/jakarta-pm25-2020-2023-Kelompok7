# Revisi Tugas 1–3 untuk final project

Kelompok 7 · Tugas 4. Perubahan yang dibuat agar Tugas 1–4 menjadi satu penelitian yang konsisten.

| No. | Asal | Revisi | Berkas |
| --- | --- | --- | --- |
| 1 | Tugas 1–3 | Tiga draf artikel terpisah (Pendahuluan–Tinjauan Pustaka, Data, Metode–Hasil) digabung dan ditulis ulang menjadi satu artikel jurnal dengan Pembahasan, Kesimpulan, Deklarasi, dan Daftar Pustaka tunggal bernomor. | `article/artikel_final.md`, `article/artikel_final.pdf` |
| 2 | Tugas 1–3 | Daftar pustaka disatukan (17 sumber). Rujukan repositori IPB yang pada Tugas 3 ditandai "penulis dan tahun belum diverifikasi" kini lengkap: Hartini (2026), skripsi IPB University. Ditambahkan rujukan baku mutu (WHO 2021, PP 22/2021), Breiman (2001), Pedregosa dkk. (2011), Künsch (1989), Wilkinson dkk. (2016), dan Sandve dkk. (2013). | artikel |
| 3 | Tugas 3 | Temuan baru dari `tables/error_per_tingkat_uji.csv` dimasukkan ke Pembahasan: pada hari > 50 µg/m³ dan < 20 µg/m³ persistensi lebih akurat daripada regresi linear; keunggulan model berasal dari hari 20–50 µg/m³. | artikel Bagian 4.6 dan 5 |
| 4 | Tugas 3 | Kalimat sensitivitas yang berbeda antara penilaian risiko dan draf artikel diseragamkan (uji < 0,01; validasi < 0,04 µg/m³). | `docs/milestones/tugas-3/penilaian-risiko.md` |
| 5 | Tugas 1 | `requirements.txt` disamakan dengan versi eksperimen (pandas 3.0.6, numpy 2.5.4); `environment.yml` ditambahkan. | akar repositori |
| 6 | Tugas 2–3 | *Encoding* UTF-8 eksplisit dan pesan galat yang menunjukkan langkah yang terlewat. | `src/*.py` |
| 7 | Tugas 4 | Ditambahkan `run_all.py`, `src/verify_reproduction.py`, `tests/smoke_test_sintetis.py`, rujukan hasil di `reports/reproducibility/referensi/`. | lihat README |
| 8 | Tugas 1 | README ditulis ulang untuk rilis `final`; panduan GitHub diperbarui untuk tag `final`; `CITATION.cff` ditambahkan. | `README.md`, `docs/Panduan_Push_GitHub.md` |
| 9 | Tugas 1 | Afiliasi dilengkapi: Program Studi Sistem Informasi, Fakultas Ilmu Komputer, Universitas Singaperbangsa Karawang. | artikel, presentasi |
| 10 | Tugas 1 | Paket Tugas 1 asli dicocokkan dengan repositori: proposal, data card, draf artikel, kode, manifest, dan PDF identik; `missing_intervals.csv` hanya berbeda urutan baris. Tidak ada isi Tugas 1 yang hilang. | — |
| 11 | Tugas 1 | Artikel diselaraskan dengan proposal: kontribusi penulis mengikuti pembagian tugas bagian 5.5–5.6; kriteria keberhasilan bagian 4.9 dievaluasi di Pembahasan; larangan menafsirkan perbedaan antartahun sebagai efek pandemi (bagian 5.1) dicantumkan di Keterbatasan; rujukan AQCSV, DLH (hlm. 7 dan 18), nama jurnal JoCPES, dan lisensi ScienceHub EPA disamakan dengan proposal. | artikel |
| 12 | Tugas 1–3 | Artikel final diberi halaman cover dengan format yang sama seperti laporan Tugas 1–3 (logo Unsika, penyusun dan NPM, Kelompok 07, program studi, tanggal). | `article/artikel_final.pdf` |

Isi ilmiah (pertanyaan analitik, aturan 18 jam, fitur, pembagian waktu, model terpilih, dan seluruh angka hasil) tidak berubah. Semua angka dalam artikel dan presentasi dibaca dari `tables/` dan `reports/audit/`.
