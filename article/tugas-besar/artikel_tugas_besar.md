---
lang: id
documentclass: article
classoption: 11pt
numbersections: true
header-includes:
  - \input{template/header.tex}
---

::: judulid
Analisis dan Prediksi Konsentrasi PM2.5 di DKI Jakarta Berdasarkan Data Historis Kualitas Udara Tahun 2020–2023
:::

::: juduen
Analysis and Prediction of PM2.5 Concentration in DKI Jakarta Based on Historical Air Quality Data, 2020–2023
:::

::: penulis
Waylend Yutani^1^, Fakhri Hauzan Akbar^2^
:::

::: afiliasi
^1,2^Program Studi Sistem Informasi, Fakultas Ilmu Komputer, Universitas Singaperbangsa Karawang\
^1^2410631250113@student.unsika.ac.id, ^2^2410631250049@student.unsika.ac.id
:::

::: tengah
**Abstract**
:::

::: abstrakit
Public air quality data are increasingly accessible, yet using them for forecasting requires careful checks of units, temporal completeness, and evaluation design. This study analyses hourly PM2.5 concentrations from two U.S. Embassy monitors in Central and South Jakarta, distributed by AirNow through EPA RSIG for 2020–2023 (snapshot of 6 September 2026; 65,060 records; 92.77% hourly coverage). Daily means were formed when at least 18 of 24 hours were available, and lag, seven-day mean, calendar, and station features were computed on a complete calendar without imputation. Linear regression and Random Forest were compared with persistence and training-mean baselines using a time-based split (training 2020–2021, validation 2022, test 2023). Mean daily concentrations were 37.4 µg/m³ in South and 33.0 µg/m³ in Central Jakarta, peaking in June–August. The linear model, selected on validation, reduced the two-station mean MAE from 7.31 to 6.85 µg/m³ in 2023 (6.2%; block-bootstrap interval for the difference −0.90 to −0.03 µg/m³), but underestimated days above 50 µg/m³ by 11.5 µg/m³ on average. Adding meteorological predictors is recommended before any operational use.

**Keywords:** forecasting; Jakarta; PM2.5; random forest; reproducibility
:::

::: tengah
**Abstrak**
:::

::: abstrak
Data kualitas udara publik makin mudah diperoleh, tetapi pemanfaatannya untuk peramalan menuntut pemeriksaan satuan, kelengkapan waktu, dan rancangan evaluasi. Penelitian ini menganalisis konsentrasi PM2.5 per jam dari dua pemantau Kedutaan Amerika Serikat di Jakarta Pusat dan Jakarta Selatan yang disalurkan AirNow melalui EPA RSIG untuk 2020–2023 (snapshot 6 September 2026; 65.060 rekaman; cakupan jam 92,77%). Rata-rata harian dibentuk bila sedikitnya 18 dari 24 jam tersedia, lalu fitur lag, rata-rata tujuh hari, kalender, dan stasiun dihitung pada kalender lengkap tanpa imputasi. Regresi linear dan Random Forest dibandingkan dengan baseline persistensi dan rata-rata latih melalui pembagian waktu (latih 2020–2021, validasi 2022, uji 2023). Rata-rata harian 37,4 µg/m³ di Jakarta Selatan dan 33,0 µg/m³ di Jakarta Pusat, dengan puncak Juni–Agustus. Regresi linear yang terpilih pada validasi menurunkan rata-rata MAE dua stasiun dari 7,31 menjadi 6,85 µg/m³ pada 2023 (6,2%; interval bootstrap blok selisih −0,90 sampai −0,03 µg/m³), tetapi meremehkan hari di atas 50 µg/m³ rata-rata 11,5 µg/m³. Penambahan prediktor meteorologi direkomendasikan sebelum penggunaan operasional.

**Kata Kunci:** Jakarta; peramalan; PM2.5; *random forest*; reproduksibilitas
:::

# Pendahuluan

PM2.5 adalah partikel di udara dengan diameter 2,5 mikrometer atau lebih kecil. Karena ukurannya, partikel ini dapat terhirup jauh ke saluran pernapasan sehingga konsentrasinya menjadi parameter utama pemantauan kualitas udara (U.S. EPA, n.d.-a). Pedoman WHO 2021 menetapkan tingkat 15 µg/m³ untuk rata-rata 24 jam dan 5 µg/m³ untuk rata-rata tahunan (World Health Organization, 2021). Baku mutu udara ambien nasional menetapkan 55 µg/m³ untuk 24 jam dan 15 µg/m³ untuk satu tahun (Pemerintah Republik Indonesia, 2021). Jakarta, sebagai pusat aglomerasi Jabodetabek, kerap menjadi sorotan karena konsentrasi PM2.5 yang tinggi. Selain jaringan stasiun milik Dinas Lingkungan Hidup (DLH), kota ini juga dipantau oleh stasiun milik pihak lain, termasuk Kedutaan Amerika Serikat (Dinas Lingkungan Hidup Provinsi DKI Jakarta, 2023).

