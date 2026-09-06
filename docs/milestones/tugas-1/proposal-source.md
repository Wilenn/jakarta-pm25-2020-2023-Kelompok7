# RINGKASAN PROPOSAL

Penelitian ini mengusulkan analisis pola historis dan peramalan konsentrasi PM2.5 satu hari ke depan pada dua stasiun pemantauan di DKI Jakarta selama 2020–2023. Data konsentrasi per jam diperoleh dari layanan AirNow melalui U.S. Environmental Protection Agency Remote Sensing Information Gateway (EPA RSIG), kemudian diubah menjadi rata-rata harian dalam Waktu Indonesia Barat. Cakupan empiris penelitian adalah lokasi Jakarta Pusat dan Jakarta Selatan yang dipadankan dengan stasiun Kedutaan Amerika Serikat dalam laporan DLH DKI Jakarta.

Audit awal atas snapshot 6 September 2026 memperoleh 65.060 rekaman dari 70.128 slot jam yang diharapkan. Sebanyak 2.700 dari 2.922 stasiun–hari memenuhi aturan minimal 18 jam pengamatan. Setelah persyaratan riwayat untuk fitur diterapkan, tersedia 2.408 stasiun–hari untuk pemodelan. Ketidaklengkapan terbesar terdapat pada stasiun Jakarta Selatan pada 2023 sehingga kesimpulan harus dibatasi pada waktu dan lokasi yang teramati.

Metode yang direncanakan adalah statistik deskriptif, visualisasi deret waktu, regresi linear, dan Random Forest. Dua baseline, yaitu nilai hari sebelumnya dan rata-rata data latih per stasiun, menjadi pembanding. Data 2020–2021 digunakan untuk pelatihan, 2022 untuk validasi, dan 2023 untuk pengujian akhir. MAE menjadi metrik utama, disertai RMSE dan R². Proposal ini menyajikan hasil audit data dan rancangan evaluasi; kinerja model belum dihitung.

Kata kunci: PM2.5, Jakarta, data publik, deret waktu, Random Forest, peramalan harian.

# BAB I PENDAHULUAN

## 1.1 Latar belakang

PM2.5 merupakan partikel berdiameter 2,5 mikrometer atau lebih kecil. Ukurannya yang halus memungkinkan partikel terhirup jauh ke dalam sistem pernapasan sehingga pengamatan konsentrasinya penting dalam kajian kualitas udara [1]. Data historis dapat digunakan untuk menjelaskan perubahan konsentrasi pada lokasi tertentu dan menilai seberapa jauh pola masa lalu membantu memperkirakan kondisi berikutnya.

Laporan kualitas udara DLH DKI Jakarta memuat lokasi pemantauan milik Kedutaan Amerika Serikat di Jakarta Pusat dan Jakarta Selatan [2]. Dua lokasi tersebut memberikan dasar studi berbasis pengamatan, tetapi belum cukup untuk menggambarkan seluruh wilayah DKI Jakarta. Karena itu, nama wilayah pada judul penelitian merujuk pada lokasi studi, bukan estimasi rata-rata paparan seluruh penduduk Jakarta.

Tantangan penelitian terletak pada ketepatan satuan, kelengkapan waktu, dan evaluasi prediksi. Kolom yang menyatakan indeks pencemar tidak dapat langsung diperlakukan sebagai konsentrasi dalam µg/m³. Penelitian ini memakai parameter airnow.pm25 yang menyatakan konsentrasi. Setiap kekosongan waktu dipertahankan dalam kalender lengkap agar pola yang dipelajari dan jumlah sampel evaluasi dapat ditelusuri.

<!-- PAGE -->
# BAB I PENDAHULUAN

## 1.2 Rumusan masalah dan tujuan

Masalah utama penelitian adalah bagaimana merangkum pola konsentrasi PM2.5 pada dua lokasi dengan data yang tidak sepenuhnya lengkap, serta menilai kemampuan riwayat konsentrasi untuk meramalkan satu hari berikutnya. Pemodelan harus menggunakan informasi yang tersedia sebelum hari target dan diuji pada periode yang lebih baru.

Tujuan penelitian adalah menghasilkan deskripsi kualitas serta pola temporal data, membangun peramalan harian yang dapat direproduksi, dan membandingkan metode lanjutan dengan baseline sederhana pada himpunan evaluasi yang sama. Penelitian juga mendokumentasikan batas keterwakilan spasial dan dampak hilangnya pengamatan terhadap hasil.

## 1.3 Pertanyaan analitik

