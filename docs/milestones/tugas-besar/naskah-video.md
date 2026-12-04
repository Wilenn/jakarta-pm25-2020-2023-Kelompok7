# Naskah video presentasi — Kelompok 7

Video menjelaskan proses pengerjaan proyek dengan urutan yang diminta: **tujuan → perencanaan → tahapan implementasi → hasil dan demonstrasi → kesimpulan**. Perkiraan durasi total ±17 menit; sesuaikan dengan batas dari pengampu. Pembicara bergantian agar kedua anggota tampil; ubah pembagian bila perlu.

Persiapan sebelum merekam:

- Buka `presentation/Presentasi_Kelompok07.pptx` (mode presentasi; catatan pembicara ada di setiap slide).
- Siapkan terminal di folder repositori dengan `.venv` aktif dan empat TSV sudah ada di `data/raw/`, agar demo tidak menunggu unduhan.
- Buka `dashboard/index.html` di browser dan halaman GitHub repositori di tab lain.
- Rekam layar dengan aplikasi apa pun (OBS, Zoom, PowerPoint *Record*). Wajah opsional.

| Slide | Bagian | Pembicara | Durasi | Poin yang disampaikan |
| --- | --- | --- | --- | --- |
| 1 | Pembuka | Waylend | 0:30 | Salam, nama dan NPM kedua anggota, judul proyek. |
| 2 | Pembuka | Waylend | 0:40 | Alur video lima bagian. Tekankan: final project = Tugas 1–4 sebagai **satu** penelitian, satu dataset, satu pipeline. |
| 3 | **Tujuan** | Waylend | 1:00 | Tiga persoalan data publik (satuan, kelengkapan, evaluasi). Tujuan: menjawab PA1–PA4. Pengguna hasil: pembelajar analisis data publik. |
| 4 | **Perencanaan** | Waylend | 1:00 | Jadwal enam minggu dari proposal Tugas 1. Keputusan yang dikunci **sebelum** model dilatih: target 18 jam, pembagian waktu, metrik, grid. Pembagian tugas dan pemeriksaan silang. |
| 5 | **Implementasi** | Waylend | 0:50 | Perjalanan Tugas 1 → 4, luaran tiap tahap, dan tag GitHub. Semua bisa dibangun ulang dengan `python run_all.py`. |
| 6 | Implementasi | Fakhri | 0:50 | Sumber AirNow/EPA RSIG, snapshot berchecksum, 65.060 rekaman, celah 2.357 jam di Jakarta Selatan 2023. |
| 7 | Implementasi | Fakhri | 1:00 | Alur pengolahan sampai model; pembagian latih/validasi/uji; dua baseline dan dua model. |
| 8 | Implementasi | Waylend | 0:50 | Uji reproduksi oleh anggota bukan penulis kode: tujuh temuan, terutama versi pandas yang berbeda; semua diperbaiki. |
| 9 | Hasil | Fakhri | 0:50 | PA1: rata-rata 37,4 dan 33,0 µg/m³, puncak Juni–Agustus, tinggi pada malam hari. |
| 10 | Hasil | Fakhri | 0:40 | PA2–PA3: korelasi dua stasiun 0,87; korelasi lag 1 hari 0,72–0,73. |
| 11 | Hasil | Fakhri | 0:50 | PA4: regresi linear terpilih di validasi; MAE uji 6,85 vs 7,31 persistensi (−6,2%). |
| 12 | Hasil | Fakhri | 0:30 | Prediksi mengikuti arah, tetapi puncak tidak tercapai. |
| 13 | Hasil | Fakhri | 0:40 | Bootstrap: selisih −0,48 (IK95% −0,90 s.d. −0,03); konsisten di tiga tahun. |
| 14 | Hasil | Waylend | 0:50 | Temuan kunci: model kalah dari persistensi pada hari > 50 µg/m³; mengapa. |
| 15 | Hasil | Waylend | 0:40 | Keterbatasan dan batas penggunaan: bukan peringatan dini. |
| 16 | **Demo 1** | Waylend | 2:00 | Lihat langkah demo 1 di bawah. |
| 17 | **Demo 2** | Fakhri | 1:30 | Lihat langkah demo 2 di bawah. |
| 18 | Kesimpulan | Keduanya | 1:00 | Masing-masing menyebut peran dan satu pelajaran (refleksi). |
| 19 | **Kesimpulan** | Fakhri | 0:50 | Jawaban PA1–PA4 dalam satu kalimat masing-masing, saran lanjutan, URL repositori dan tag `final`. Penutup. |

## Langkah demo 1: menjalankan proyek (±2 menit)

1. Tampilkan halaman GitHub repositori dan README: ringkasan hasil, tabel tahap, pemecahan masalah.
2. Di terminal, jalankan:

   ```bash
   python run_all.py --lewati-unduh
   ```

   Sambil berjalan, jelaskan tahap yang tercetak (profiling → cleaning → fitur → EDA → model → galat → dasbor → verifikasi). Bila terlalu lama untuk video, potong bagian tengah rekaman.
3. Tunjukkan akhir keluaran: **Status keseluruhan: LULUS**, lalu buka `reports/reproducibility/hasil_verifikasi.md`.
4. Tunjukkan folder `tables/` dan satu angka (misalnya `model_metrik.csv`, MAE 6,85) yang sama dengan slide dan artikel.

## Langkah demo 2: dasbor (±1,5 menit)

1. Buka `dashboard/index.html`.
2. Baca enam KPI (rekaman, cakupan, target harian, MAE, R², selisih dengan interval).
3. Arahkan kursor ke grafik bulanan (tooltip Juni) dan klik **Tampilkan sebagai tabel**.
4. Tunjukkan grafik galat per tingkat: batang > 50 µg/m³ menunjukkan persistensi lebih baik.
5. Gulir ke **Definisi** dan catatan sumber/periode di bawah.
6. Tutup dengan halaman **Releases → final** di GitHub.

Tips: rekam per bagian lalu gabungkan; ucapkan angka dengan satuannya; jangan membaca slide kata per kata.
