# Analisis dan Prediksi Konsentrasi PM2.5 di DKI Jakarta Berdasarkan Data Historis Kualitas Udara Tahun 2020–2023

Waylend Yutani dan Fakhri Hauzan Akbar · Kelompok 7

Draf bagian Pendahuluan dan Tinjauan Pustaka untuk Tugas 1. Cakupan empiris adalah dua lokasi pemantauan di Jakarta Pusat dan Jakarta Selatan.

## 1 Pendahuluan

Konsentrasi partikel halus PM2.5 merupakan salah satu parameter penting dalam pengamatan kualitas udara. PM2.5 mencakup partikel berdiameter 2,5 mikrometer atau lebih kecil yang dapat terhirup jauh ke dalam sistem pernapasan [1]. Data pengamatan yang tersusun menurut waktu memungkinkan kajian mengenai perubahan konsentrasi, perbedaan lokasi, dan kemampuan pola historis untuk memberikan perkiraan kondisi berikutnya.

Penggunaan data kualitas udara publik memerlukan pemeriksaan makna setiap variabel. Konsentrasi dalam µg/m³ dan indeks pencemar mempunyai satuan serta interpretasi yang berbeda. Kekeliruan memperlakukan indeks sebagai konsentrasi dapat membuat judul, target, dan pembahasan penelitian tidak konsisten. Penelitian ini menetapkan konsentrasi PM2.5 sebagai variabel utama dan menggunakan parameter airnow.pm25 melalui layanan EPA RSIG [2].

Penelitian dibatasi pada dua lokasi yang dipadankan dengan stasiun Kedutaan Amerika Serikat di Jakarta Pusat dan Jakarta Selatan. Lokasi tersebut tercantum dalam laporan DLH DKI Jakarta tahun 2023 [3]. Judul yang menyebut DKI Jakarta menunjukkan wilayah tempat studi dilakukan; hasil dua stasiun tidak dianggap sebagai estimasi rata-rata seluruh kota ataupun paparan seluruh penduduknya.

Snapshot 6 September 2026 untuk periode 2020–2023 menghasilkan 65.060 rekaman per jam dari 70.128 slot kalender yang diharapkan. Cakupan keseluruhan sebesar 92,77%, tetapi kehilangan pengamatan tidak merata. Stasiun Jakarta Selatan memiliki celah panjang pada Mei–Agustus 2023. Karena hilangnya data dapat mengubah periode yang terwakili, kelengkapan diperlakukan sebagai bagian dari analisis, bukan sekadar persoalan teknis sebelum pemodelan.

Penelitian bertujuan mendeskripsikan distribusi dan pola temporal konsentrasi pada masing-masing stasiun, membandingkan kedua lokasi pada tanggal yang sama, serta menguji kemampuan riwayat konsentrasi untuk meramalkan satu hari berikutnya. Pertanyaan prediktif dijawab dengan membandingkan regresi linear dan Random Forest terhadap baseline persistensi serta rata-rata data latih. Pengujian menggunakan periode lebih baru daripada pelatihan untuk menyesuaikan urutan informasi pada peramalan.

Kontribusi yang diharapkan adalah alur analisis yang dapat ditelusuri dari berkas sumber hingga tabel evaluasi. Alur ini mencatat satuan, zona waktu, aturan kelengkapan, fitur historis, dan jumlah sampel pada setiap pembagian data. Penelitian tidak mengusulkan algoritma baru atau menjanjikan keunggulan model sebelum pengujian dilakukan. Manfaat model akan dinilai dari galat terhadap baseline pada data yang sama.

## 2 Tinjauan Pustaka

### 2.1 Konsentrasi harian dan mutu pengamatan

Konsentrasi harian dibentuk dari pengamatan per jam pada hari kalender WIB. Dalam penelitian ini, suatu hari mempunyai target yang dapat digunakan bila sedikitnya 18 jam memenuhi syarat mutu. Hari yang tidak memenuhi syarat tetap berada dalam kalender dengan target kosong. Aturan ini menghasilkan 2.700 stasiun–hari dan merupakan keputusan metodologis proyek, bukan sertifikasi regulatori.

AirNow menjelaskan bahwa data yang dipublikasikan bersifat awal dan belum menjalani seluruh validasi untuk data regulatori AQS [4]. Karena itu, versi unduhan dan checksum perlu dipertahankan untuk mengidentifikasi sumber angka yang dipakai. Nilai ekstrem tidak otomatis dihapus dan nilai nol tidak otomatis dinyatakan hilang tanpa bukti mutu tambahan.

### 2.2 Riwayat konsentrasi sebagai prediktor

Fitur lag menyatakan nilai pada selang hari tertentu sebelum target. Rata-rata bergerak merangkum beberapa hari historis, sedangkan kalender dapat mewakili pola berulang. Penelitian ini menggunakan lag 1, 2, 3, 7, dan 14 hari serta rata-rata tujuh hari sebelumnya. Perhitungan dilakukan terpisah per stasiun pada kalender lengkap agar kekosongan tidak memperpendek jarak waktu antarhari.

