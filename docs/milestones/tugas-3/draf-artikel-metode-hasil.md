# Draf bagian Metode Analitik dan Hasil

Analisis dan Prediksi Konsentrasi PM2.5 di DKI Jakarta Berdasarkan Data Historis Kualitas Udara Tahun 2020–2023 · Kelompok 7 · Tugas 3

## 4 Metode analitik

### 4.1 Rancangan peramalan
Penelitian meramalkan rata-rata PM2.5 harian (µg/m³) satu hari ke depan pada dua stasiun, Jakarta Selatan dan Jakarta Pusat. Unit evaluasi adalah satu hari kalender WIB pada satu stasiun. Untuk hari target t, hanya informasi sampai hari t−1 yang dipakai. Fitur terdiri atas konsentrasi harian pada t−1, t−2, t−3, t−7, dan t−14, rata-rata tujuh hari sebelumnya, bulan dan hari dalam minggu (pasangan sinus dan kosinus), serta indikator stasiun, sehingga berjumlah sebelas. Lag dihitung pada kalender lengkap per stasiun agar bermakna hari kalender, dan tidak ada imputasi label maupun fitur [1].

### 4.2 Baseline dan model
Dua baseline dibandingkan: persistensi (nilai hari sebelumnya) dan rata-rata target latih per stasiun. Model lanjutan adalah regresi linear dengan standardisasi fitur kontinu di dalam pipeline dan Random Forest [2] dengan grid 18 konfigurasi (`n_estimators` 200 atau 500, `max_depth` 5, 10, atau tanpa batas, `min_samples_leaf` 1, 3, atau 5; `random_state` 42).

### 4.3 Pembagian waktu dan pemilihan model
Pembagian mengikuti tahun hari target: 2020–2021 untuk pelatihan (1.269 stasiun–hari), 2022 untuk validasi (593), dan 2023 untuk pengujian akhir (546). Kandidat dipilih dari rata-rata MAE kedua stasiun pada validasi dengan bobot sama; bila sama hingga tiga desimal, dipilih model yang lebih sederhana. Setelah itu model dilatih ulang pada 2020–2022 (1.862 baris) dan diuji pada 2023 tanpa pemilihan ulang parameter [3]. Pengujian dilakukan satu hari ke depan dengan model yang dibekukan, sebagai simulasi berbasis arsip.

### 4.4 Metrik dan evaluasi tambahan
MAE adalah metrik utama; RMSE dan R² menjadi pendamping, seluruhnya dilaporkan per stasiun dan gabungan beserta jumlah sampel. Penurunan galat terhadap persistensi dihitung sebagai (MAE baseline − MAE model) / MAE baseline. Kestabilan diperiksa melalui tiga lipatan jendela meluas menurut tahun target, enam seed Random Forest, dan bootstrap blok tujuh hari dengan 2.000 ulangan. Analisis galat meliputi galat per bulan, per tingkat konsentrasi, residual, dan hari dengan galat terbesar. Kepentingan fitur dihitung melalui permutasi pada data validasi dan ditafsirkan secara deskriptif.

## 5 Hasil

### 5.1 Pemilihan model
Pada validasi 2022, regresi linear menghasilkan skor utama 8,285 µg/m³, Random Forest terbaik (`n_estimators` 200, `max_depth` 5, `min_samples_leaf` 3) 8,336, persistensi 9,063, dan rata-rata latih 10,989. Regresi linear terpilih. Konfigurasi Random Forest yang lebih dalam menghasilkan galat validasi lebih besar (hingga 8,63).

### 5.2 Hasil uji 2023
| Model | MAE Selatan | MAE Pusat | Skor utama (MAE) | RMSE gabungan | R² gabungan |
| --- | --- | --- | --- | --- | --- |
| Rata-rata latih | 11,27 | 13,05 | 12,16 | 14,59 | −0,11 |
| Persistensi | 7,64 | 6,97 | 7,31 | 9,42 | 0,54 |
| Regresi linear (terpilih) | 7,30 | 6,41 | 6,85 | 8,56 | 0,62 |
| Random Forest (terbaik validasi) | 7,10 | 6,38 | 6,74 | 8,45 | 0,63 |