Data kualitas udara yang tersedia melalui layanan web membuka peluang analisis yang dapat diulang oleh siapa pun. Namun, data publik tidak otomatis siap pakai. Persoalan pertama menyangkut satuan: nilai indeks pencemar berbeda makna dari konsentrasi dalam µg/m³. Persoalan kedua adalah kelengkapan: celah pengamatan yang panjang dapat menggeser periode yang terwakili dan mengubah arti fitur historis. Persoalan ketiga adalah evaluasi: pembagian data secara acak pada deret waktu membiarkan informasi masa depan masuk ke pelatihan sehingga galat tampak lebih kecil daripada kenyataan (Hyndman & Athanasopoulos, 2021; scikit-learn developers, n.d.). Selain itu, status "publik" tidak otomatis berarti data bebas didistribusikan ulang, sehingga lisensi dan hak penyedia perlu diperiksa (U.S. EPA, n.d.-b).

Penelitian ini dibatasi pada konsentrasi PM2.5 per jam dari dua lokasi pemantauan yang dipadankan dengan stasiun Kedutaan Amerika Serikat di Jakarta Pusat dan Jakarta Selatan. Periode penelitian adalah 1 Januari 2020 sampai 31 Desember 2023, dan data diakses melalui AirNow dan EPA Remote Sensing Information Gateway (RSIG) (U.S. EPA, 2026). Unit analisis pemodelan adalah satu hari kalender WIB pada satu stasiun. Prediktor terbatas pada riwayat PM2.5, kalender, dan identitas stasiun. Penyebutan DKI Jakarta pada judul menunjukkan wilayah studi, bukan estimasi rata-rata kota ataupun paparan penduduk. Hasil ditujukan bagi pembelajaran analisis data publik, peneliti pemula, dan pembaca yang memerlukan ringkasan dua lokasi pemantauan.

Berdasarkan uraian tersebut, rumusan masalah penelitian ini dinyatakan sebagai berikut. Pertama, penelitian mendeskripsikan distribusi serta pola temporal konsentrasi PM2.5 harian pada masing-masing stasiun. Kedua, penelitian membandingkan konsentrasi kedua stasiun pada tanggal pengamatan yang sama. Ketiga, penelitian mengukur kekuatan hubungan konsentrasi harian dengan konsentrasi 1, 2, 3, 7, dan 14 hari sebelumnya. Keempat, penelitian menguji apakah regresi linear atau Random Forest menghasilkan galat peramalan satu hari ke depan yang lebih rendah daripada baseline sederhana. Keempat rumusan ini selanjutnya disebut PA1 sampai PA4.

# Tinjauan Teoritis

## Konsentrasi Harian dan Mutu Pengamatan

Konsentrasi PM2.5 menyatakan massa partikel per volume udara (µg/m³). Rata-rata harian dibentuk dari pengamatan per jam pada hari kalender setempat, sehingga aturan kelengkapan minimum diperlukan agar hari dengan sedikit pengamatan tidak menghasilkan nilai yang bias. AirNow menyatakan bahwa data yang dipublikasikannya bersifat awal dan belum melalui seluruh validasi untuk basis data regulatori (AirNow, n.d.). Kode kendali mutu dalam format AQCSV, misalnya kode 0 yang berarti valid, menunjukkan status pemeriksaan operasional, bukan sertifikasi regulatori (AirNow, 2025). Konsekuensinya, versi data yang dipakai perlu diidentifikasi secara tegas agar setiap angka dapat ditelusuri.

## Penelitian Terdahulu

