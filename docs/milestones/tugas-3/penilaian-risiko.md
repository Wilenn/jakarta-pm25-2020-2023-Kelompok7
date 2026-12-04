# Penilaian risiko dan keterbatasan

Kelompok 7 · Tugas 3 · berlaku untuk analisis dan model peramalan PM2.5 harian pada dua stasiun (Jakarta Pusat dan Jakarta Selatan), 2020–2023.

## 1. Privasi
Data berupa konsentrasi lingkungan per jam dan koordinat stasiun publik. Tidak ada identitas, lokasi, atau perilaku individu. Risiko privasi rendah. Satu-satunya hal yang dijaga adalah tidak menggabungkan data ini dengan data personal (misalnya kunjungan kesehatan) tanpa kajian terpisah. Penggabungan semacam itu di luar lingkup penelitian.

## 2. Keamanan dan integritas
- **Integritas data:** unduhan diverifikasi SHA-256 terhadap manifest; perubahan isi sumber menghentikan proses.
- **Rantai pasok perangkat lunak:** dependensi dicatat (`requirements*.txt`); versi eksperimen dicatat di `model_konfigurasi.json`.
- **Repositori:** tidak ada kunci API, token, atau data pribadi di repo; data observasi dikecualikan melalui `.gitignore`.
- **Risiko residual:** AirNow menyatakan data bersifat awal [2]; nilai arsip bisa berbeda dari data regulatori yang divalidasi.

## 3. Bias dan keterwakilan
| Sumber bias | Bukti dari data | Penanganan | Dampak pada hasil |
| --- | --- | --- | --- |
| Hanya dua lokasi (stasiun Kedutaan AS) | Dua titik; lima SPKU milik DLH tidak dipakai | Hasil per stasiun; tidak digeneralisasi ke seluruh Jakarta | Hasil tidak mewakili wilayah lain |
| Data hilang tidak acak | 5.068 jam hilang; celah 2.357 jam di Jakarta Selatan (Mei–Agustus 2023) | Celah dipertahankan; n dilaporkan | Uji Jakarta Selatan hanya 229 hari dan tanpa Juni–Agustus |
| Aturan 18 jam dan syarat lag | Uji 2023 hanya 546 dari 730 stasiun–hari | Jumlah baris dilaporkan | Komposisi sampel bergeser |
| Pergeseran antarstasiun awal 2020 | Selisih Pusat − Selatan ±14–15 µg/m³ lalu mengecil | Sensitivitas tanpa Jan–Jun 2020 | Tidak mengubah kesimpulan; MAE uji sedikit naik jika dikeluarkan |
| Anomali Jakarta Pusat Juli 2022 | Nilai 2,6–4,8 µg/m³ pada 1–5 Juli 2022 | Sensitivitas tanpa 1–26 Juli 2022 | Skor uji berubah kurang dari 0,01 µg/m³ dan skor validasi kurang dari 0,04 µg/m³; pilihan model tidak berubah |
| **Galat sistematis pada hari tinggi** | Pada hari teramati > 50 µg/m³ model linear menyatakan terlalu rendah rata-rata 11,5 µg/m³; pada hari < 20 µg/m³ terlalu tinggi 6,7 | Dilaporkan sebagai temuan utama | **Model paling kurang andal justru pada hari berpolusi tinggi** |

## 4. Fairness
Tidak ada kelompok manusia dalam data, sehingga fairness dikaji pada tingkat wilayah dan kondisi: (a) wilayah tanpa stasiun tidak terwakili sama sekali, sehingga pengguna di wilayah itu tidak dapat memakai hasil ini; (b) kinerja berbeda antarstasiun (R² uji 0,55 di Selatan, 0,66 di Pusat untuk regresi linear) dan antarkondisi (lebih buruk pada hari tinggi). Jika hasil dipakai untuk layanan publik, sebagian warga akan menerima informasi yang lebih akurat daripada yang lain tanpa alasan yang berkaitan dengan kebutuhan mereka. Penelitian ini tidak dipakai untuk layanan publik.

## 5. Potensi penyalahgunaan
| Penyalahgunaan | Mitigasi |
| --- | --- |
| Dipakai sebagai peringatan dini atau anjuran kesehatan | Dinyatakan bukan sistem peringatan; prediksi menjadi evaluasi akademik berbasis arsip |
| Mengklaim kepatuhan baku mutu atau status regulatori | Data AirNow dinyatakan awal; kode QC 0 tidak dibaca sebagai sertifikasi |
| Menarik kesimpulan sebab-akibat dari lag atau pentingnya fitur | Pernyataan eksplisit bahwa hubungan bersifat statistik; tanpa data meteorologi atau emisi |
| Memilih periode untuk memperlihatkan polusi lebih rendah atau lebih tinggi | Semua tahun dilaporkan beserta jumlah hari; celah ditampilkan |
| Mengolah ulang dan menyebarkan data mentah tanpa memperhatikan hak penyedia | Data tidak diunggah; skrip unduh dan checksum disediakan |

## 6. Pihak terdampak
Warga di sekitar lokasi pemantauan dan pengguna yang mungkin mengandalkan prediksi, terutama kelompok rentan (anak, lansia, penderita gangguan pernapasan) yang paling dirugikan jika hari tinggi diremehkan; DLH dan pengambil kebijakan bila hasil dikutip tanpa konteks; peneliti atau mahasiswa yang menggunakan ulang kode; penyedia data (AirNow/EPA).

## 7. Residual risk
| Risiko | Kemungkinan | Dampak | Level setelah mitigasi | Catatan |
| --- | --- | --- | --- | --- |
| Hari tinggi diremehkan jika model dipakai di luar akademik | Sedang | Tinggi | **Sedang** | Hanya terjadi bila penggunaan di luar lingkup; dilarang secara eksplisit |
| Generalisasi ke seluruh Jakarta | Sedang | Sedang | Sedang | Hasil per stasiun; nama lokasi dibatasi |
| Data awal berbeda dari data regulatori | Sedang | Sedang | Rendah–sedang | Snapshot dan checksum |
| Kebocoran privasi | Sangat rendah | Rendah | Rendah | Tidak ada data personal |
| Salah tafsir sebab-akibat | Sedang | Sedang | Rendah | Pernyataan dan penamaan deskriptif |
| Pelanggaran hak redistribusi | Rendah | Sedang | Rendah | Data dan prediksi tingkat baris tidak diunggah |

## 8. Keterbatasan utama
1. Dua lokasi, empat tahun, dan satu pembagian waktu akhir; 546 sampel uji.
2. Tanpa data meteorologi atau emisi; fitur hanya riwayat konsentrasi.
3. Simulasi berbasis arsip; waktu ketersediaan data historis tidak terbukti.
4. Model linear dan Random Forest meratakan ke arah rata-rata, sehingga puncak diremehkan.
5. Penyebab pergeseran antarstasiun 2020 dan nilai rendah Juli 2022 belum diketahui.
