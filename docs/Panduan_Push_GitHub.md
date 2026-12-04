# Panduan mengunggah ke GitHub dan membuat rilis `final`

Repositori: `https://github.com/Wilenn/jakarta-pm25-2020-2023-Kelompok7`

> **Syarat:** akun GitHub Anda harus diundang sebagai *collaborator* oleh pemilik repositori (Wilenn) melalui **Settings → Collaborators → Add people**. Tanpa itu, pemilik repositori yang mengunggah.

## Cara A: lewat terminal (disarankan untuk rilis final)

```bash
git clone https://github.com/Wilenn/jakarta-pm25-2020-2023-Kelompok7.git
cd jakarta-pm25-2020-2023-Kelompok7
```

Salin seluruh isi paket final ke folder ini (timpa berkas lama). Pastikan tidak ada data di `data/raw/` atau `data/processed/` selain `.gitkeep`, lalu:

```bash
git status                       # periksa: tidak ada *.tsv atau data/processed/*.csv
git add .
git commit -m "Final project: artikel, presentasi, uji reproduksibilitas"
git push origin main
```

Lakukan uji reproduksibilitas (lihat README) dari folder kloningan **baru**. Setelah lulus, commit hasil verifikasinya:

```bash
git add reports/reproducibility/hasil_verifikasi.md docs/milestones/tugas-4/
git commit -m "Hasil uji reproduksibilitas final"
git push origin main
```

Buat tag **setelah** semua berkas final masuk, karena tag menunjuk kondisi repositori saat dibuat:

```bash
git tag -a final -m "Final project Kelompok 7"
git push origin final
```

## Cara B: lewat browser

1. Buka repositori → **Add file → Upload files**, seret isi folder paket (bukan isi `data/raw` atau `data/processed`). Bila lebih dari 100 berkas, unggah per folder.
2. Isi pesan commit, pilih **Commit directly to the main branch**, klik **Commit changes**.
3. Buka **Releases → Draft a new release**. Pada **Choose a tag** ketik `final` dan pilih **Create new tag: final on publish**.
4. **Release title:** `Final Project Kelompok 7`. Salin isi `docs/milestones/tugas-4/release-notes.md` ke deskripsi. Lampirkan `article/artikel_final.pdf` dan `presentation/Presentasi_Kelompok07.pdf` sebagai *assets* (opsional tetapi memudahkan dosen).
5. Klik **Publish release** dan salin URL-nya: `https://github.com/Wilenn/jakarta-pm25-2020-2023-Kelompok7/releases/tag/final`.

## Pemeriksaan akhir sebelum LMS

- Halaman repositori menampilkan `article/`, `presentation/`, `README.md`, `LICENSE`, `requirements*.txt`, `environment.yml`, `tables/`, `figures/`, `docs/`.
- `article/` berisi sumber `.md` dan PDF artikel; `presentation/` berisi `Presentasi_Kelompok07.pdf`.
- `data/raw/` dan `data/processed/` hanya berisi `.gitkeep`.
- Release `final` terlihat di kolom kanan.
- Kedua anggota memasukkan URL repositori dan URL release `final` yang **sama** di LMS masing-masing.