Hubungan antara nilai historis dan target merupakan hubungan statistik. Interpretasi sebab perubahan konsentrasi membutuhkan rancangan dan variabel tambahan. Tanpa data meteorologi atau emisi, model dalam penelitian ini mengevaluasi manfaat prediktif riwayat pengamatan, bukan mengidentifikasi penyebab pencemaran.

### 2.3 Baseline dan model lanjutan

Persistensi menetapkan nilai hari sebelumnya sebagai prediksi, sedangkan baseline rata-rata memakai rerata target data latih per stasiun. Regresi linear menjadi pembanding aditif yang sederhana. Random Forest menggabungkan banyak pohon keputusan untuk mempelajari pola nonlinier [7]. Seluruh metode memakai tanggal evaluasi yang sama sehingga perbedaan galat tidak berasal dari perbedaan sampel.

Al Arsy dan Yasir (2025) menerapkan Random Forest untuk konsentrasi PM2.5 Jakarta menggunakan data 2015–2024 [5]. Studi ini memberi alasan memilih Random Forest sebagai kandidat. Perdana dan Muklason (2023) meneliti peramalan ISPU Jakarta melalui ARIMAX–LSTM dengan variabel eksternal [6]. Kedua studi berbeda target atau rancangan dari penelitian ini sehingga angka evaluasinya tidak dijadikan pembanding langsung.

### 2.4 Evaluasi berdasarkan urutan waktu

Evaluasi peramalan menggunakan informasi masa lalu untuk menilai prediksi pada waktu berikutnya [8]. Rancangan penelitian memakai 2020–2021 sebagai data latih, 2022 sebagai validasi, dan 2023 sebagai uji akhir. Setelah persyaratan target serta fitur lengkap diterapkan, ketiga bagian memiliki 1.269, 593, dan 546 stasiun–hari. Penggabungan latih dan validasi dilakukan hanya setelah model serta parameter terpilih.

MAE merupakan metrik utama karena menunjukkan rata-rata besar galat dalam satuan target. RMSE melengkapi penilaian dengan kepekaan lebih besar terhadap galat tinggi, sedangkan R² dilaporkan sebagai ukuran pendamping. Skor utama merata-ratakan MAE kedua stasiun dengan bobot sama. Standardisasi yang mempelajari statistik dari data hanya dipasang pada periode pelatihan untuk mencegah kebocoran informasi [9].

Rancangan ini menempatkan mutu data, baseline, dan pemisahan waktu sebagai dasar penilaian. Hasil pemodelan serta pembahasannya akan ditambahkan setelah persetujuan dataset dan pelaksanaan eksperimen. Kesimpulan akhir harus menyertakan jumlah sampel dan keterbatasan periode yang benar-benar teramati.

## Referensi

1. U.S. EPA. [Particulate Matter PM Basics](https://www.epa.gov/pm-pollution/particulate-matter-pm-basics).
2. U.S. EPA. [Web Access to RSIG Data](https://www.epa.gov/hesc/web-access-rsig-data).
3. DLH DKI Jakarta. [Laporan kegiatan pemantauan kualitas udara tahun 2023](https://lingkunganhidup.jakarta.go.id/uploads/images/galery/udara-2023-kegiatan_20250702130114.pdf), Tabel 1.
4. AirNow. [About the Data](https://www.airnow.gov/about-the-data/).
5. Al Arsy, M. N. A., dan Yasir, A. M. 2025. PM2.5 Concentration Prediction Model in Jakarta Area Using Random Forest Algorithm. *JoCPES*, 5(1). [DOI 10.63581/JoCPES.v5i1.04](https://doi.org/10.63581/JoCPES.v5i1.04).
6. Perdana, D., dan Muklason, A. 2023. Machine Learning untuk Peramalan Kualitas Indeks Standar Pencemar Udara DKI Jakarta dengan Metode Hibrid ARIMAX-LSTM. *ILKOMNIKA*, 5(3). [DOI 10.28926/ilkomnika.v5i3.588](https://doi.org/10.28926/ilkomnika.v5i3.588).
7. Scikit-learn Developers. [RandomForestRegressor](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestRegressor.html).
8. Hyndman, R. J., dan Athanasopoulos, G. 2021. *Forecasting Principles and Practice*, edisi ketiga. [Time series cross-validation](https://otexts.com/fpp3/tscv.html).
9. Scikit-learn Developers. [Common pitfalls and recommended practices](https://scikit-learn.org/stable/common_pitfalls.html).

Sumber web diakses 6 September 2026. Ringkasan kedua penelitian terdahulu mengacu pada abstrak dan metadata penerbit. Angka audit dihitung dari snapshot sumber yang dicatat pada manifest proyek.