Al Arsy dan Yasir (2025) menerapkan Random Forest untuk memprediksi konsentrasi PM2.5 Jakarta dengan data 2015–2024 dan melaporkan MAE 14,44, RMSE 18,75, serta R² 0,61. Perdana dan Muklason (2023) meramalkan Indeks Standar Pencemar Udara (ISPU) Jakarta dengan hibrida ARIMAX–LSTM yang memakai variabel eksternal. Hartini (2026) memodelkan PM2.5 per jam dari lima SPKU DLH periode 2021–2025 dengan Random Forest berbasis variabel meteorologi dan musim. Pada horizon satu jam, studi tersebut melaporkan MAE 6,66–8,56 µg/m³ dan R² 0,64–0,80, tetapi R² turun menjadi 0,19–0,42 pada horizon 24 jam. Ketiga studi menunjukkan bahwa Random Forest lazim dipakai untuk data kualitas udara Jakarta. Namun, target, agregasi, periode, variabel, dan rancangan evaluasinya berbeda, sehingga angka mereka bukan pembanding langsung bagi penelitian ini.

## Baseline, Model, dan Evaluasi Deret Waktu

Dalam peramalan, metode naif seperti persistensi (nilai terakhir dijadikan prediksi) adalah tolok ukur wajib. Model yang lebih kompleks baru bermanfaat bila galatnya lebih rendah pada sampel evaluasi yang sama (Hyndman & Athanasopoulos, 2021). Regresi linear memodelkan hubungan aditif antara fitur dan target sehingga mudah ditafsirkan. Random Forest menggabungkan banyak pohon keputusan yang dilatih pada sampel bootstrap dan subset fitur acak untuk menangkap hubungan nonlinier (Breiman, 2001); implementasinya tersedia dalam scikit-learn (Pedregosa et al., 2011). Evaluasi deret waktu menempatkan data latih sebelum data uji. Transformasi yang mempelajari parameter dari data, seperti standardisasi, hanya boleh dipasang pada data latih untuk mencegah kebocoran (scikit-learn developers, n.d.). Karena galat harian saling bergantung, ketidakpastian selisih kinerja lebih tepat diperkirakan dengan bootstrap blok (Künsch, 1989).

## Reproduksibilitas Analisis Data

Prinsip FAIR menekankan agar data dan metadata dapat ditemukan, diakses, saling dioperasikan, dan digunakan ulang (Wilkinson et al., 2016). Sandve et al. (2013) merumuskan praktik penelitian komputasional yang dapat direproduksi: mencatat cara setiap hasil diperoleh, menghindari langkah manual, mengunci versi perangkat lunak, mencatat seed, dan menyimpan data mentah. Penelitian ini menerapkan prinsip tersebut melalui manifest berchecksum, skrip berurutan, versi dependensi yang dikunci, seed tetap, serta uji reproduksi oleh anggota yang bukan penulis utama kode.

# Metode Penelitian

## Pendekatan dan Sumber Data

Penelitian menggunakan pendekatan kuantitatif observasional dengan analisis deskriptif dan peramalan terawasi. Data diunduh dari layanan web EPA RSIG dengan parameter `airnow.pm25` dalam empat permintaan tahunan untuk kotak wilayah bujur 106,6–107,1 dan lintang −6,5 sampai −6,0 (U.S. EPA, n.d.-c). Akses dilakukan pada 6 September 2026. URL, ukuran, jumlah baris, dan SHA-256 setiap berkas disimpan dalam manifest repositori, dan setiap skrip berhenti bila checksum tidak cocok. Dua lokasi teramati dipadankan dengan Tabel 1 laporan DLH DKI Jakarta berdasarkan kedekatan koordinat (Tabel 1). Data hanya berisi konsentrasi lingkungan dan koordinat stasiun publik, tanpa identitas individu. Karena hak redistribusi snapshot belum dipastikan, data tingkat baris tidak diunggah ke repositori; yang dibagikan adalah kode, manifest, dan ringkasan agregat (U.S. EPA, n.d.-b).

::: tengah
Tabel 1. Identitas lokasi pemantauan
:::

| Lokasi analisis | Kode situs | ID RSIG | Bujur | Lintang | Rekaman per jam |
|:-------------|:-------------|------:|---------:|---------:|---------:|
| Jakarta Selatan | 360JK1010001 | 4057 | 106,79324 | −6,23670 | 31.518 |
| Jakarta Pusat | 360JK1010002 | 4058 | 106,83424 | −6,18254 | 33.542 |

## Profiling, Cleaning, dan Transformasi