| Kode | Pertanyaan | Luaran yang direncanakan |
| --- | --- | --- |
| PA1 | Bagaimana distribusi dan pola bulanan konsentrasi PM2.5 pada masing-masing stasiun selama 2020–2023? | Statistik deskriptif, deret waktu, dan boxplot bulanan. |
| PA2 | Bagaimana perbedaan konsentrasi pada kedua stasiun ketika dibandingkan pada tanggal pengamatan yang sama? | Selisih harian berpasangan dan ringkasan per bulan beserta jumlah hari. |
| PA3 | Seberapa kuat hubungan konsentrasi harian dengan konsentrasi pada 1, 2, 3, 7, dan 14 hari sebelumnya dalam data latih? | Korelasi per stasiun menggunakan pasangan tanggal yang tersedia. |
| PA4 | Apakah regresi linear atau Random Forest menghasilkan galat prediksi satu hari ke depan yang lebih rendah daripada baseline? | MAE, RMSE, R², serta perbandingan galat per stasiun dan gabungan. |

## 1.4 Ruang lingkup dan pengguna hasil

Unit analisis sumber adalah satu jam pada satu stasiun. Unit analisis pemodelan adalah satu hari kalender WIB pada satu stasiun. Periode target mencakup 1 Januari 2020 sampai 31 Desember 2023. Model menggunakan riwayat PM2.5, kalender, dan identitas stasiun; data meteorologi dan polutan lain tidak termasuk dalam snapshot ini.

Hasil ditujukan untuk pembelajaran analisis data publik, peneliti pemula, dan pembaca yang memerlukan ringkasan dua lokasi pemantauan. Prediksi diposisikan sebagai evaluasi akademik berbasis arsip. Penelitian tidak menghasilkan estimasi paparan individu, penetapan status kesehatan, ataupun kesimpulan kausal mengenai sumber emisi.

## 1.5 Keterkaitan dengan Pengantar Big Data

Dataset ini masih dapat diolah pada satu komputer dan tidak diklaim memerlukan komputasi terdistribusi. Nilai pembelajarannya mencakup pengambilan data publik melalui layanan web, pengelolaan data temporal, pemeriksaan mutu, pencatatan asal data, dan reproduksibilitas. Struktur penyimpanan dipisahkan menjadi data mentah, data olahan, metadata, kode, dan laporan agar alur kerja dapat diperluas secara teratur.

<!-- PAGE -->
# BAB II TINJAUAN PUSTAKA

## 2.1 Konsentrasi dan karakter deret waktu

Konsentrasi PM2.5 menyatakan massa partikel per volume udara dalam µg/m³. Nilai indeks merupakan hasil pemetaan konsentrasi pada skala tertentu; satuan dan interpretasinya berbeda. Target penelitian ini adalah rata-rata konsentrasi harian dari pengamatan per jam yang memenuhi aturan kelengkapan proyek.

Deret waktu dapat menunjukkan hubungan antarpengamatan yang berdekatan. Nilai beberapa hari sebelumnya disebut fitur lag. Rata-rata bergerak merangkum riwayat beberapa hari, sedangkan fitur kalender dapat mewakili pola berulang. Hubungan tersebut merupakan pola statistik; tanpa variabel pendukung dan rancangan kausal, hubungan tidak ditafsirkan sebagai bukti penyebab perubahan konsentrasi.

## 2.2 Dasar metode peramalan

Baseline persistensi menggunakan konsentrasi hari sebelumnya sebagai prediksi hari target. Baseline rata-rata menggunakan rata-rata target pada data pelatihan setiap stasiun. Kedua pendekatan memberi tolok ukur apakah tambahan kompleksitas model menghasilkan manfaat pada data ini.

Regresi linear memodelkan hubungan aditif antara fitur dan target sehingga menjadi pembanding yang mudah ditafsirkan. Random Forest menggabungkan prediksi sejumlah pohon keputusan untuk mempelajari hubungan nonlinier dan interaksi fitur [8]. Pemilihan model didasarkan pada hasil validasi, bukan anggapan bahwa model yang lebih kompleks pasti lebih baik.

Evaluasi deret waktu menempatkan pengamatan masa lalu sebelum masa yang diramalkan [7]. Pembagian acak dapat mencampurkan periode dan tidak digunakan pada rancangan ini. Transformasi yang mempelajari parameter dari data, termasuk standardisasi, hanya dipasang menggunakan data pelatihan agar informasi masa depan tidak masuk ke proses pembelajaran [9].

## 2.3 Penelitian terdahulu

