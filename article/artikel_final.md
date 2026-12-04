---
lang: id
documentclass: article
classoption: 11pt
numbersections: true
header-includes:
  - \input{template/header.tex}
---

```{=latex}
\begin{titlepage}
\fontsize{12}{15}\selectfont
\centering
\vspace*{0.4cm}
{\bfseries ARTIKEL JURNAL FINAL PROJECT\par}
\vspace{0.25cm}
{\bfseries TUGAS KELOMPOK 4\par}
\vspace{0.25cm}
Pengantar Big Data\par
\vspace{1.0cm}
{\fontsize{17}{21}\selectfont\bfseries Analisis dan Prediksi Konsentrasi PM2.5\\ di DKI Jakarta Berdasarkan Data Historis\\ Kualitas Udara Tahun 2020--2023\par}
\vspace{0.5cm}
Cakupan pengamatan dua stasiun di Jakarta Pusat dan Jakarta Selatan\par
\vspace{1.3cm}
\includegraphics[width=5.2cm]{template/logo_unsika.png}\par
\vspace{1.3cm}
{\bfseries Disusun oleh:\par}
\vspace{0.25cm}
Waylend Yutani (NPM 2410631250113)\par
\vspace{0.12cm}
Fakhri Hauzan Akbar (NPM 2410631250049)\par
\vspace{0.12cm}
Kelompok 07\par
\vspace{1.0cm}
Artikel Jurnal, Reproduksibilitas, dan Final Project\par
\vspace{0.12cm}
Program Studi Sistem Informasi\par
\vspace{0.12cm}
Fakultas Ilmu Komputer\par
\vspace{0.12cm}
Universitas Singaperbangsa Karawang\par
\vspace{0.12cm}
4 Desember 2026\par
\end{titlepage}
\setcounter{page}{1}
\thispagestyle{plain}
\begin{center}
{\sffamily\LARGE\bfseries\color{aksen} Analisis dan Prediksi Konsentrasi PM2.5 di DKI Jakarta\\[2pt] Berdasarkan Data Historis Kualitas Udara Tahun 2020--2023\par}
\vspace{0.9em}
{\large Waylend Yutani\textsuperscript{1} dan Fakhri Hauzan Akbar\textsuperscript{1}\par}
\vspace{0.4em}
{\small \textsuperscript{1}Program Studi Sistem Informasi, Fakultas Ilmu Komputer, Universitas Singaperbangsa Karawang\\
Kelompok 7, mata kuliah Pengantar Big Data\\
Repositori: \texttt{https://github.com/Wilenn/jakarta-pm25-2020-2023-Kelompok7} (rilis \texttt{final})\par}
\end{center}
\vspace{0.6em}
\noindent\rule{\linewidth}{0.4pt}
```

**Abstrak.** Data kualitas udara publik makin mudah diperoleh, tetapi pemanfaatannya untuk peramalan menuntut pemeriksaan satuan, kelengkapan waktu, dan rancangan evaluasi yang tidak membocorkan informasi masa depan. Penelitian ini menganalisis konsentrasi PM2.5 per jam dari dua lokasi pemantauan Kedutaan Amerika Serikat di Jakarta Pusat dan Jakarta Selatan yang disalurkan AirNow melalui EPA RSIG untuk periode 2020–2023 (snapshot 6 September 2026, 65.060 rekaman, cakupan jam 92,77%). Rata-rata harian dibentuk bila sedikitnya 18 dari 24 jam tersedia, kemudian fitur lag 1, 2, 3, 7, dan 14 hari, rata-rata tujuh hari sebelumnya, kalender siklis, dan indikator stasiun dihitung pada kalender lengkap tanpa imputasi. Regresi linear dan Random Forest dibandingkan dengan baseline persistensi dan rata-rata latih menggunakan pembagian waktu latih 2020–2021, validasi 2022, dan uji 2023. Rata-rata harian Jakarta Selatan 37,4 µg/m³ dan Jakarta Pusat 33,0 µg/m³, dengan puncak musiman Juni–Agustus dan korelasi antarstasiun 0,87. Regresi linear terpilih pada validasi (MAE 8,28 µg/m³) dan pada uji 2023 menghasilkan rata-rata MAE dua stasiun 6,85 µg/m³ (R² gabungan 0,62), lebih rendah 6,2% daripada persistensi (7,31 µg/m³); interval bootstrap blok untuk selisihnya −0,90 sampai −0,03 µg/m³. Keunggulan model terkonsentrasi pada hari berkonsentrasi menengah, sedangkan pada hari di atas 50 µg/m³ model meremehkan konsentrasi rata-rata 11,5 µg/m³ dan kalah dari persistensi. Seluruh data, kode, dan tabel dapat dibangun ulang dari repositori publik dengan satu perintah dan diverifikasi otomatis terhadap hasil rujukan.

**Kata kunci:** PM2.5; Jakarta; peramalan deret waktu; Random Forest; regresi linear; reproduksibilitas; data publik.

```{=latex}
\noindent\rule{\linewidth}{0.4pt}
```

# Pendahuluan

PM2.5 adalah partikel di udara dengan diameter 2,5 mikrometer atau lebih kecil. Ukurannya memungkinkan partikel terhirup jauh ke saluran pernapasan, sehingga konsentrasinya menjadi parameter utama pemantauan kualitas udara [1]. Pedoman WHO 2021 menetapkan tingkat 15 µg/m³ untuk rata-rata 24 jam dan 5 µg/m³ untuk rata-rata tahunan [2], sedangkan baku mutu udara ambien nasional dalam Lampiran VII PP 22/2021 menetapkan 55 µg/m³ untuk 24 jam dan 15 µg/m³ untuk satu tahun [3]. Jakarta sebagai pusat aglomerasi Jabodetabek kerap menjadi sorotan karena konsentrasi PM2.5 yang tinggi, dan Dinas Lingkungan Hidup (DLH) DKI Jakarta mengoperasikan jaringan stasiun pemantau kualitas udara sendiri di samping pemantau milik pihak lain [4].