Regresi linear menurunkan MAE sebesar 6,2% terhadap persistensi (Random Forest 7,8%). Pada bootstrap blok, selisih skor utama regresi linear terhadap persistensi adalah −0,48 µg/m³ (interval 95%: −0,90 sampai −0,03) dan untuk Random Forest −0,61 (−1,02 sampai −0,22). Perbaikan konsisten tetapi kecil; interval regresi linear mendekati nol. Lipatan 2021, 2022, dan 2023 menunjukkan regresi linear lebih rendah daripada persistensi pada ketiga tahun, dan seed Random Forest hanya menggeser skor uji dalam rentang 6,74–6,78.

### 5.3 Analisis galat
Residual regresi linear hampir tidak berautokorelasi (0,04 pada lag 1 hari) sedangkan residual persistensi berautokorelasi negatif (−0,23), mengisyaratkan bahwa model linear memanfaatkan informasi riwayat lebih baik daripada menyalin hari sebelumnya. Galat bergantung pada tingkat konsentrasi: pada hari teramati di atas 50 µg/m³ (89 hari), regresi linear menyatakan terlalu rendah rata-rata 11,5 µg/m³ (MAE 11,5), sedangkan pada hari di bawah 20 µg/m³ (95 hari) terlalu tinggi rata-rata 6,7 µg/m³. Pola penyempitan ke arah rata-rata ini lazim pada model regresi dan Random Forest yang meratakan prediksi. Galat tertinggi per bulan terjadi pada Mei di Jakarta Selatan (21 hari; MAE 11,4), sedangkan Jakarta Selatan tidak memiliki sampel uji pada Juni–Agustus.

### 5.4 Pentingnya fitur dan sensitivitas
Mengacak `lag_1` menaikkan MAE validasi sekitar 2,9 µg/m³, jauh melebihi fitur lain (maksimum 0,22 untuk rata-rata tujuh hari). Hasil ini menunjukkan bahwa kontribusi prediktif terbesar berasal dari konsentrasi hari sebelumnya dan sejalan dengan korelasi pada Tugas 2; ini bukan bukti bahwa konsentrasi kemarin menyebabkan konsentrasi hari ini. Mengeluarkan Jakarta Pusat 1–26 Juli 2022 mengubah skor uji kurang dari 0,01 µg/m³, dan mengeluarkan Januari–Juni 2020 dari data latih sedikit menaikkan galat uji (6,89 untuk regresi linear).

### 5.5 Perbandingan dengan penelitian terdahulu
Al Arsy dan Yasir (2025) melaporkan MAE 14,44, RMSE 18,75, dan R² 0,61 untuk Random Forest pada data 2015–2024 [4]. Skor kami pada 2023 (MAE 6,7–6,9; R² 0,62–0,63) tidak dapat disimpulkan lebih baik karena dataset, agregasi, periode, dan rancangan evaluasi berbeda. Abstrak penelitian lain di repositori IPB University melaporkan, untuk Random Forest pada data per jam lima SPKU 2021–2025 dengan variabel meteorologi, MAE 6,66–8,56 µg/m³ dan R² 0,64–0,80 pada horizon satu jam, serta R² 0,19–0,42 pada horizon 24 jam [5]. Rancangan kami berbeda (rata-rata harian, tanpa meteorologi), sehingga perbandingan hanya menunjukkan bahwa orde besar galat tidak janggal, bukan keunggulan. Temuan bahwa persistensi sulit dikalahkan pada deret yang kuat berkorelasi sejalan dengan praktik menjadikan metode naif sebagai tolok ukur dalam peramalan [3].

## Referensi
1. Dokumen Tugas 2 Kelompok 7: kamus data dan catatan cleaning.
2. Scikit-learn Developers. RandomForestRegressor. https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestRegressor.html
3. Hyndman, R. J., dan Athanasopoulos, G. 2021. Forecasting Principles and Practice, edisi ketiga. OTexts. https://otexts.com/fpp3/
4. Al Arsy, M. N. A., dan Yasir, A. M. 2025. PM2.5 Concentration Prediction Model in Jakarta Area Using Random Forest Algorithm. JoCPES, 5(1). https://doi.org/10.63581/JoCPES.v5i1.04 (angka dari abstrak).
5. Repositori IPB University. Pemodelan Prediksi Konsentrasi PM2.5 di DKI Jakarta menggunakan Random Forest berbasis Variabel Meteorologi dan Musim. https://repository.ipb.ac.id/handle/123456789/174966 (angka dari abstrak; penulis dan tahun belum diverifikasi).