Al Arsy dan Yasir (2025) menggunakan Random Forest untuk prediksi konsentrasi PM2.5 Jakarta dengan data 2015–2024. Abstraknya melaporkan MAE 14,44, RMSE 18,75, dan R² 0,61 [5]. Studi tersebut mendukung relevansi Random Forest sebagai kandidat metode; angka kinerjanya tidak menjadi target atau pembanding langsung karena dataset dan rancangan evaluasi berbeda.

Perdana dan Muklason (2023) mengembangkan peramalan ISPU Jakarta menggunakan hibrida ARIMAX–LSTM, data 2012–2022, dan variabel eksternal [6]. Relevansinya terletak pada peramalan temporal kualitas udara. Penelitian yang diusulkan memiliki target konsentrasi dan tidak menyertakan variabel eksternal sehingga skor kedua studi tidak dapat dibandingkan langsung.

## 2.4 Posisi penelitian

Kontribusi yang dituju adalah alur analisis yang transparan untuk dua stasiun selama 2020–2023: satuan target diperiksa, celah data dihitung, asal data dicatat, dan baseline dibandingkan pada tanggal yang sama. Penelitian ini tidak mengklaim algoritma baru. Nilai praktisnya terletak pada keterlacakan keputusan pengolahan dan penilaian kemampuan prediksi pada kondisi data yang benar-benar tersedia.

<!-- PAGE -->
# BAB III DATA DAN HASIL AUDIT AWAL

## 3.1 Sumber dan identitas dataset

Dataset berasal dari pemantauan yang dipadankan dengan lokasi Kedutaan Amerika Serikat, disalurkan melalui AirNow, dan diunduh melalui EPA RSIG [2–4]. Akses dilakukan pada 6 September 2026 menggunakan parameter airnow.pm25. Empat permintaan tahunan mencakup kotak wilayah bujur 106,6–107,1 dan lintang −6,5 sampai −6,0. Batas waktu permintaan dikonversi dari WIB ke UTC agar hari pertama dan terakhir tidak terpotong.

Dokumentasi akses utama tersedia pada https://www.epa.gov/hesc/web-access-rsig-data. URL permintaan lengkap, ukuran berkas, waktu unduh UTC, jumlah baris, dan SHA-256 setiap berkas disimpan dalam metadata/download_manifest.json. Sumber tidak menyediakan nomor rilis untuk snapshot ini; identitas versi menggunakan tanggal unduh dan checksum. Tidak ada DOI khusus yang dipastikan untuk keempat berkas tersebut.

| Lokasi analisis | Kode situs dan ID RSIG | Koordinat dari unduhan |
| --- | --- | --- |
| Jakarta Selatan | 360JK1010001; RSIG 4057 | 106,79324 BT; 6,23670 LS |
| Jakarta Pusat | 360JK1010002; RSIG 4058 | 106,83424 BT; 6,18254 LS |

Nama lokasi dipadankan berdasarkan kedekatan koordinat terhadap Tabel 1 laporan DLH tahun 2023 [2]. Stasiun tersebut berbeda dari lima SPKU milik DLH. Seluruh analisis akan mempertahankan identitas masing-masing stasiun.

## 3.2 Atribut utama dan target

| Atribut sumber | Makna dan penggunaan |
| --- | --- |
| Timestamp(UTC) | Waktu pengamatan; dikonversi ke Asia/Jakarta untuk kalender WIB. |
| LONGITUDE(deg), LATITUDE(deg) | Koordinat; digunakan untuk memeriksa identitas lokasi. |
| STATION(-) | ID numerik stasiun pada RSIG. |
| pm25(ug/m3) | Konsentrasi PM2.5 per jam dalam µg/m³; bahan pembentukan target harian. |
| SITE_NAME | Metadata kode situs, parameter 88101, dan kode kendali mutu. |

Data mentah berbentuk empat TSV dengan enam kolom. Pengolahan menghasilkan kalender per jam, tabel harian, dan tabel fitur dalam CSV. Kolom target pemodelan adalah pm25_daily_ug_m3 untuk hari yang akan diprediksi. Nilai kosong dipertahankan pada hari yang tidak memenuhi syarat kelengkapan.

AirNow menjelaskan bahwa datanya bersifat awal dan tidak melalui seluruh validasi untuk basis data regulatori AQS [4]. Semua rekaman yang diterima memiliki kode QC 0, yang dinyatakan valid dalam spesifikasi AQCSV [10]. Kode tersebut tidak dijadikan klaim bahwa data sudah bersertifikasi regulatori.

<!-- PAGE -->
# BAB III DATA DAN HASIL AUDIT AWAL