Ketersediaan data kualitas udara melalui layanan web membuka peluang analisis yang dapat diulang oleh siapa pun. Namun, data publik tidak otomatis siap pakai. Tiga persoalan sering muncul. Pertama, satuan: nilai indeks pencemar berbeda makna dari konsentrasi dalam µg/m³, dan mencampurkan keduanya membuat target serta pembahasan tidak konsisten. Kedua, kelengkapan: celah pengamatan yang panjang dapat menggeser periode yang terwakili dan mengubah arti fitur historis bila lag dihitung per baris, bukan per hari kalender. Ketiga, evaluasi: pembagian data acak pada deret waktu memungkinkan informasi masa depan masuk ke pelatihan sehingga galat tampak lebih kecil daripada kenyataan [13], [14].

Penelitian ini memakai konsentrasi PM2.5 per jam dari dua lokasi pemantauan yang dipadankan dengan stasiun Kedutaan Amerika Serikat di Jakarta Pusat dan Jakarta Selatan, yang disalurkan AirNow dan diakses melalui EPA Remote Sensing Information Gateway (RSIG) [5], [6]. Nama DKI Jakarta pada judul menunjukkan wilayah studi; hasil dua stasiun tidak dimaksudkan sebagai estimasi rata-rata kota ataupun paparan penduduk.

Tujuan penelitian dirumuskan dalam empat pertanyaan analitik (PA). PA1: bagaimana distribusi dan pola temporal PM2.5 pada masing-masing stasiun? PA2: bagaimana perbedaan kedua stasiun pada tanggal yang sama? PA3: seberapa kuat hubungan konsentrasi harian dengan konsentrasi 1, 2, 3, 7, dan 14 hari sebelumnya? PA4: apakah regresi linear atau Random Forest menghasilkan galat peramalan satu hari ke depan yang lebih rendah daripada baseline sederhana?

Kontribusi penelitian bukan algoritma baru, melainkan alur analisis yang dapat ditelusuri dari berkas sumber sampai tabel evaluasi: identitas snapshot dikunci dengan checksum, celah data dipertahankan dan dilaporkan, semua model dinilai pada baris yang sama, dan keseluruhan hasil dapat dibangun ulang serta dicek otomatis dari repositori publik. Bagian 2 meninjau pustaka, Bagian 3 menjelaskan data dan metode, Bagian 4 menyajikan hasil, Bagian 5 membahas makna dan keterbatasannya, dan Bagian 6 menyimpulkan.

# Tinjauan Pustaka

## Konsentrasi harian dan mutu pengamatan

Konsentrasi PM2.5 menyatakan massa partikel per volume udara (µg/m³). Rata-rata harian dibentuk dari pengamatan per jam pada hari kalender setempat; karena itu aturan kelengkapan minimum diperlukan agar hari dengan sedikit pengamatan tidak menghasilkan nilai yang bias. AirNow menyatakan bahwa data yang dipublikasikannya bersifat awal dan belum melalui seluruh validasi untuk basis data regulatori AQS [6]. Kode kendali mutu dalam format AQCSV, misalnya kode 0 yang berarti valid, menunjukkan status pemeriksaan operasional, bukan sertifikasi regulatori [7]. Konsekuensinya, versi data yang dipakai perlu diidentifikasi secara tegas agar angka penelitian dapat ditelusuri.

## Peramalan PM2.5 di Jakarta

Al Arsy dan Yasir menerapkan Random Forest untuk memprediksi konsentrasi PM2.5 Jakarta dengan data 2015–2024 dan melaporkan MAE 14,44, RMSE 18,75, serta R² 0,61 [8]. Perdana dan Muklason meramalkan Indeks Standar Pencemar Udara (ISPU) Jakarta dengan hibrida ARIMAX–LSTM yang memakai variabel eksternal [9]. Hartini memodelkan PM2.5 per jam dari lima SPKU DLH periode 2021–2025 dengan Random Forest berbasis variabel meteorologi dan musim; pada horizon satu jam, MAE berkisar 6,66–8,56 µg/m³ dan R² 0,64–0,80, tetapi R² turun menjadi 0,19–0,42 pada horizon 24 jam [10]. Ketiga studi menunjukkan bahwa Random Forest lazim dipakai untuk data kualitas udara Jakarta, tetapi target, agregasi, periode, variabel, dan rancangan evaluasinya berbeda, sehingga angka mereka bukan pembanding langsung bagi penelitian ini.

## Baseline, model, dan evaluasi deret waktu

Dalam peramalan, metode naif seperti persistensi (nilai terakhir dijadikan prediksi) adalah tolok ukur wajib: model yang lebih kompleks baru bermanfaat bila galatnya lebih rendah pada sampel evaluasi yang sama [13]. Regresi linear memodelkan hubungan aditif antara fitur dan target sehingga mudah ditafsirkan. Random Forest menggabungkan banyak pohon keputusan yang dilatih pada sampel bootstrap dan subset fitur acak untuk menangkap hubungan nonlinier dan interaksi [11]; implementasinya tersedia dalam scikit-learn [12]. Evaluasi deret waktu menempatkan data pelatihan sebelum data uji, dan transformasi yang mempelajari parameter dari data, seperti standardisasi, hanya boleh dipasang pada data latih untuk mencegah kebocoran [13], [14]. Karena galat harian berautokorelasi, ketidakpastian selisih kinerja lebih tepat diperkirakan dengan bootstrap blok yang mempertahankan ketergantungan antarhari [15].

