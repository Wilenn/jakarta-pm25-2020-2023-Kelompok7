# Draf bagian Data dan Persiapan Data

Analisis dan Prediksi Konsentrasi PM2.5 di DKI Jakarta Berdasarkan Data Historis Kualitas Udara Tahun 2020–2023 · Kelompok 7 · Tugas 2

## 3 Data dan Persiapan Data

### 3.1 Sumber dan akuisisi

Data berupa konsentrasi PM2.5 per jam (µg/m³) pada dua lokasi pemantauan yang dipadankan dengan stasiun Kedutaan Amerika Serikat di Jakarta Selatan (kode situs 360JK1010001) dan Jakarta Pusat (360JK1010002). Data disalurkan oleh AirNow dan diunduh melalui layanan web EPA Remote Sensing Information Gateway (RSIG) dengan parameter `airnow.pm25` [1], [2]. Empat permintaan tahunan mencakup kotak wilayah bujur 106,6–107,1 dan lintang −6,5 sampai −6,0 dengan batas waktu yang disetarakan ke WIB. Akses pertama dilakukan pada 6 September 2026. Pada Tugas 2 keempat berkas diunduh kembali dan diperiksa dengan SHA-256; seluruh checksum serta jumlah baris identik dengan manifest snapshot, sehingga analisis memakai data yang sama dengan audit pada Tugas 1. Berkas mentah disimpan tanpa perubahan.

### 3.2 Struktur dan kualitas data

Setiap berkas berformat TSV dengan enam kolom, dan skema identik pada keempat berkas. Seluruhnya terdapat 65.060 rekaman (31.518 Jakarta Selatan dan 33.542 Jakarta Pusat). Tidak ditemukan nilai kosong, nilai yang tidak dapat dibaca sebagai angka, duplikasi pasangan stasiun–waktu, nilai negatif, ataupun rekaman di luar periode 2020–2023. Setiap stasiun hanya memiliki satu ID RSIG dan satu pasang koordinat, sesuai dengan koordinat acuan laporan DLH DKI Jakarta [3]. Semua kode kendali mutu bernilai 0, yang dalam spesifikasi AQCSV berarti valid [4]; hal itu tidak dianggap sertifikasi regulatori karena data AirNow bersifat awal [2].

Masalah utama data adalah ketidaklengkapan waktu, bukan kesalahan isi. Dari 70.128 slot jam pada kalender lengkap, 5.068 slot tidak memiliki rekaman (cakupan 92,77%). Celah terpanjang ialah 2.357 jam pada Jakarta Selatan (22 Mei–28 Agustus 2023), sehingga cakupan stasiun tersebut pada 2023 hanya 70,63%. Jakarta Pusat memiliki celah 493 jam pada November–Desember 2023.

### 3.3 Pemeriksaan nilai ekstrem dan anomali

Nilai per jam berkisar 0–204 µg/m³ di Jakarta Selatan dan 0–168 µg/m³ di Jakarta Pusat dengan distribusi condong ke kanan (skewness 1,14 dan 1,02). Terdapat 49 nilai nol. Berdasarkan pagar IQR 1,5, sebanyak 713 jam (Selatan) dan 599 jam (Pusat) ditandai, tetapi tidak ada nilai di atas 500 µg/m³ dan tidak ada urutan nilai identik berulang yang mencurigakan. Nilai ekstrem tidak dihapus karena kenaikan konsentrasi yang tajam dapat bersifat nyata dan tidak ada bukti mutu yang mendukung pengecualian.

Dua pola perlu diperhatikan. Pertama, pada Januari–Juni 2020 selisih median harian antara Jakarta Pusat dan Selatan sekitar −14 sampai −15 µg/m³, lalu mengecil mulai Juli 2020. Kedua, setelah celah data pada 27–30 Juni 2022, Jakarta Pusat tercatat 2,6–4,8 µg/m³ pada 1–5 Juli 2022 ketika Jakarta Selatan 21–73 µg/m³, dan baru mendekati kondisi sebelumnya sekitar 12 Juli. Penyebab kedua pola ini belum dapat ditentukan dari data yang tersedia; keduanya dicatat sebagai temuan, bukan dikoreksi.

### 3.4 Persiapan data

Waktu UTC dikonversi ke WIB, kode situs, kode parameter, dan kode mutu diurai dari kolom `SITE_NAME`, lalu kalender jam lengkap dibentuk untuk setiap stasiun dengan slot tanpa rekaman ditandai kosong. Target harian adalah rata-rata jam yang valid pada hari kalender WIB, dihitung hanya bila sedikitnya 18 dari 24 jam tersedia. Aturan ini menghasilkan 2.700 target dari 2.922 stasiun–hari, dan 222 hari dibiarkan kosong tanpa interpolasi. Fitur lag 1, 2, 3, 7, dan 14 hari serta rata-rata tujuh hari sebelumnya dihitung per stasiun pada kalender harian lengkap sehingga selalu berarti hari kalender [5]. Setelah syarat target dan fitur dipenuhi, tersedia 2.408 baris pemodelan: 1.269 untuk pelatihan (2020–2021), 593 untuk validasi (2022), dan 546 untuk pengujian (2023).

### 3.5 Gambaran awal data

Rata-rata target harian ialah 37,4 µg/m³ di Jakarta Selatan (1.309 hari) dan 33,0 µg/m³ di Jakarta Pusat (1.391 hari). Kedua stasiun menunjukkan pola musiman: rata-rata bulanan tertinggi pada Juni–Agustus dan terendah pada Januari–Februari. Pada tanggal yang sama (1.256 hari berpasangan), korelasi kedua stasiun 0,87 dan Jakarta Pusat rata-rata 5,9 µg/m³ lebih rendah. Pada data latih, korelasi dengan nilai sehari sebelumnya sekitar 0,72–0,73 dan menurun menjadi 0,40–0,44 pada lag 14 hari. Hubungan ini bersifat statistik dan tidak ditafsirkan sebagai sebab.

### Referensi

1. U.S. EPA. Web Access to RSIG Data. https://www.epa.gov/hesc/web-access-rsig-data
2. AirNow. About the Data. https://www.airnow.gov/about-the-data/
3. DLH Provinsi DKI Jakarta. Laporan kegiatan pemantauan kualitas udara tahun 2023, Tabel 1.
4. AirNow. Air Quality Data CSV AQCSV Format Specification, versi 3.1, Tabel 7.
5. Hyndman, R. J., dan Athanasopoulos, G. 2021. Forecasting Principles and Practice, edisi ketiga. OTexts.