## 3.3 Kelengkapan data yang diperoleh

Empat TSV berisi 65.060 rekaman. Kalender lengkap dua stasiun selama 1.461 hari mempunyai 70.128 slot jam. Dengan demikian, terdapat 5.068 slot tanpa pengamatan dan cakupan keseluruhan 92,77%. Tidak ditemukan duplikasi pasangan stasiun–jam, nilai PM2.5 negatif, atau nilai PM2.5 kosong pada baris yang diterima. Sebanyak 49 nilai nol dipertahankan karena tidak ada dasar untuk mengubahnya menjadi data hilang.

| Stasiun | Tahun | Jam diterima | Cakupan jam | Hari ≥18 jam |
| --- | --- | --- | --- | --- |
| Selatan | 2020 | 8.423 / 8.784 | 95,89% | 350 / 366 |
| Selatan | 2021 | 8.523 / 8.760 | 97,29% | 355 / 365 |
| Selatan | 2022 | 8.385 / 8.760 | 95,72% | 347 / 365 |
| Selatan | 2023 | 6.187 / 8.760 | 70,63% | 257 / 365 |
| Pusat | 2020 | 8.524 / 8.784 | 97,04% | 355 / 366 |
| Pusat | 2021 | 8.483 / 8.760 | 96,84% | 350 / 365 |
| Pusat | 2022 | 8.360 / 8.760 | 95,43% | 345 / 365 |
| Pusat | 2023 | 8.175 / 8.760 | 93,32% | 341 / 365 |

Tabel 1. Hasil audit snapshot 6 September 2026. Penyebut cakupan adalah seluruh jam atau hari kalender pada tahun bersangkutan.

Rata-rata harian dihitung jika sedikitnya 18 dari 24 jam memiliki nilai numerik, tidak negatif, dan QC 0. Aturan 18 jam merupakan keputusan metodologis proyek. Aturan ini menghasilkan 2.700 target harian yang dapat digunakan dan 222 stasiun–hari tanpa target. Rata-rata dari jam yang tersedia tetap dapat mempunyai bias apabila jam yang hilang tidak acak.

## 3.4 Celah pengamatan dan implikasinya

Celah terpanjang di Jakarta Selatan berlangsung dari 22 Mei 2023 pukul 12.00 sampai 28 Agustus 2023 pukul 16.00 WIB, sepanjang 2.357 slot jam. Jakarta Pusat memiliki celah 493 jam dari 13 November 2023 pukul 09.00 sampai 3 Desember 2023 pukul 21.00 WIB. Penyebab operasional celah tersebut belum ditetapkan.

Hari yang hilang tidak diisi dengan interpolasi untuk membentuk label pelatihan maupun pengujian. Perbandingan dua stasiun menggunakan irisan tanggal yang memenuhi syarat pada keduanya. Ringkasan bulanan dan tahunan harus menampilkan jumlah hari yang teramati sehingga perubahan rata-rata tidak dibaca tanpa mempertimbangkan cakupannya.

Pemeriksaan kelengkapan seluruh periode dilakukan untuk menilai kelayakan dataset. Konsentrasi dan skor model pada periode uji tidak digunakan untuk memilih fitur atau parameter. Daftar celah, cakupan per bulan, serta ringkasan audit disimpan sebagai bukti yang dapat diperiksa kembali.

<!-- PAGE -->
# BAB IV METODOLOGI PENELITIAN

## 4.1 Rancangan dan tahapan pengolahan

Penelitian menggunakan pendekatan kuantitatif observasional dengan analisis deskriptif dan peramalan terawasi. Alur kerja dimulai dari verifikasi berkas sumber, penyeragaman waktu, pemeriksaan mutu, penyusunan target harian, pembentukan fitur historis, pemisahan periode, pelatihan, dan evaluasi. Kode awal pada Tugas 1 mencakup akuisisi, audit, serta pemeriksaan kelayakan fitur; pelatihan model dilaksanakan setelah persetujuan dataset dan pertanyaan penelitian.

Pengolahan mempertahankan TSV asli dan checksum. Pasangan kode situs serta waktu harus unik; duplikasi menghentikan proses untuk diperiksa. Kalender jam dibentuk lengkap untuk setiap stasiun, kemudian nilai yang tidak tersedia ditandai kosong. Rata-rata harian hanya menggunakan jam yang lolos pemeriksaan mutu. Nilai ekstrem tidak otomatis dihapus hanya karena besar; keputusan pengecualian harus mempunyai bukti mutu dan dicatat.