## Reproduksibilitas analisis data

Prinsip FAIR menekankan agar data dan metadata dapat ditemukan, diakses, saling dioperasikan, dan digunakan ulang [16]. Pada tingkat praktik, Sandve dkk. merumuskan aturan sederhana untuk penelitian komputasional yang dapat direproduksi: mencatat cara setiap hasil diperoleh, menghindari langkah manual, mengunci versi perangkat lunak, mencatat seed, dan menyimpan data mentah bersama keluaran antara [17]. Penelitian ini menerapkan prinsip tersebut melalui manifest berchecksum, skrip berurutan tanpa langkah manual, versi dependensi yang dikunci, seed tetap, serta uji reproduksi oleh anggota yang bukan penulis utama kode.

# Metode Penelitian

## Data dan akuisisi

Data diunduh dari layanan web EPA RSIG dengan parameter `airnow.pm25` dalam empat permintaan tahunan untuk kotak wilayah bujur 106,6–107,1 dan lintang −6,5 sampai −6,0 [5]. Batas waktu permintaan disetarakan dari WIB ke UTC agar hari pertama dan terakhir tidak terpotong. Akses dilakukan pada 6 September 2026; URL, ukuran, jumlah baris, dan SHA-256 setiap berkas disimpan dalam manifest repositori, dan setiap skrip berhenti bila checksum tidak cocok. Dua lokasi teramati dipadankan dengan Tabel 1 laporan DLH DKI Jakarta tahun 2023 berdasarkan kedekatan koordinat [4] (Tabel 1).

: Identitas lokasi pemantauan.

| Lokasi analisis | Kode situs | ID RSIG | Bujur | Lintang | Rekaman per jam |
|:-------------|:-------------|------:|---------:|---------:|---------:|
| Jakarta Selatan | 360JK1010001 | 4057 | 106,79324 | −6,23670 | 31.518 |
| Jakarta Pusat | 360JK1010002 | 4058 | 106,83424 | −6,18254 | 33.542 |

## Pemeriksaan mutu dan persiapan data

Waktu UTC dikonversi ke Waktu Indonesia Barat (WIB), kemudian kode situs, kode parameter (88101), dan kode mutu diurai dari kolom metadata situs. Kalender jam lengkap dibentuk untuk tiap stasiun; slot tanpa rekaman ditandai kosong dan tidak diisi. Profiling tidak menemukan nilai kosong, nilai nonnumerik, duplikasi stasiun–jam, nilai negatif, ataupun perubahan skema antarberkas. Seluruh rekaman berkode mutu 0. Sebanyak 49 nilai nol dipertahankan karena tidak ada bukti bahwa nilai itu sebenarnya data hilang. Nilai ekstrem tidak dihapus otomatis: penanda IQR menandai 713 jam di Jakarta Selatan dan 599 jam di Jakarta Pusat, tetapi tidak ada nilai di atas 500 µg/m³ atau urutan nilai identik yang mencurigakan.

Target harian `pm25_daily_ug_m3` adalah rata-rata jam valid pada hari kalender WIB bila sedikitnya 18 dari 24 jam tersedia. Aturan 18 jam ini merupakan keputusan metodologis proyek, bukan standar regulatori. Dari 2.922 stasiun–hari, aturan tersebut menghasilkan 2.700 target dan 222 hari kosong. Celah terpanjang adalah 2.357 jam di Jakarta Selatan (22 Mei sampai 28 Agustus 2023), sehingga cakupan jam stasiun itu pada 2023 hanya 70,63%; Jakarta Pusat memiliki celah 493 jam pada 13 November sampai 3 Desember 2023.

## Fitur dan rancangan peramalan

Untuk hari target *t* pada satu stasiun, prediksi hanya memakai informasi sampai *t*−1. Sebelas fitur dibentuk: konsentrasi harian pada *t*−1, *t*−2, *t*−3, *t*−7, dan *t*−14; rata-rata tujuh hari sebelumnya (dihitung hanya bila ketujuh hari tersedia); sinus dan kosinus bulan serta hari dalam minggu; dan indikator stasiun Jakarta Pusat. Lag dihitung pada kalender harian lengkap per stasiun sehingga *t*−7 selalu berarti tujuh hari kalender. Baris dipakai hanya bila target dan seluruh fitur tersedia.

Pembagian mengikuti tahun hari target (Tabel 2). Kandidat dilatih pada 2020–2021 dan dipilih berdasarkan skor utama di validasi 2022. Model terpilih kemudian dilatih ulang pada 2020–2022 dan diuji satu kali pada 2023 tanpa pemilihan ulang parameter. Pengujian bersifat simulasi berbasis arsip yang mengasumsikan data hari sebelumnya sudah tersedia saat prediksi dibuat.

: Jumlah stasiun–hari yang memenuhi syarat target dan fitur.

| Pembagian | Periode target | Jakarta Selatan | Jakarta Pusat | Total |
|:--|:--|--:|--:|--:|
| Pelatihan | 2020–2021 | 641 | 628 | 1.269 |
| Validasi | 2022 | 302 | 291 | 593 |
| Pelatihan ulang | 2020–2022 | 943 | 919 | 1.862 |
| Pengujian akhir | 2023 | 229 | 317 | 546 |

