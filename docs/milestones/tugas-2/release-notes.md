# Tugas 2 Akuisisi, Kualitas Data, dan EDA

Kelompok 7 — Waylend Yutani dan Fakhri Hauzan Akbar.

Rilis ini memuat kode akuisisi, profiling, cleaning, integrasi, transformasi, dan EDA (`src/`), kamus data, catatan cleaning, revisi hasil Tugas 1, draf bagian Data dan Persiapan Data artikel, serta tabel dan gambar EDA (`tables/`, `figures/`).

Data mentah (empat TSV) diverifikasi dengan SHA-256 terhadap manifest snapshot 6 September 2026. Profiling tidak menemukan nilai kosong, duplikasi, ataupun perubahan skema; masalah utama adalah celah waktu (cakupan jam 92,77%, terpanjang 2.357 jam di Jakarta Selatan pada 2023). Dua pola data perlu ditinjau: selisih antarstasiun pada awal 2020 dan nilai rendah di Jakarta Pusat pada awal Juli 2022. Nilai ekstrem tidak dihapus.

Data observasi tidak diunggah ke GitHub karena izin redistribusi belum dipastikan; data dapat diperoleh ulang dengan `python src/download_data.py`.