## 4.2 Definisi peramalan dan fitur

Untuk hari target t, prediksi dibuat setelah pengamatan hari t−1 tersedia. Semua fitur konsentrasi hanya berasal dari hari sebelumnya pada stasiun yang sama. Kalender tetap mencakup hari yang hilang, sehingga lag tujuh hari selalu berarti tujuh hari kalender, bukan tujuh baris pengamatan yang kebetulan tersedia.

| Fitur | Definisi dan aturan penggunaan |
| --- | --- |
| Lag 1, 2, 3, 7, 14 hari | Target harian pada t−1, t−2, t−3, t−7, dan t−14; dihitung terpisah per stasiun. |
| Rata-rata tujuh hari | Rata-rata target t−7 sampai t−1; ketujuh hari harus tersedia. |
| Kalender target | Bulan dan hari dalam minggu, masing-masing dikodekan sebagai pasangan sinus dan kosinus agar siklus berulang terwakili. |
| Identitas stasiun | Indikator Jakarta Pusat bernilai 1 dan Jakarta Selatan bernilai 0. |

Terdapat 11 fitur numerik. Baris pemodelan digunakan hanya jika target dan seluruh riwayat yang diperlukan tersedia. Tidak ada imputasi label atau fitur historis pada rancangan utama. Pilihan ini mengurangi jumlah sampel tetapi membuat sumber informasi setiap prediksi jelas. Jumlah baris yang dikeluarkan akan selalu dilaporkan.

## 4.3 Analisis deskriptif dan visualisasi

Analisis merangkum jumlah data, cakupan, rata-rata, median, simpangan baku, kuartil, minimum, serta maksimum per stasiun. Visualisasi yang direncanakan adalah deret waktu harian dengan celah tetap terlihat, boxplot konsentrasi per bulan, peta warna kelengkapan bulanan, dan grafik selisih kedua stasiun pada tanggal yang sama. Korelasi fitur lag dihitung pada periode latih per stasiun menggunakan pasangan pengamatan yang tersedia, disertai jumlah pasangannya.

<!-- PAGE -->
# BAB IV METODOLOGI PENELITIAN

## 4.4 Pembagian data berdasarkan waktu

Seluruh stasiun menggunakan batas tanggal yang sama. Pemisahan berdasarkan hari target mencegah data tahun yang lebih baru masuk ke pelatihan tahun sebelumnya. Riwayat dari akhir periode latih boleh menjadi fitur awal periode validasi karena sudah terjadi sebelum hari target.

| Tahap | Periode target | Pusat | Selatan | Total |
| --- | --- | --- | --- | --- |
| Pelatihan awal | 2020–2021 | 628 | 641 | 1.269 |
| Validasi | 2022 | 291 | 302 | 593 |
| Pengujian akhir | 2023 | 317 | 229 | 546 |

Tabel 2. Stasiun–hari yang memenuhi syarat target dan 11 fitur. Hitungan ini merupakan audit kelayakan sampel, bukan hasil pelatihan model.

## 4.5 Model dan pemilihan parameter

Baseline persistensi menggunakan konsentrasi hari sebelumnya. Baseline rata-rata menggunakan rerata target harian valid setiap stasiun dalam periode pelatihan. Regresi linear menggunakan seluruh fitur yang telah ditetapkan dengan standardisasi fitur kontinu di dalam pipeline. Random Forest menggunakan fitur yang sama dan tidak memerlukan standardisasi. Model mempelajari data kedua stasiun secara gabungan dengan indikator lokasi.

Grid awal Random Forest terdiri atas n_estimators 200 atau 500; max_depth 5, 10, atau tanpa batas; dan min_samples_leaf 1, 3, atau 5. Terdapat 18 konfigurasi dengan random_state 42 dan parameter lain mengikuti konfigurasi yang dicatat dalam eksperimen. Regresi linear menggunakan konfigurasi biasa tanpa pencarian parameter. Pemilihan kandidat didasarkan pada MAE validasi rata-rata dua stasiun dengan bobot stasiun yang sama. Jika nilai sama hingga tiga desimal, dipilih model yang lebih sederhana.

Setelah kandidat dan parameter dipilih, model dilatih kembali pada gabungan 2020–2022, yaitu 1.862 baris yang memenuhi syarat fitur. Statistik standardisasi dan baseline rata-rata dihitung ulang hanya dari periode tersebut. Selanjutnya model tetap digunakan selama pengujian 2023 tanpa pemilihan ulang parameter berdasarkan hasil uji.

## 4.6 Simulasi prediksi harian