## Model, metrik, dan pemilihan

Dua baseline dibandingkan: persistensi (prediksi = konsentrasi hari sebelumnya) dan rata-rata target latih per stasiun. Model lanjutan adalah regresi linear dengan standardisasi fitur kontinu di dalam *pipeline* dan Random Forest [11], [12] dengan grid 18 konfigurasi: `n_estimators` $\in$ {200, 500}, `max_depth` $\in$ {5, 10, tanpa batas}, dan `min_samples_leaf` $\in$ {1, 3, 5}, seluruhnya dengan `random_state` 42.

Metrik utama adalah MAE karena berada dalam satuan target. RMSE dan R² dilaporkan sebagai pendamping, per stasiun dan gabungan. Skor utama adalah rata-rata MAE kedua stasiun dengan bobot sama agar stasiun dengan sampel lebih banyak tidak mendominasi. Bila skor dua kandidat sama sampai tiga desimal, model yang lebih sederhana dipilih. Penurunan galat terhadap persistensi dihitung sebagai (skor persistensi − skor model) / skor persistensi.

## Kestabilan, analisis galat, dan reproduksibilitas

Kestabilan diperiksa melalui (a) tiga lipatan jendela meluas dengan tahun target 2021, 2022, dan 2023; (b) enam seed Random Forest; dan (c) bootstrap blok tujuh hari kalender dengan 2.000 ulangan pada data uji, dengan tanggal diambil bersama untuk kedua stasiun [15]. Analisis galat mencakup galat per bulan, per tingkat konsentrasi teramati, autokorelasi residual, serta hari dengan galat terbesar. Kepentingan fitur dihitung dengan permutasi (30 ulangan) pada data validasi dan ditafsirkan secara deskriptif. Sensitivitas diuji dengan mengeluarkan dua periode yang ditandai saat EDA, yakni Jakarta Pusat 1–26 Juli 2022 dan Januari–Juni 2020.

Seluruh langkah dijalankan oleh skrip Python 3.12 (pandas 3.0.6, numpy 2.5.4, scikit-learn 1.9.1) yang dipanggil berurutan oleh `run_all.py`. Setelah pipeline selesai, `src/verify_reproduction.py` membandingkan tabel yang baru dihasilkan dengan salinan rujukan rilis final pada toleransi 0,001. Anggota yang bukan penulis utama kode menjalankan proyek dari lingkungan kosong mengikuti README; masalah yang ditemukan dan perbaikannya dilaporkan di repositori.

# Hasil

## Kelengkapan dan pola temporal (PA1)

Tabel 3 meringkas distribusi target harian. Jakarta Selatan memiliki rata-rata lebih tinggi dan sebaran sedikit lebih lebar daripada Jakarta Pusat. Kedua distribusi harian hampir simetris (kemencengan 0,19 dan 0,26), berbeda dengan data per jam yang condong ke kanan (kemencengan 1,14 dan 1,02).

: Statistik deskriptif PM2.5 harian 2020–2023 (µg/m³).

| Stasiun | Hari target | Cakupan hari | Rata-rata | Median | Simp. baku | P95 | Maks. |
|:-----------------|-------:|-------:|-------:|-------:|-------:|------:|------:|
| Jakarta Selatan | 1.309 | 89,6% | 37,37 | 37,17 | 14,82 | 62,58 | 90,12 |
| Jakarta Pusat | 1.391 | 95,2% | 32,97 | 33,00 | 13,77 | 56,19 | 70,75 |

![Deret waktu PM2.5 harian per stasiun. Celah garis menunjukkan hari tanpa target; tanda di dasar sumbu menandai hari dengan kurang dari 18 jam pengamatan.](../figures/01_deret_waktu_harian.png){width=95%}

Pola musiman konsisten pada kedua stasiun (Gambar 2). Rata-rata bulanan tertinggi terjadi pada Juni (Jakarta Selatan 52,45 µg/m³; Jakarta Pusat 42,80 µg/m³) dan terendah pada Februari (26,78 dan 21,33 µg/m³). Pola harian juga jelas: rata-rata per jam tertinggi terjadi sekitar tengah malam hingga dini hari (44,75 µg/m³ pukul 00.00 di Jakarta Selatan; 39,68 µg/m³ pukul 01.00 di Jakarta Pusat) dan terendah pada sore hari (27,34 µg/m³ pukul 15.00; 23,16 µg/m³ pukul 16.00). Variasi menurut hari dalam minggu lebih kecil, sekitar 32,0–33,7 µg/m³ di Jakarta Pusat dan 35,4–38,7 µg/m³ di Jakarta Selatan. Secara tahunan, Jakarta Pusat mencatat rata-rata terendah pada 2022 (26,89 µg/m³) dan tertinggi pada 2023 (37,34 µg/m³).

![Sebaran PM2.5 harian menurut bulan pada kedua stasiun; *n* menunjukkan jumlah hari teramati per bulan.](../figures/02_boxplot_bulanan.png){width=98%}

## Perbandingan dua stasiun (PA2)

