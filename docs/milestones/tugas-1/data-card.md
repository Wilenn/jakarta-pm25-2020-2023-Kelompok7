# Data card PM2.5 Jakarta 2020–2023

Versi 1.0 · Tugas 1 Kelompok 7 · 6 September 2026

## Identitas dan cakupan

| Elemen | Keterangan |
| --- | --- |
| Nama dataset | Konsentrasi PM2.5 per jam pada dua lokasi pemantauan Jakarta Pusat dan Jakarta Selatan selama 2020–2023. |
| Produsen dan penyedia | Pemantauan yang dipadankan dengan lokasi Kedutaan Amerika Serikat; disalurkan melalui AirNow dan diakses dari EPA RSIG. |
| Dokumentasi akses | [Web Access to RSIG Data](https://www.epa.gov/hesc/web-access-rsig-data). |
| URL unduhan | Empat URL tahunan tersedia di `metadata/download_manifest.json`, dengan parameter `airnow.pm25`, format ASCII/TSV, dan BBOX 106.6,−6.5,107.1,−6.0. |
| DOI | Tidak ada DOI khusus yang dipastikan untuk snapshot empat berkas ini. |
| Versi sumber | Tidak diberi nomor rilis; identitas snapshot memakai tanggal unduh dan SHA-256 per berkas. |
| Tanggal akses | 6 September 2026; waktu UTC per berkas dicatat dalam manifest. |
| Periode | 1 Januari 2020 pukul 00.00 sampai 31 Desember 2023 pukul 23.00 WIB, dengan celah. |
| Unit sumber | Satu jam pada satu stasiun. |
| Unit pemodelan | Satu hari kalender WIB pada satu stasiun. |
| Satuan target | µg/m³, konsentrasi PM2.5. |
| Format dan ukuran | Empat TSV dengan enam kolom, total 65.060 rekaman dan 8.718.348 byte. CSV merupakan hasil pengolahan lokal. |
| Lisensi dan redistribusi | Akses publik tidak langsung memastikan seluruh hak redistribusi snapshot. Observasi mentah dan olahan dikecualikan dari GitHub sampai ketentuan sumber dipastikan. MIT hanya untuk kode orisinal proyek dan dokumentasi teknisnya. |

## Stasiun

| Kode situs | ID RSIG | Nama analisis | Bujur | Lintang |
| --- | --- | --- | --- | --- |
| 360JK1010001 | 4057 | Jakarta Selatan — US Embassy | 106.79324 | −6.23670 |
| 360JK1010002 | 4058 | Jakarta Pusat — US Embassy | 106.83424 | −6.18254 |

Nama analisis diperoleh melalui pemadanan koordinat dengan Tabel 1 [laporan DLH DKI Jakarta tahun 2023](https://lingkunganhidup.jakarta.go.id/uploads/images/galery/udara-2023-kegiatan_20250702130114.pdf). Dua lokasi ini bukan lima SPKU milik DLH dan tidak mewakili seluruh wilayah Jakarta.

## Kamus atribut

| Kolom | Tipe dan makna |
| --- | --- |
| `Timestamp(UTC)` | Waktu UTC; dikonversi ke `timestamp_wib` dengan zona Asia/Jakarta. |
| `LONGITUDE(deg)` / `LATITUDE(deg)` | Bilangan desimal; koordinat stasiun dalam derajat. |
| `STATION(-)` | Identitas stasiun numerik dari RSIG. |
| `pm25(ug/m3)` | Konsentrasi PM2.5 per jam; dipertahankan sebagai `pm25_ug_m3`. |
| `SITE_NAME` | Teks yang memuat kode situs, kode parameter 88101, dan kode QC. |
| `record_present` | Penanda keberadaan rekaman pada kalender jam lengkap. |
| `usable_for_daily` | Nilai numerik hingga, tidak negatif, dan QC 0. |
| `hours_usable` | Banyaknya jam yang memenuhi syarat pada tanggal tertentu. |
| `pm25_daily_ug_m3` | Rata-rata jam yang memenuhi syarat jika sedikitnya 18 jam tersedia; kosong bila kurang. |
| `eligible` | Target harian dan seluruh fitur historis yang diperlukan tersedia. |

## Mutu dan keputusan pengolahan

Kalender lengkap mempunyai 70.128 slot jam. Terdapat 65.060 rekaman atau cakupan 92,77%, sehingga 5.068 slot kosong. Pada baris yang diterima tidak ditemukan duplikasi pasangan stasiun–jam, nilai negatif, atau PM2.5 kosong; 49 nilai nol dipertahankan. Semua kode QC yang diterima bernilai 0. AirNow menyebut datanya bersifat awal dalam [keterangan mutu data](https://www.airnow.gov/about-the-data/), sehingga status QC tidak dianggap sertifikasi regulatori.

Aturan minimal 18 jam menghasilkan 2.700 target dari 2.922 stasiun–hari; 222 hari lainnya tetap kosong. Aturan tersebut merupakan pilihan proyek, bukan pernyataan memenuhi standar pengukuran regulatori. Rata-rata yang dihitung dari jam tersedia tetap berpotensi bias bila jam yang hilang tidak acak.

Celah terpanjang mencapai 2.357 jam di Jakarta Selatan pada Mei–Agustus 2023. Cakupan jam stasiun tersebut pada 2023 sebesar 70,63%. Kalender lengkap dipertahankan sebelum menghitung lag. Tidak ada interpolasi label dan tidak ada penghapusan otomatis nilai ekstrem yang sah.

## Target dan fitur

Peramalan menargetkan konsentrasi harian pada hari t berdasarkan informasi sampai t−1. Sebelas fitur terdiri atas lag 1, 2, 3, 7, dan 14 hari; rata-rata tujuh hari sebelumnya dengan ketujuh hari tersedia; empat fitur siklis bulan dan hari dalam minggu; serta indikator stasiun. Setiap model dibandingkan pada baris yang sama.

| Pembagian | Periode | Stasiun–hari dengan target dan fitur lengkap |
| --- | --- | --- |
| Pelatihan | 2020–2021 | 1.269 |
| Validasi | 2022 | 593 |
| Pengujian | 2023 | 546 |

Pemilihan model menggunakan validasi; model terpilih kemudian dilatih ulang pada 1.862 baris 2020–2022. Skor uji belum dihitung. Pengujian akan berjalan satu hari ke depan secara berurutan, dengan asumsi observasi hari sebelumnya sudah tersedia. Arsip tidak membuktikan waktu publikasi historis setiap nilai.

## Alasan pemilihan dan batas penggunaan

Data dipilih karena mempunyai satuan konsentrasi eksplisit, riwayat beberapa tahun, lokasi yang dapat dilacak, serta akses unduh publik. Data dapat digunakan untuk studi dua stasiun, pembelajaran pengolahan data temporal, dan perbandingan model peramalan. Data tidak berisi identitas individu.

Batas utamanya adalah keterwakilan dua lokasi, hilangnya pengamatan, berkurangnya sampel akibat kebutuhan lag, serta tidak adanya meteorologi atau inventaris emisi. Temuan tidak digunakan untuk menyatakan paparan individual, sebab pencemaran, ataupun kondisi rata-rata seluruh Jakarta. Penggunaan di luar rentang waktu dan lokasi ini memerlukan validasi tambahan.

GitHub memuat kode, metadata, dokumentasi, dan ringkasan audit. Observasi diperoleh kembali melalui skrip unduh atau disalin dari arsip lokal. [Ketentuan EPA untuk data non-EPA](https://pasteur.epa.gov/license/sciencehub-license-non-epa-generated.html) menjadi rujukan untuk pemeriksaan hak penyedia; proposal tidak mengasumsikan lisensi CC untuk dataset ini.

## Reproduksibilitas

Jalankan `src/download_data.py`, `src/prepare_data.py`, kemudian `src/build_features.py`. Manifest mempertahankan identitas snapshot. Laporan audit berada di `reports/audit/`, termasuk `summary.json`, cakupan per stasiun/tahun/bulan, interval kosong, dan kelayakan sampel pemodelan. Dataset dan pertanyaan penelitian diajukan untuk persetujuan sebelum Tugas 2.
