# Rilis `final` — Final Project Kelompok 7

Analisis dan Prediksi Konsentrasi PM2.5 di DKI Jakarta Berdasarkan Data Historis Kualitas Udara Tahun 2020–2023. Waylend Yutani dan Fakhri Hauzan Akbar, Program Studi Sistem Informasi, Universitas Singaperbangsa Karawang.

Rilis ini menyatukan Tugas 1–4 menjadi satu penelitian:

- **Artikel jurnal final** (sumber Markdown dan PDF) di `article/`.
- **Presentasi final** `Presentasi_Kelompok07.pdf` (dan `.pptx`) di `presentation/`.
- **Laporan uji reproduksibilitas** dan revisi Tugas 1–3 di `docs/milestones/tugas-4/`.
- **Satu perintah untuk membangun ulang semua hasil**: `python run_all.py`, diikuti verifikasi otomatis terhadap rujukan rilis (`reports/reproducibility/`).
- Perbaikan dependensi (versi disamakan dengan eksperimen), *encoding*, dan pesan galat; `environment.yml`; uji asap dengan data sintetis.

Hasil utama: regresi linear terpilih pada validasi 2022; pada uji 2023 rata-rata MAE dua stasiun 6,85 µg/m³ dibanding 7,31 µg/m³ untuk persistensi (turun 6,2%; interval bootstrap selisih −0,90 sampai −0,03 µg/m³). Model meremehkan hari berkonsentrasi di atas 50 µg/m³.

Data observasi tidak diredistribusikan; dapat diperoleh ulang dengan `python src/download_data.py` (snapshot 6 September 2026, diverifikasi SHA-256). Kode berlisensi MIT.