Pada 1.256 tanggal ketika kedua stasiun memiliki target, korelasi Pearson konsentrasi harian adalah 0,87 (Spearman 0,87). Jakarta Pusat rata-rata 5,89 µg/m³ lebih rendah (median selisih −4,58 µg/m³) dan lebih tinggi daripada Jakarta Selatan hanya pada 17,5% tanggal. Selisih tersebut tidak konstan sepanjang waktu (Gambar 3): pada Januari–Juni 2020 rata-rata selisih bulanan berkisar −13,9 sampai −16,3 µg/m³, lalu mengecil menjadi −7,4 µg/m³ pada Juli 2020 dan sekitar −0,9 µg/m³ pada Agustus 2020. Selain itu, setelah celah data 27–30 Juni 2022, Jakarta Pusat mencatat 2,6–4,8 µg/m³ pada 1–5 Juli 2022 ketika Jakarta Selatan mencatat 21–73 µg/m³. Penyebab kedua pola ini tidak dapat ditentukan dari data yang tersedia, sehingga keduanya diuji melalui analisis sensitivitas, bukan dikoreksi.

![Kiri: pasangan konsentrasi harian dua stasiun pada tanggal yang sama. Kanan: selisih harian Jakarta Pusat dikurangi Jakarta Selatan.](../figures/06_perbandingan_dua_stasiun.png){width=95%}

## Hubungan dengan riwayat konsentrasi (PA3)

Pada data latih 2020–2021, korelasi konsentrasi harian dengan nilai sehari sebelumnya adalah 0,72 (Jakarta Selatan) dan 0,73 (Jakarta Pusat). Korelasi menurun menjadi 0,51 dan 0,54 pada lag 3 hari, 0,47 dan 0,49 pada lag 7 hari, serta 0,40 dan 0,44 pada lag 14 hari. Rata-rata tujuh hari sebelumnya berkorelasi 0,67 dan 0,68. Hubungan ini menunjukkan persistensi kuat dalam jangka beberapa hari, tetapi bersifat statistik dan tidak menunjukkan sebab.

## Pemilihan model dan hasil uji (PA4)

Pada validasi 2022, regresi linear menghasilkan skor utama 8,285 µg/m³, Random Forest terbaik (200 pohon, kedalaman maksimum 5, minimal 3 sampel per daun) 8,336 µg/m³, persistensi 9,063 µg/m³, dan rata-rata latih 10,989 µg/m³. Selisih 0,051 µg/m³ antara regresi linear dan Random Forest jauh di atas batas seri 0,001, sehingga regresi linear terpilih. Konfigurasi Random Forest yang lebih dalam menghasilkan galat validasi lebih besar, hingga 8,632 µg/m³ untuk pohon tanpa batas kedalaman dan satu sampel per daun.

: Kinerja pada data uji 2023 (*n* = 546; Jakarta Selatan 229, Jakarta Pusat 317). Skor utama adalah rata-rata MAE dua stasiun. Satuan MAE dan RMSE µg/m³.

| Model | MAE Selatan | MAE Pusat | Skor utama | RMSE gab. | R² gab. | Penurunan vs persistensi |
|:------------------------------|-------:|-------:|-------:|-------:|------:|---------:|
| Rata-rata latih | 11,27 | 13,05 | 12,16 | 14,59 | −0,11 | −66,5% |
| Persistensi | 7,64 | 6,97 | 7,31 | 9,42 | 0,54 | — |
| **Regresi linear (terpilih)** | **7,30** | **6,41** | **6,85** | **8,56** | **0,62** | **6,2%** |
| Random Forest (terbaik validasi) | 7,10 | 6,38 | 6,74 | 8,45 | 0,63 | 7,8% |

Pada uji 2023, regresi linear menurunkan skor utama 6,2% terhadap persistensi (Tabel 4). Random Forest yang tetap dilaporkan sebagai pembanding memperoleh skor sedikit lebih rendah (6,74 µg/m³), tetapi tidak dipilih karena keputusan dibuat di validasi. Per stasiun, R² regresi linear adalah 0,55 di Jakarta Selatan dan 0,66 di Jakarta Pusat. Gambar 4 memperlihatkan bahwa prediksi mengikuti arah perubahan konsentrasi, tetapi puncak tajam sering tidak tercapai.

![Konsentrasi teramati, persistensi, dan prediksi regresi linear pada data uji 2023. Jakarta Selatan tidak memiliki sampel uji pada Juni–Agustus akibat celah data.](../figures/08_teramati_vs_prediksi_uji.png){width=95%}

## Kestabilan dan ketidakpastian

Bootstrap blok menghasilkan selisih skor utama regresi linear terhadap persistensi −0,48 µg/m³ dengan interval 95% −0,90 sampai −0,03 µg/m³; regresi linear lebih baik pada 98,4% ulangan. Untuk Random Forest selisihnya −0,61 µg/m³ (interval −1,02 sampai −0,22). Pada tiga lipatan jendela meluas, regresi linear selalu lebih rendah daripada persistensi: 7,68 lawan 8,39 µg/m³ pada 2021, 8,28 lawan 9,06 pada 2022, dan 6,85 lawan 7,31 pada 2023 (Gambar 5). Enam seed Random Forest hanya menggeser skor uji dalam rentang 6,74–6,78 µg/m³. Mengeluarkan Jakarta Pusat 1–26 Juli 2022 mengubah skor uji kurang dari 0,01 µg/m³ dan skor validasi kurang dari 0,04 µg/m³ tanpa mengubah model terpilih. Mengeluarkan Januari–Juni 2020 dari data latih justru sedikit menaikkan skor uji regresi linear menjadi 6,89 µg/m³.

![Skor utama per tahun target pada lipatan jendela meluas; data latih mencakup semua tahun sebelumnya.](../figures/11_kestabilan_lintas_tahun.png){width=68%}

## Analisis galat dan kepentingan fitur

