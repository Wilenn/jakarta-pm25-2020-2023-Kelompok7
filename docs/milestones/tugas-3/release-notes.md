# Tugas 3 Analisis Lanjutan, Evaluasi, dan Penilaian Risiko

Kelompok 7 — Waylend Yutani dan Fakhri Hauzan Akbar.

Rilis ini memuat kode model dan evaluasi (`src/model_utils.py`, `run_experiment.py`, `error_analysis.py`), tabel metrik dan analisis galat (`tables/`), gambar hasil (`figures/`), catatan eksperimen, penilaian risiko, dan draf bagian Metode Analitik dan Hasil artikel (`docs/milestones/tugas-3/`).

Peramalan PM2.5 harian satu hari ke depan dengan latih 2020–2021, validasi 2022, dan uji 2023 (546 stasiun–hari). Regresi linear terpilih pada validasi; pada uji 2023 skor utama MAE 6,85 µg/m³ dibanding 7,31 untuk persistensi (penurunan 6,2%), dengan galat sistematis pada hari konsentrasi tinggi. Seed 42; versi perangkat lunak dicatat pada `tables/model_konfigurasi.json`.

Data observasi dan prediksi tingkat baris tidak diunggah; dapat diperoleh ulang dengan `python src/download_data.py` lalu menjalankan skrip secara berurutan.