Data mentah terdiri atas empat berkas TSV dengan enam kolom: waktu UTC, bujur, lintang, ID stasiun, konsentrasi PM2.5 (µg/m³), dan metadata situs. Waktu UTC dikonversi ke WIB, kemudian kode situs, kode parameter (88101), dan kode mutu diurai dari kolom metadata. Kalender jam lengkap dibentuk untuk tiap stasiun; slot tanpa rekaman ditandai kosong dan tidak diisi. Profiling tidak menemukan nilai kosong, nilai nonnumerik, duplikasi stasiun–jam, nilai negatif, ataupun perubahan skema antarberkas, dan seluruh rekaman berkode mutu 0. Sebanyak 49 nilai nol dipertahankan. Nilai ekstrem juga tidak dihapus: penanda IQR menandai 713 jam di Jakarta Selatan dan 599 jam di Jakarta Pusat, tetapi tidak ada nilai di atas 500 µg/m³ ataupun urutan nilai identik yang mencurigakan.

Target harian adalah rata-rata jam valid pada hari kalender WIB bila sedikitnya 18 dari 24 jam tersedia. Aturan ini merupakan keputusan metodologis proyek, bukan standar regulatori. Dari 2.922 stasiun–hari, aturan tersebut menghasilkan 2.700 target dan 222 hari kosong. Celah terpanjang adalah 2.357 jam di Jakarta Selatan (22 Mei–28 Agustus 2023), sehingga cakupan jam stasiun itu pada 2023 hanya 70,63%. Sebelas fitur dibentuk untuk hari target *t*: konsentrasi pada *t*−1, *t*−2, *t*−3, *t*−7, dan *t*−14; rata-rata tujuh hari sebelumnya; sinus dan kosinus bulan serta hari dalam minggu; dan indikator stasiun. Seluruh fitur dihitung pada kalender harian lengkap per stasiun, sehingga *t*−7 selalu berarti tujuh hari kalender.

## Teknik Analisis

Analisis deskriptif meliputi statistik ringkas, deret waktu, boxplot bulanan, pola per jam, selisih dua stasiun pada tanggal yang sama, dan korelasi lag pada data latih. Untuk peramalan, data dibagi menurut tahun hari target (Tabel 2). Kandidat dilatih pada 2020–2021 dan dipilih berdasarkan skor utama di validasi 2022. Model terpilih kemudian dilatih ulang pada 2020–2022 dan diuji satu kali pada 2023 tanpa pemilihan ulang parameter.

::: tengah
Tabel 2. Jumlah stasiun–hari yang memenuhi syarat target dan fitur
:::

| Pembagian | Periode target | Jakarta Selatan | Jakarta Pusat | Total |
|:----------------|:--------------|--------:|--------:|------:|
| Pelatihan | 2020–2021 | 641 | 628 | 1.269 |
| Validasi | 2022 | 302 | 291 | 593 |
| Pelatihan ulang | 2020–2022 | 943 | 919 | 1.862 |
| Pengujian akhir | 2023 | 229 | 317 | 546 |

Dua baseline dibandingkan: persistensi dan rata-rata target latih per stasiun. Model lanjutan adalah regresi linear dengan standardisasi fitur kontinu di dalam *pipeline* serta Random Forest dengan 18 konfigurasi: `n_estimators` 200 atau 500, `max_depth` 5, 10, atau tanpa batas, dan `min_samples_leaf` 1, 3, atau 5, seluruhnya dengan `random_state` 42. Metrik utama adalah MAE, didampingi RMSE dan R². Skor utama adalah rata-rata MAE kedua stasiun dengan bobot sama. Kestabilan diperiksa melalui tiga lipatan jendela meluas (tahun target 2021–2023), enam seed Random Forest, dan bootstrap blok tujuh hari dengan 2.000 ulangan. Analisis galat dilakukan per bulan, per tingkat konsentrasi, dan pada residual. Kepentingan fitur diukur dengan permutasi, dan sensitivitas diuji terhadap dua periode anomali. Seluruh langkah dijalankan dengan Python 3.12 (pandas 3.0.6, numpy 2.5.4, scikit-learn 1.9.1) melalui satu perintah `python run_all.py`. Hasilnya diverifikasi otomatis terhadap tabel rujukan pada toleransi 0,001.

# Hasil dan Pembahasan

## Distribusi dan Pola Temporal (PA1)

Tabel 3 menunjukkan bahwa Jakarta Selatan memiliki rata-rata lebih tinggi dan sebaran sedikit lebih lebar daripada Jakarta Pusat. Distribusi harian hampir simetris (kemencengan 0,19 dan 0,26), berbeda dengan data per jam yang condong ke kanan (1,14 dan 1,02).

::: tengah
Tabel 3. Statistik deskriptif PM2.5 harian 2020–2023 (µg/m³)
:::