Galat bergantung pada tingkat konsentrasi (Tabel 5). Regresi linear unggul jelas pada hari dengan konsentrasi teramati 20–50 µg/m³, yang mencakup 66% sampel uji. Pada hari di atas 50 µg/m³ (89 hari), model meremehkan konsentrasi rata-rata 11,47 µg/m³ dengan MAE 11,53 µg/m³, lebih buruk daripada persistensi (8,89 µg/m³). Pada hari di bawah 20 µg/m³ (95 hari), model melebihkan rata-rata 6,73 µg/m³. Residual regresi linear hampir tidak berautokorelasi (0,04 pada lag satu hari), sedangkan residual persistensi berautokorelasi negatif (−0,23). Galat bulanan terbesar terjadi pada Mei di Jakarta Selatan (MAE 11,38 µg/m³, 21 hari).

: MAE dan bias (prediksi − teramati) data uji 2023 menurut tingkat konsentrasi teramati (µg/m³).

| Tingkat teramati (µg/m³) | *n* | MAE persistensi | MAE regresi linear | Bias regresi linear | MAE Random Forest |
|:--------------|----:|--------:|--------:|--------:|--------:|
| < 20 | 95 | 4,95 | 6,83 | +6,73 | 6,81 |
| 20–35 | 152 | 7,20 | 5,60 | +2,83 | 5,91 |
| 35–50 | 210 | 7,63 | 5,60 | −2,32 | 5,40 |
| > 50 | 89 | 8,89 | 11,53 | −11,47 | 10,87 |

![Diagnostik residual regresi linear pada data uji: histogram galat, galat terhadap prediksi, dan prediksi terhadap nilai teramati.](../figures/09_diagnostik_residual_uji.png){width=98%}

Kepentingan fitur permutasi menunjukkan dominasi `lag_1`: mengacaknya menaikkan MAE validasi 2,93 µg/m³, sedangkan fitur berikutnya, rata-rata tujuh hari sebelumnya dan kosinus bulan, masing-masing hanya 0,22 dan 0,20 µg/m³. Koefisien terstandardisasi searah dengan temuan ini (lag 1: 7,69; rata-rata tujuh hari: 2,55; kosinus bulan: −2,99; indikator Jakarta Pusat: −1,55).

# Pembahasan

**Makna kinerja model.** Peramalan satu hari ke depan berbasis riwayat konsentrasi memberikan perbaikan yang konsisten tetapi kecil terhadap persistensi. Konsistensi tampak dari tiga lipatan tahunan dan proporsi bootstrap di atas 98%. Ukurannya kecil karena interval selisih regresi linear hampir menyentuh nol. Hal ini sejalan dengan PA3: korelasi lag satu hari sekitar 0,72–0,73 membuat persistensi menjadi tolok ukur yang sulit dikalahkan, sebagaimana lazim dalam praktik peramalan [13]. Dari sisi model, regresi linear yang sederhana setara dengan Random Forest dangkal; konfigurasi Random Forest yang lebih kompleks justru memburuk di validasi. Dengan sebelas fitur yang hampir seluruhnya turunan dari deret yang sama, hubungan yang dapat dipelajari sebagian besar linear, sehingga tambahan kompleksitas tidak memberi manfaat yang berarti.

**Di mana model membantu dan di mana tidak.** Temuan terpenting adalah bahwa perbaikan rata-rata berasal dari hari berkonsentrasi menengah, sedangkan pada hari tertinggi model justru lebih buruk daripada persistensi. Model menarik prediksi ke arah rata-rata: rata-rata tujuh hari dan fitur musiman meredam lonjakan, sehingga puncak diremehkan dan hari bersih dilebihkan. Bagi penggunaan yang peduli pada hari berpolusi tinggi, misalnya informasi bagi kelompok rentan, karakter ini merugikan. Persistensi bereaksi lebih cepat terhadap kondisi kemarin, tetapi juga menimbulkan galat berautokorelasi negatif karena selalu tertinggal satu hari. Tanpa variabel penjelas seperti angin, curah hujan, ketinggian lapisan batas, atau emisi, model berbasis riwayat tidak memiliki informasi untuk mengantisipasi perubahan mendadak.

**Pola temporal.** Puncak musiman Juni–Agustus dan titik rendah Januari–Februari bertepatan dengan musim kemarau dan musim hujan di Jakarta, sejalan dengan pola yang dilaporkan studi PM2.5 Jakarta berbasis meteorologi [10]. Pola harian dengan puncak malam hingga dini hari dan titik rendah sore hari konsisten dengan dugaan peran ketinggian lapisan percampuran atmosfer, tetapi penelitian ini tidak memiliki data meteorologi untuk mengujinya, sehingga penjelasan tersebut tetap berupa hipotesis. Sebagai konteks, rata-rata harian kedua stasiun (33–37 µg/m³) jauh di atas pedoman 24 jam WHO 2021 sebesar 15 µg/m³ [2]. Persentil ke-95 Jakarta Selatan (62,58 µg/m³) melampaui baku mutu 24 jam PP 22/2021 sebesar 55 µg/m³ [3]. Perbandingan ini bersifat ilustratif dan bukan penilaian kepatuhan, karena data AirNow bersifat awal dan hanya mencakup dua lokasi.

**Perbandingan dengan penelitian terdahulu.** Skor uji penelitian ini (MAE 6,7–6,9 µg/m³; R² 0,62–0,63) tidak dapat disimpulkan lebih baik daripada MAE 14,44 dan R² 0,61 yang dilaporkan Al Arsy dan Yasir [8], karena dataset, agregasi, periode, dan rancangan evaluasinya berbeda. Hartini melaporkan R² 0,19–0,42 untuk horizon 24 jam pada data per jam dengan variabel meteorologi [10]. Karena horizon, target, dan agregasinya berbeda, perbandingan itu hanya menunjukkan bahwa orde galat penelitian ini wajar, bukan keunggulan.