Evaluasi berjalan berurutan satu hari ke depan: ketika beralih ke hari berikutnya, observasi historis yang sudah terjadi dapat digunakan untuk membentuk fitur. Dengan demikian, pengujian ini bukan prediksi seluruh 2023 sekaligus dari satu titik waktu pada 2022. Prediksi tidak diterbitkan untuk hari dengan riwayat yang tidak mencukupi; skor juga hanya dihitung ketika target pengamatan tersedia.

Arsip yang diunduh tidak membuktikan keterlambatan publikasi historis setiap pengamatan. Oleh sebab itu, evaluasi dinyatakan sebagai simulasi berbasis arsip dengan asumsi data hari sebelumnya tersedia pada waktu prediksi. Klaim penerapan waktu nyata memerlukan pemeriksaan tambahan mengenai waktu ketersediaan data.

<!-- PAGE -->
# BAB IV METODOLOGI PENELITIAN

## 4.7 Metrik dan pembandingan model

Mean Absolute Error (MAE) adalah rata-rata nilai absolut selisih prediksi dan observasi. Root Mean Square Error (RMSE) adalah akar dari rata-rata kuadrat selisih tersebut sehingga lebih peka terhadap galat besar. Keduanya dilaporkan dalam µg/m³; nilai lebih kecil menunjukkan galat lebih rendah. R² menunjukkan perbandingan jumlah kuadrat galat model terhadap variasi target di sekitar rata-ratanya dan dapat bernilai negatif. Jika target konstan, R² dilaporkan tidak terdefinisi.

MAE dihitung terpisah pada setiap stasiun. Skor utama adalah rata-rata MAE Jakarta Pusat dan Jakarta Selatan dengan bobot sama agar stasiun yang memiliki lebih banyak data tidak mendominasi pemilihan model. MAE dan RMSE gabungan, RMSE per stasiun, R² per stasiun, serta jumlah sampel menjadi hasil pendamping. Semua model dan baseline dibandingkan pada baris evaluasi yang sama.

Manfaat model dinilai melalui selisih MAE terhadap baseline persistensi. Persentase penurunan galat dihitung dengan membagi selisih MAE baseline dan MAE model oleh MAE baseline, lalu mengalikannya dengan 100%. Jika MAE baseline nol, persentase tersebut tidak dihitung. Tidak ditetapkan angka akurasi yang dianggap pasti tercapai. Hasil lebih buruk daripada baseline tetap dilaporkan sebagai temuan penelitian.

## 4.8 Interpretasi dan pemeriksaan hasil

Grafik observasi dan prediksi, sebaran residual, serta ringkasan galat per bulan akan digunakan untuk mengenali periode yang sulit diprediksi. Setiap ringkasan menyertakan jumlah sampel. Besarnya galat pada bulan dengan sedikit pengamatan tidak digeneralisasi sebagai perilaku seluruh bulan.

Interpretasi kontribusi fitur dilakukan secara deskriptif pada model terpilih. Jika permutation importance digunakan, perhitungan dilakukan pada validasi sebelum pembekuan model. Fitur lag yang saling berkorelasi dapat membagi pengaruh sehingga peringkatnya tidak ditafsirkan sebagai ukuran sebab akibat atau keputusan otomatis menghapus fitur.

## 4.9 Kriteria keberhasilan penelitian

Keberhasilan pelaksanaan ditandai oleh sumber yang dapat ditelusuri, konsistensi satuan dan waktu, pemisahan periode yang benar, serta perbandingan model yang dapat diulang. Keberhasilan prediktif dinilai secara terpisah dari hasil uji terhadap baseline. Jika tidak ada model yang melampaui persistensi, penelitian tetap menghasilkan evaluasi yang sah beserta batas kegunaan fitur historis pada data ini.

Artefak eksperimen pada tahap berikutnya akan menyimpan konfigurasi, versi pustaka, jumlah sampel, tanggal pemisahan, dan tabel prediksi. Skor pada proposal ini belum diisi karena pemodelan belum dilaksanakan. Angka yang sudah tersedia terbatas pada audit data dan pemeriksaan kelayakan fitur.

<!-- PAGE -->
# BAB V TATA KELOLA DAN RENCANA KERJA

## 5.1 Alasan pemilihan dan keterbatasan dataset

Dataset dipilih karena menyediakan konsentrasi PM2.5 dengan satuan eksplisit, pengamatan temporal beberapa tahun, dua lokasi yang dapat dilacak, dan layanan unduh publik. Jumlah rekamannya memadai untuk perbandingan baseline serta model tabular dalam lingkup tugas. Kelayakan ini disertai batasan berikut.