| Stasiun | Hari target | Cakupan hari | Rata-rata | Median | Simp. baku | P95 | Maks. |
|:-----------------|-------:|-------:|-------:|-------:|-------:|------:|------:|
| Jakarta Selatan | 1.309 | 89,6% | 37,37 | 37,17 | 14,82 | 62,58 | 90,12 |
| Jakarta Pusat | 1.391 | 95,2% | 32,97 | 33,00 | 13,77 | 56,19 | 70,75 |

![](../../figures/02_boxplot_bulanan.png){width=100%}

::: tengah
Gambar 1. Sebaran PM2.5 harian menurut bulan; *n* adalah jumlah hari teramati per bulan
:::

Pola musiman konsisten pada kedua stasiun (Gambar 1). Rata-rata bulanan tertinggi terjadi pada Juni, yaitu 52,45 µg/m³ di Jakarta Selatan dan 42,80 µg/m³ di Jakarta Pusat. Rata-rata terendah terjadi pada Februari, yaitu 26,78 dan 21,33 µg/m³. Rata-rata per jam tertinggi terjadi sekitar tengah malam (44,75 µg/m³ pukul 00.00 di Jakarta Selatan; 39,68 µg/m³ pukul 01.00 di Jakarta Pusat), sedangkan yang terendah terjadi pada sore hari (27,34 µg/m³ pukul 15.00; 23,16 µg/m³ pukul 16.00). Puncak musiman bertepatan dengan musim kemarau, sejalan dengan studi berbasis meteorologi (Hartini, 2026). Pola harian konsisten dengan dugaan peran lapisan percampuran atmosfer, tetapi tanpa data meteorologi penjelasan ini tetap berupa hipotesis. Sebagai konteks, rata-rata harian kedua stasiun (33–37 µg/m³) jauh di atas pedoman 24 jam WHO sebesar 15 µg/m³, dan persentil ke-95 Jakarta Selatan (62,58 µg/m³) melampaui baku mutu 24 jam sebesar 55 µg/m³. Perbandingan ini bersifat ilustratif dan bukan penilaian kepatuhan.

## Perbandingan Dua Stasiun (PA2)

Pada 1.256 tanggal ketika kedua stasiun memiliki target, korelasi Pearson konsentrasi harian adalah 0,87. Jakarta Pusat rata-rata 5,89 µg/m³ lebih rendah dan lebih tinggi daripada Jakarta Selatan hanya pada 17,5% tanggal. Selisih tersebut tidak konstan (Gambar 2). Pada Januari–Juni 2020, rata-rata selisih bulanan berkisar −13,9 sampai −16,3 µg/m³, lalu mengecil menjadi sekitar −0,9 µg/m³ pada Agustus 2020. Selain itu, Jakarta Pusat mencatat 2,6–4,8 µg/m³ pada 1–5 Juli 2022 ketika Jakarta Selatan mencatat 21–73 µg/m³. Penyebab kedua pola ini tidak dapat ditentukan dari data, sehingga keduanya diuji melalui analisis sensitivitas, bukan dikoreksi, dan tidak ditafsirkan sebagai efek pandemi.

![](../../figures/06_perbandingan_dua_stasiun.png){width=92%}

::: tengah
Gambar 2. Kiri: pasangan konsentrasi harian dua stasiun. Kanan: selisih harian Jakarta Pusat dikurangi Jakarta Selatan
:::

## Hubungan dengan Riwayat Konsentrasi (PA3)

Pada data latih 2020–2021, korelasi konsentrasi harian dengan nilai sehari sebelumnya adalah 0,72 (Jakarta Selatan) dan 0,73 (Jakarta Pusat). Korelasi itu menurun menjadi 0,47 dan 0,49 pada lag 7 hari serta 0,40 dan 0,44 pada lag 14 hari. Rata-rata tujuh hari sebelumnya berkorelasi 0,67 dan 0,68. Hubungan ini menunjukkan persistensi yang kuat dalam jangka beberapa hari, tetapi bersifat statistik dan tidak menunjukkan sebab.

## Kinerja Peramalan (PA4)

Pada validasi 2022, regresi linear menghasilkan skor utama 8,285 µg/m³, Random Forest terbaik (200 pohon, kedalaman 5, minimal 3 sampel per daun) 8,336 µg/m³, persistensi 9,063 µg/m³, dan rata-rata latih 10,989 µg/m³. Dengan selisih 0,051 µg/m³, di atas batas seri 0,001, regresi linear terpilih. Hasil pengujian pada 2023 disajikan pada Tabel 4.

::: tengah
Tabel 4. Kinerja pada data uji 2023 (*n* = 546; MAE dan RMSE dalam µg/m³)
:::

