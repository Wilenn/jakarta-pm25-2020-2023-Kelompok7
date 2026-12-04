# Revisi hasil Tugas 1

Perbaikan administrasi repositori yang ditemukan saat memeriksa paket Tugas 1. Isi ilmiah proposal (judul, pertanyaan analitik, rancangan model, angka audit) tidak diubah.

| No. | Temuan | Perbaikan |
| --- | --- | --- |
| 1 | README memuat klaim bahwa data dikecualikan lewat `.gitignore`, tetapi berkas `.gitignore` tidak ada. | Menambahkan `.gitignore` yang mengecualikan isi `data/raw/` dan `data/processed/`, lingkungan Python, dan berkas sistem. |
| 2 | Berkas `.DS_Store` (sampah macOS) ikut dalam paket. | Dihapus dan dimasukkan ke `.gitignore`. |
| 3 | Nama PDF proposal tidak sama dengan tautan di README. | PDF diganti nama menjadi `Tugas1_2410631250113_Waylend_Yutani_Kelompok07.pdf` sesuai README dan format penamaan tugas. |
| 4 | README menaut ke berkas `.docx` yang tidak ada. | Tautan dihapus. |
| 5 | README menaut ke `docs/Panduan_Push_GitHub.md` yang tidak ada. | Panduan ditambahkan. |
| 6 | Struktur direktori belum memuat `figures/` dan `tables/` yang diminta Tugas 2. | Kedua folder ditambahkan. |
| 7 | `matplotlib` belum tercatat di dependensi pengolahan. | Ditambahkan ke `requirements.txt` untuk EDA. |