| Risiko atau bias | Dampak | Penanganan yang direncanakan |
| --- | --- | --- |
| Hanya dua lokasi | Kesimpulan tidak mewakili seluruh Jakarta. | Laporkan hasil per stasiun; batasi generalisasi spasial. |
| Celah waktu tidak acak | Pola dan galat hanya mewakili periode teramati. | Tampilkan cakupan; pertahankan celah; bandingkan tanggal yang sama. |
| Pengeluaran baris karena lag | Sampel uji berkurang dan bergeser komposisinya. | Laporkan 546 sampel uji serta distribusinya per bulan dan stasiun. |
| Data AirNow bersifat awal | Nilai arsip mungkin berbeda dari data regulatori. | Catat snapshot dan checksum; jangan mengklaim sertifikasi regulatori. |
| Tidak ada cuaca atau inventaris emisi | Sebagian variasi tidak dijelaskan oleh model. | Nyatakan batas prediktor; hindari atribusi sebab akibat. |
| Perubahan kondisi 2020–2023 | Pola latih mungkin tidak bertahan di tahun berikutnya. | Gunakan uji tahun terbaru; hindari klaim efek pandemi dari perbandingan sederhana. |

## 5.2 Sensitivitas dan redistribusi

Rekaman berisi pengamatan lingkungan dan koordinat stasiun publik, tanpa identitas individu. Meskipun dapat diakses publik, ketentuan redistribusi seluruh snapshot RSIG belum dipastikan secara menyeluruh. Kebijakan EPA untuk data yang tidak dibuat oleh EPA mengharuskan perhatian pada hak penyedia asal [11]. Karena itu, data mentah dan CSV observasi olahan disimpan secara lokal dan dikecualikan dari GitHub melalui .gitignore.

Repositori awal memuat dokumentasi, kode, URL sumber, manifest, serta ringkasan audit. LICENSE menggunakan MIT untuk kode orisinal proyek dan tidak dimaksudkan sebagai lisensi ulang dataset eksternal. Dokumen akademik mencantumkan sumbernya. Redistribusi observasi hanya dapat dilakukan setelah ketentuan penyedia yang berlaku untuk keseluruhan data dicatat secara jelas.

## 5.3 Pengendalian versi dan reproduksibilitas

Struktur repositori memisahkan src, metadata, data, reports, notebooks, models, dan docs. Unduhan diverifikasi dengan SHA-256; perubahan isi dari sumber menghentikan proses agar tidak tertukar dengan snapshot laporan. Dependensi pengolahan dicatat dalam requirements.txt. Versi Tugas 1 ditandai dengan tag tugas-1 setelah seluruh dokumen dan struktur awal diperiksa.

<!-- PAGE -->
# BAB V TATA KELOLA DAN RENCANA KERJA

## 5.4 Jadwal pelaksanaan

Jadwal menggunakan minggu relatif terhadap pelaksanaan proyek dan disesuaikan dengan tenggat pada LMS. Pekerjaan setelah tahap fondasi dimulai sesudah dataset dan pertanyaan penelitian mendapat persetujuan pengampu.

| Minggu | Kegiatan | Luaran |
| --- | --- | --- |
| 1 | Finalisasi proposal, data card, draf artikel, audit awal, repositori, dan pengajuan persetujuan. | Paket Tugas 1 dan tag tugas-1. |
| 2 | Menindaklanjuti persetujuan; memeriksa pipeline dan karakteristik data latih. | Data olahan dan catatan pengolahan yang dapat diulang. |
| 3 | Statistik deskriptif, visualisasi, dan analisis hubungan lag. | Tabel serta grafik dengan cakupan pengamatan. |
| 4 | Menjalankan baseline, regresi linear, dan grid Random Forest. | Tabel validasi dan konfigurasi model pilihan. |
| 5 | Melatih ulang model terpilih; pengujian 2023; analisis galat. | Prediksi uji dan evaluasi yang dibekukan. |
| 6 | Pembahasan keterbatasan, penyelesaian artikel, dan pemeriksaan reproduksibilitas. | Laporan akhir, artikel, dan dokumentasi proyek. |

## 5.5 Pembagian tugas anggota

Pembagian berikut merupakan rencana pelaksanaan kelompok. Pemeriksaan silang dilakukan sebelum setiap luaran ditetapkan sebagai versi pengumpulan.