| Model | MAE Selatan | MAE Pusat | Skor utama | RMSE gab. | R² gab. | Penurunan vs persistensi |
|:------------------------------|-------:|-------:|-------:|-------:|------:|---------:|
| Rata-rata latih | 11,27 | 13,05 | 12,16 | 14,59 | −0,11 | −66,5% |
| Persistensi | 7,64 | 6,97 | 7,31 | 9,42 | 0,54 | — |
| **Regresi linear (terpilih)** | **7,30** | **6,41** | **6,85** | **8,56** | **0,62** | **6,2%** |
| Random Forest (pembanding) | 7,10 | 6,38 | 6,74 | 8,45 | 0,63 | 7,8% |

Regresi linear menurunkan skor utama 6,2% terhadap persistensi, dengan R² 0,55 di Jakarta Selatan dan 0,66 di Jakarta Pusat. Random Forest memperoleh skor sedikit lebih rendah (6,74 µg/m³), tetapi tidak dipilih karena keputusan dibuat di validasi sebelum data uji dilihat. Bootstrap blok menghasilkan selisih skor regresi linear terhadap persistensi −0,48 µg/m³ dengan interval 95% dari −0,90 sampai −0,03 µg/m³; regresi linear lebih baik pada 98,4% ulangan. Pada tiga lipatan jendela meluas, regresi linear selalu lebih rendah daripada persistensi: 7,68 lawan 8,39 µg/m³ (2021), 8,28 lawan 9,06 (2022), dan 6,85 lawan 7,31 (2023). Variasi seed Random Forest hanya menggeser skor uji dalam rentang 6,74–6,78 µg/m³. Mengeluarkan periode anomali Juli 2022 mengubah skor uji kurang dari 0,01 µg/m³. Jadi, perbaikan model konsisten, tetapi kecil.

![](../../figures/08_teramati_vs_prediksi_uji.png){width=92%}

::: tengah
Gambar 3. Konsentrasi teramati, persistensi, dan prediksi regresi linear pada data uji 2023
:::

## Analisis Galat

Galat bergantung pada tingkat konsentrasi (Tabel 5). Regresi linear unggul jelas pada hari 20–50 µg/m³, yang mencakup 66% sampel uji. Pada hari di atas 50 µg/m³, model justru meremehkan konsentrasi rata-rata 11,47 µg/m³ dan kalah dari persistensi. Pada hari di bawah 20 µg/m³, model melebihkan konsentrasi rata-rata 6,73 µg/m³. Dengan kata lain, model menarik prediksi ke arah rata-rata: fitur rata-rata tujuh hari dan musim meredam lonjakan, dan tanpa variabel cuaca model tidak memiliki informasi untuk mengantisipasi perubahan mendadak. Residual regresi linear hampir tidak berautokorelasi (0,04), sedangkan residual persistensi berautokorelasi negatif (−0,23) karena selalu tertinggal satu hari. Kepentingan fitur permutasi menunjukkan dominasi lag 1 hari (kenaikan MAE 2,93 µg/m³ bila diacak), jauh di atas rata-rata tujuh hari (0,22) dan kosinus bulan (0,20).

::: tengah
Tabel 5. MAE dan bias (prediksi − teramati) data uji 2023 menurut tingkat konsentrasi (µg/m³)
:::

| Tingkat teramati | *n* | MAE persistensi | MAE regresi linear | Bias regresi linear | MAE Random Forest |
|:--------------|----:|--------:|--------:|--------:|--------:|
| < 20 | 95 | 4,95 | 6,83 | +6,73 | 6,81 |
| 20–35 | 152 | 7,20 | 5,60 | +2,83 | 5,91 |
| 35–50 | 210 | 7,63 | 5,60 | −2,32 | 5,40 |
| > 50 | 89 | 8,89 | 11,53 | −11,47 | 10,87 |

Skor uji penelitian ini (MAE 6,7–6,9 µg/m³; R² 0,62–0,63) tidak dapat disimpulkan lebih baik daripada MAE 14,44 dan R² 0,61 yang dilaporkan Al Arsy dan Yasir (2025), karena dataset, agregasi, dan rancangan evaluasinya berbeda. Perbandingan dengan R² 0,19–0,42 untuk horizon 24 jam pada studi Hartini (2026) hanya menunjukkan bahwa orde galat penelitian ini wajar.

## Risiko, Etika, dan Keterbatasan