**Reproduksibilitas.** Seluruh angka dalam artikel ini dibaca dari tabel yang dihasilkan skrip dan dapat dibangun ulang dengan `python run_all.py`. Uji reproduksi Tugas 4 menemukan masalah yang tidak terlihat oleh penulis kode. Versi dependensi dalam `requirements.txt` (pandas 2.2.3, numpy 2.3.5) berbeda dari versi yang benar-benar menghasilkan tabel (pandas 3.0.6, numpy 2.5.4). Pembacaan berkas JSON tanpa *encoding* eksplisit berisiko gagal di Windows. Pesan galat ketika data mentah belum ada juga tidak memberi petunjuk. Ketiganya telah diperbaiki, dan verifikasi otomatis kini membandingkan hasil baru dengan rujukan rilis final. Pengalaman ini menegaskan bahwa reproduksibilitas perlu diuji oleh orang lain di lingkungan kosong, tidak cukup diasumsikan oleh penulis kode [17].

**Kesesuaian dengan rancangan Tugas 1.** Proposal Tugas 1 menetapkan target, fitur, pembagian waktu, baseline, metrik, aturan seri, dan grid Random Forest sebelum model dilatih, dan seluruhnya dijalankan tanpa perubahan. Proposal membedakan dua kriteria keberhasilan. Kriteria pelaksanaan meliputi sumber yang dapat ditelusuri, satuan dan waktu yang konsisten, pemisahan periode yang benar, dan perbandingan yang dapat diulang; seluruhnya terpenuhi. Kriteria prediktif dinilai terhadap persistensi dan terpenuhi secara terbatas, yaitu perbaikan 6,2% dengan interval selisih yang mendekati nol.

**Keterbatasan.** Pertama, hanya dua lokasi yang diamati, sehingga hasil tidak mewakili seluruh Jakarta. Kedua, celah data tidak acak: Jakarta Selatan tidak memiliki sampel uji pada Juni–Agustus 2023, padahal bulan-bulan itu termasuk periode konsentrasi tertinggi. Akibatnya, galat uji stasiun tersebut kemungkinan lebih optimis daripada kondisi sepanjang tahun. Ketiga, evaluasi hanya memakai satu tahun uji dengan 546 sampel. Keempat, fitur terbatas pada riwayat PM2.5 dan kalender. Kelima, evaluasi adalah simulasi berbasis arsip; waktu ketersediaan data secara historis tidak terbukti. Keenam, penyebab pergeseran selisih antarstasiun pada awal 2020 dan nilai rendah Jakarta Pusat pada Juli 2022 belum diketahui. Sesuai proposal, perbedaan antartahun 2020–2023 tidak ditafsirkan sebagai efek pandemi atau kebijakan tertentu karena rancangan ini tidak dapat membuktikannya. Terakhir, hak redistribusi snapshot belum dipastikan, sehingga data tingkat baris tidak disertakan di repositori dan harus diunduh ulang.

# Kesimpulan

Penelitian ini menganalisis PM2.5 harian 2020–2023 pada dua stasiun di Jakarta Pusat dan Jakarta Selatan dengan alur yang dapat direproduksi. Untuk PA1, konsentrasi rata-rata 37,4 µg/m³ di Jakarta Selatan dan 33,0 µg/m³ di Jakarta Pusat, dengan puncak Juni–Agustus dan pola harian yang tinggi pada malam hari. Untuk PA2, kedua stasiun berkorelasi kuat (0,87), dan Jakarta Pusat rata-rata 5,9 µg/m³ lebih rendah, dengan selisih yang tidak konstan sepanjang waktu. Untuk PA3, korelasi lag satu hari sekitar 0,72–0,73 dan menurun menjadi 0,40–0,44 pada lag 14 hari. Untuk PA4, regresi linear yang terpilih pada validasi menurunkan rata-rata MAE dua stasiun dari 7,31 menjadi 6,85 µg/m³ (6,2%) pada uji 2023. Perbaikan itu konsisten lintas tahun, tetapi kecil, dan model meremehkan hari berkonsentrasi tinggi.

Hasil ini hanya layak digunakan sebagai evaluasi akademik berbasis arsip, bukan sistem peringatan dini. Penelitian lanjutan disarankan menambahkan variabel meteorologi dan stasiun DLH, menguji fungsi kerugian atau model yang lebih peka terhadap puncak, serta memperluas periode uji agar kinerja pada musim kemarau dapat dinilai lengkap.

# Deklarasi {-}

**Ketersediaan data dan kode.** Kode, metadata, tabel, gambar, dokumentasi, dan sumber artikel tersedia di <https://github.com/Wilenn/jakarta-pm25-2020-2023-Kelompok7> pada rilis bertag `final` (<https://github.com/Wilenn/jakarta-pm25-2020-2023-Kelompok7/releases/tag/final>). Data observasi diperoleh dari AirNow melalui EPA RSIG (<https://www.epa.gov/hesc/web-access-rsig-data>). URL permintaan dan SHA-256 snapshot 6 September 2026 tercatat di `metadata/download_manifest.json`. Data tingkat baris tidak diredistribusikan karena hak redistribusinya belum dipastikan sesuai ketentuan EPA untuk data yang tidak dibuat EPA [18], tetapi dapat diperoleh ulang dengan `python src/download_data.py`. Seluruh hasil dibangun ulang dengan `python run_all.py` dan diverifikasi dengan `python src/verify_reproduction.py`. Kode dilisensikan dengan MIT. Lisensi itu tidak berlaku untuk data pihak ketiga.