| Anggota | Tanggung jawab yang direncanakan | Pemeriksaan silang |
| --- | --- | --- |
| Waylend Yutani | Perumusan masalah, dokumentasi sumber dan data card, pengelolaan repositori, penyusunan laporan. | Memeriksa kesesuaian evaluasi dan interpretasi hasil dengan pertanyaan penelitian. |
| Fakhri Hauzan Akbar | Pengolahan data, visualisasi, implementasi baseline dan model, pencatatan konfigurasi eksperimen. | Memeriksa konsistensi satuan, tabel data, dan metode yang tertulis dalam laporan. |

## 5.6 Kontribusi pribadi pada Tugas 1

Saya, Waylend Yutani, menetapkan topik analisis dan prediksi PM2.5 di DKI Jakarta, memilih periode 2020–2023, serta menentukan judul penelitian. Saya juga menetapkan kebutuhan penyusunan proposal dan panduan pengelolaan repositori untuk pengumpulan Tugas 1. Pembagian pekerjaan teknis pada bagian sebelumnya merupakan rencana tahap berikutnya dan tidak dinyatakan sebagai pekerjaan yang sudah selesai dilakukan oleh anggota.

<!-- PAGE -->
# BAB VI PENUTUP

Dataset yang telah diperoleh memungkinkan studi peramalan konsentrasi PM2.5 pada dua lokasi dengan pembatasan yang terukur. Proposal menetapkan target, fitur, pembagian waktu, baseline, dan metrik sebelum pelatihan model. Audit awal mengungkap ketidaklengkapan yang harus dipertahankan dalam analisis. Dataset dan pertanyaan analitik pada proposal ini diajukan untuk persetujuan sebelum pelaksanaan Tugas Kelompok 2.

# DAFTAR PUSTAKA

[1] U.S. Environmental Protection Agency. Particulate Matter PM Basics. Diakses 6 September 2026. https://www.epa.gov/pm-pollution/particulate-matter-pm-basics

[2] Dinas Lingkungan Hidup Provinsi DKI Jakarta. Laporan kegiatan pemantauan kualitas udara tahun 2023. Tabel 1, halaman tercetak 7, dan uraian pemantauan Kedutaan Amerika Serikat, halaman tercetak 18. Diakses 6 September 2026. https://lingkunganhidup.jakarta.go.id/uploads/images/galery/udara-2023-kegiatan_20250702130114.pdf

[3] U.S. Environmental Protection Agency. Web Access to RSIG Data. Dokumentasi parameter airnow.pm25 dan layanan WCS. Diakses 6 September 2026. https://www.epa.gov/hesc/web-access-rsig-data

[4] AirNow. About the Data. Diakses 6 September 2026. https://www.airnow.gov/about-the-data/

[5] Al Arsy, M. N. A., dan Yasir, A. M. 2025. PM2.5 Concentration Prediction Model in Jakarta Area Using Random Forest Algorithm. Journal of Computation Physics and Earth Science, 5(1). https://doi.org/10.63581/JoCPES.v5i1.04

[6] Perdana, D., dan Muklason, A. 2023. Machine Learning untuk Peramalan Kualitas Indeks Standar Pencemar Udara DKI Jakarta dengan Metode Hibrid ARIMAX-LSTM. ILKOMNIKA, 5(3). https://doi.org/10.28926/ilkomnika.v5i3.588

[7] Hyndman, R. J., dan Athanasopoulos, G. 2021. Forecasting Principles and Practice, edisi ketiga. OTexts. Bagian Time series cross-validation. https://otexts.com/fpp3/tscv.html

[8] Scikit-learn Developers. RandomForestRegressor. Dokumentasi resmi, diakses 6 September 2026. https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestRegressor.html

[9] Scikit-learn Developers. Common pitfalls and recommended practices. Dokumentasi resmi, diakses 6 September 2026. https://scikit-learn.org/stable/common_pitfalls.html

[10] AirNow. Air Quality Data CSV AQCSV Format Specification, versi 3.1, 16 April 2025. Tabel 7 tentang kode kendali mutu. https://www.airnowtech.org/resources/AIRNow-I_AQCSV-Final.pdf

[11] U.S. Environmental Protection Agency. ScienceHub license for non-EPA-generated data. Diakses 6 September 2026. https://pasteur.epa.gov/license/sciencehub-license-non-epa-generated.html

Sumber angka audit dalam laporan adalah empat berkas AirNow/EPA RSIG pada snapshot 6 September 2026. Identitas setiap berkas tersedia dalam metadata/download_manifest.json; hasil perhitungan berada dalam reports/audit/. Referensi penelitian terdahulu diringkas dari abstrak dan metadata penerbit.