Risiko privasi rendah karena data tidak memuat individu. Kode bebas token, unduhan diverifikasi SHA-256, dan data tingkat baris tidak diredistribusikan. Risiko terbesar adalah penyalahgunaan hasil. Bila model dipakai sebagai peringatan dini, hari berpolusi tinggi akan diremehkan, dan kelompok rentan seperti anak, lansia, dan penderita gangguan pernapasan paling dirugikan. Karena itu, hasil dinyatakan sebagai evaluasi akademik berbasis arsip. Dari sisi keterwakilan, hanya dua lokasi yang diamati, sehingga wilayah tanpa stasiun tidak terwakili. Kinerja model juga berbeda antarstasiun (R² 0,55 dan 0,66). Keterbatasan lain mencakup celah data yang tidak acak (Jakarta Selatan tanpa sampel uji Juni–Agustus 2023, sehingga galatnya kemungkinan lebih optimis), satu tahun uji dengan 546 sampel, tidak adanya prediktor meteorologi, sifat data AirNow yang masih awal, dan evaluasi berupa simulasi arsip. Korelasi dan kepentingan fitur tidak ditafsirkan sebagai sebab-akibat.

## Reproduksibilitas

Uji reproduksi oleh anggota yang bukan penulis utama kode menemukan tujuh masalah yang tidak tampak bagi penulis kode. Yang terpenting adalah `requirements.txt` yang mematok pandas 2.2.3 dan numpy 2.3.5, padahal tabel dihasilkan dengan pandas 3.0.6 dan numpy 2.5.4. Masalah lain adalah pembacaan berkas tanpa *encoding* UTF-8 yang berisiko gagal di Windows serta pesan galat yang tidak menunjukkan langkah yang terlewat. Seluruhnya telah diperbaiki. Proyek kini dibangun ulang dengan satu perintah, diperiksa dengan uji asap berbasis data sintetis, dan diverifikasi otomatis terhadap hasil rujukan. Temuan ini menegaskan bahwa reproduksibilitas perlu diuji oleh orang lain di lingkungan kosong (Sandve et al., 2013).

# Kesimpulan

Penelitian ini menganalisis PM2.5 harian 2020–2023 pada dua stasiun di Jakarta Pusat dan Jakarta Selatan melalui alur yang dapat direproduksi. Konsentrasi rata-rata mencapai 37,4 µg/m³ di Jakarta Selatan dan 33,0 µg/m³ di Jakarta Pusat, dengan puncak pada Juni–Agustus dan pada malam hari. Kedua stasiun bergerak searah dengan korelasi 0,87, walaupun Jakarta Pusat rata-rata 5,9 µg/m³ lebih rendah dan selisihnya tidak konstan sepanjang waktu. Konsentrasi kemarin merupakan informasi paling kuat, dengan korelasi 0,72–0,73 yang melemah menjadi 0,40–0,44 pada lag 14 hari. Regresi linear yang dipilih pada validasi menurunkan rata-rata MAE dua stasiun dari 7,31 menjadi 6,85 µg/m³ pada uji 2023. Perbaikan ini konsisten lintas tahun, tetapi kecil, dan model meremehkan hari berkonsentrasi di atas 50 µg/m³.

Hasil ini layak digunakan sebagai bahan pembelajaran dan evaluasi akademik berbasis arsip, bukan sebagai sistem peringatan dini atau penilaian kepatuhan baku mutu. Penelitian lanjutan disarankan menambahkan variabel meteorologi serta data stasiun DLH agar cakupan spasial lebih luas. Model atau fungsi kerugian yang lebih peka terhadap puncak konsentrasi juga perlu diuji, dan periode uji perlu diperluas agar kinerja pada musim kemarau dapat dinilai lengkap. Bagi pengguna data publik, penelitian ini merekomendasikan pencatatan versi data dengan checksum, pemeliharaan celah tanpa imputasi tersembunyi, dan pengujian ulang oleh pihak lain sebelum hasil dipublikasikan.

::: tanpaindent
**Ketersediaan Data dan Kode.** Kode, metadata, tabel, gambar, dasbor, dan dokumentasi tersedia di <https://github.com/Wilenn/jakarta-pm25-2020-2023-Kelompok7> pada rilis bertag `final`. Data observasi dapat diperoleh ulang dengan `python src/download_data.py`. Snapshot 6 September 2026 diverifikasi dengan SHA-256 dalam `metadata/download_manifest.json`. Kode dilisensikan MIT, dan lisensi tersebut tidak berlaku untuk data pihak ketiga.