**Kontribusi penulis.** Waylend Yutani: konseptualisasi (penetapan topik, periode, dan judul), perumusan masalah, proposal dan data card, pengelolaan repositori (Tugas 1); uji reproduksibilitas sebagai anggota yang bukan penulis utama kode, integrasi artikel final, dan presentasi (Tugas 4). Fakhri Hauzan Akbar: pengolahan data, profiling, cleaning, dan EDA (Tugas 2); implementasi baseline dan model, evaluasi, pencatatan konfigurasi eksperimen, dan penilaian risiko (Tugas 3). Pembagian ini mengikuti rencana pada proposal Tugas 1. Kedua penulis meninjau dan menyetujui naskah akhir.

**Konflik kepentingan.** Para penulis menyatakan tidak ada konflik kepentingan.

**Pendanaan.** Penelitian ini tidak menerima pendanaan khusus.

**Penggunaan AI generatif.** Asisten AI digunakan untuk membantu peninjauan kode, penyusunan draf, dan pemeriksaan konsistensi angka. Seluruh angka berasal dari tabel keluaran skrip, dan para penulis memeriksa serta bertanggung jawab atas isi naskah.

# Daftar Pustaka {-}

```{=latex}
\small
```

[1] U.S. Environmental Protection Agency. *Particulate Matter (PM) Basics*. <https://www.epa.gov/pm-pollution/particulate-matter-pm-basics>.

[2] World Health Organization. 2021. *WHO Global Air Quality Guidelines: Particulate Matter (PM2.5 and PM10), Ozone, Nitrogen Dioxide, Sulfur Dioxide and Carbon Monoxide*. Geneva: WHO.

[3] Pemerintah Republik Indonesia. 2021. Peraturan Pemerintah Nomor 22 Tahun 2021 tentang Penyelenggaraan Perlindungan dan Pengelolaan Lingkungan Hidup, Lampiran VII: Baku Mutu Udara Ambien.

[4] Dinas Lingkungan Hidup Provinsi DKI Jakarta. 2023. *Laporan Kegiatan Pemantauan Kualitas Udara Tahun 2023*, Tabel 1 (hlm. 7) dan uraian pemantauan Kedutaan Amerika Serikat (hlm. 18). <https://lingkunganhidup.jakarta.go.id/uploads/images/galery/udara-2023-kegiatan_20250702130114.pdf>.

[5] U.S. Environmental Protection Agency. *Web Access to RSIG Data*. <https://www.epa.gov/hesc/web-access-rsig-data>. Diakses 6 September 2026.

[6] AirNow. *About the Data*. <https://www.airnow.gov/about-the-data/>. Diakses 6 September 2026.

[7] AirNow. *Air Quality Data CSV (AQCSV) Format Specification*, versi 3.1, 16 April 2025, Tabel 7. <https://www.airnowtech.org/resources/AIRNow-I_AQCSV-Final.pdf>.

[8] Al Arsy, M. N. A., dan Yasir, A. M. 2025. PM2.5 Concentration Prediction Model in Jakarta Area Using Random Forest Algorithm. *Journal of Computation Physics and Earth Science (JoCPES)*, 5(1). <https://doi.org/10.63581/JoCPES.v5i1.04>.

[9] Perdana, D., dan Muklason, A. 2023. Machine Learning untuk Peramalan Kualitas Indeks Standar Pencemar Udara DKI Jakarta dengan Metode Hibrid ARIMAX-LSTM. *ILKOMNIKA*, 5(3). <https://doi.org/10.28926/ilkomnika.v5i3.588>.

[10] Hartini, A. R. A. 2026. *Pemodelan Prediksi Konsentrasi PM2.5 di DKI Jakarta menggunakan Random Forest berbasis Variabel Meteorologi dan Musim*. Skripsi. Bogor: IPB University. <https://repository.ipb.ac.id/handle/123456789/174966>.

[11] Breiman, L. 2001. Random Forests. *Machine Learning*, 45(1), 5–32. <https://doi.org/10.1023/A:1010933404324>.

[12] Pedregosa, F., dkk. 2011. Scikit-learn: Machine Learning in Python. *Journal of Machine Learning Research*, 12, 2825–2830.

[13] Hyndman, R. J., dan Athanasopoulos, G. 2021. *Forecasting: Principles and Practice*, edisi ke-3. Melbourne: OTexts. <https://otexts.com/fpp3/>.

[14] Scikit-learn Developers. *Common Pitfalls and Recommended Practices*. <https://scikit-learn.org/stable/common_pitfalls.html>.

[15] Künsch, H. R. 1989. The Jackknife and the Bootstrap for General Stationary Observations. *The Annals of Statistics*, 17(3), 1217–1241.

[16] Wilkinson, M. D., dkk. 2016. The FAIR Guiding Principles for Scientific Data Management and Stewardship. *Scientific Data*, 3, 160018. <https://doi.org/10.1038/sdata.2016.18>.

[17] Sandve, G. K., Nekrutenko, A., Taylor, J., dan Hovig, E. 2013. Ten Simple Rules for Reproducible Computational Research. *PLoS Computational Biology*, 9(10), e1003285. <https://doi.org/10.1371/journal.pcbi.1003285>.

[18] U.S. Environmental Protection Agency. *ScienceHub License for Non-EPA-Generated Data*. <https://pasteur.epa.gov/license/sciencehub-license-non-epa-generated.html>. Diakses 6 September 2026.