**Kontribusi Penulis.** Waylend Yutani merumuskan masalah, menyusun proposal dan data card, mengelola repositori, menguji reproduksibilitas, serta mengintegrasikan artikel dan presentasi. Fakhri Hauzan Akbar mengolah data, melakukan EDA, membangun dan mengevaluasi model, serta menyusun penilaian risiko.
:::

# Daftar Pustaka {-}

::: pustaka
AirNow. (n.d.). *About the data*. Retrieved September 6, 2026, from <https://www.airnow.gov/about-the-data/>

AirNow. (2025). *Air Quality Data CSV (AQCSV) format specification* (Version 3.1). <https://www.airnowtech.org/resources/AIRNow-I_AQCSV-Final.pdf>

Al Arsy, M. N. A., & Yasir, A. M. (2025). PM2.5 concentration prediction model in Jakarta area using random forest algorithm. *Journal of Computation Physics and Earth Science, 5*(1). <https://doi.org/10.63581/JoCPES.v5i1.04>

Breiman, L. (2001). Random forests. *Machine Learning, 45*(1), 5–32. <https://doi.org/10.1023/A:1010933404324>

Dinas Lingkungan Hidup Provinsi DKI Jakarta. (2023). *Laporan kegiatan pemantauan kualitas udara tahun 2023*. <https://lingkunganhidup.jakarta.go.id/uploads/images/galery/udara-2023-kegiatan_20250702130114.pdf>

Hartini, A. R. A. (2026). *Pemodelan prediksi konsentrasi PM2.5 di DKI Jakarta menggunakan random forest berbasis variabel meteorologi dan musim* [Skripsi, IPB University]. <https://repository.ipb.ac.id/handle/123456789/174966>

Hyndman, R. J., & Athanasopoulos, G. (2021). *Forecasting: Principles and practice* (3rd ed.). OTexts. <https://otexts.com/fpp3/>

Künsch, H. R. (1989). The jackknife and the bootstrap for general stationary observations. *The Annals of Statistics, 17*(3), 1217–1241.

Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research, 12*, 2825–2830.

Pemerintah Republik Indonesia. (2021). *Peraturan Pemerintah Nomor 22 Tahun 2021 tentang Penyelenggaraan Perlindungan dan Pengelolaan Lingkungan Hidup, Lampiran VII: Baku Mutu Udara Ambien*.

Perdana, D., & Muklason, A. (2023). Machine learning untuk peramalan kualitas indeks standar pencemar udara DKI Jakarta dengan metode hibrid ARIMAX-LSTM. *ILKOMNIKA, 5*(3). <https://doi.org/10.28926/ilkomnika.v5i3.588>

Sandve, G. K., Nekrutenko, A., Taylor, J., & Hovig, E. (2013). Ten simple rules for reproducible computational research. *PLoS Computational Biology, 9*(10), e1003285. <https://doi.org/10.1371/journal.pcbi.1003285>

scikit-learn developers. (n.d.). *Common pitfalls and recommended practices*. Retrieved September 6, 2026, from <https://scikit-learn.org/stable/common_pitfalls.html>

U.S. Environmental Protection Agency. (n.d.-a). *Particulate matter (PM) basics*. Retrieved September 6, 2026, from <https://www.epa.gov/pm-pollution/particulate-matter-pm-basics>

U.S. Environmental Protection Agency. (n.d.-b). *ScienceHub license for non-EPA-generated data*. Retrieved September 6, 2026, from <https://pasteur.epa.gov/license/sciencehub-license-non-epa-generated.html>

U.S. Environmental Protection Agency. (n.d.-c). *Web access to RSIG data*. Retrieved September 6, 2026, from <https://www.epa.gov/hesc/web-access-rsig-data>

U.S. Environmental Protection Agency. (2026). *AirNow PM2.5 hourly concentrations (airnow.pm25), Jakarta bounding box, 2020–2023* [Data set]. Remote Sensing Information Gateway. Retrieved September 6, 2026, from <https://www.epa.gov/hesc/web-access-rsig-data>

Wilkinson, M. D., Dumontier, M., Aalbersberg, I. J., Appleton, G., Axton, M., Baak, A., Blomberg, N., Boiten, J.-W., da Silva Santos, L. B., Bourne, P. E., et al. (2016). The FAIR guiding principles for scientific data management and stewardship. *Scientific Data, 3*, 160018. <https://doi.org/10.1038/sdata.2016.18>

World Health Organization. (2021). *WHO global air quality guidelines: Particulate matter (PM2.5 and PM10), ozone, nitrogen dioxide, sulfur dioxide and carbon monoxide*. World Health Organization.
:::
