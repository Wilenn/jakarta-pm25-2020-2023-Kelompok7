# Panduan mengunggah ke GitHub (untuk pemula)

Repositori: `https://github.com/Wilenn/jakarta-pm25-2020-2023-Kelompok7`

> **Syarat:** akun GitHub Anda harus diundang sebagai *collaborator* oleh pemilik repositori (Wilenn). Pemilik membukanya di **Settings → Collaborators → Add people**, lalu Anda menerima undangan lewat email. Tanpa ini Anda tidak bisa mengunggah. Alternatifnya, pemilik repositori yang mengunggah.

## Cara A, paling mudah: lewat browser (tanpa Git)

1. Ekstrak ZIP hasil kerja ke komputer Anda.
2. Buka halaman repositori di GitHub, klik **Add file → Upload files**.
3. Seret **isi** folder hasil ekstrak (folder `src`, `docs`, `figures`, `tables`, `README.md`, `.gitignore`, dll.) ke jendela unggah. Jangan unggah isi `data/raw` atau `data/processed`.
4. Di kotak **Commit changes** tulis pesan, misalnya `Tugas 2: kualitas data dan EDA`, pilih **Commit directly to the main branch**, lalu **Commit changes**.
5. Jika ada lebih dari 100 berkas, ulangi per kelompok folder.

### Membuat tag/release `tugas-2`

1. Di halaman utama repositori, klik **Releases** (kolom kanan) → **Create a new release**.
2. Pada **Choose a tag** ketik `tugas-2`, lalu pilih **Create new tag: tugas-2 on publish**.
3. Isi **Release title**: `Tugas 2 Akuisisi, Kualitas Data, dan EDA`. Isi deskripsi singkat.
4. Klik **Publish release**.
5. Salin URL halaman release itu (bentuknya `.../releases/tag/tugas-2`) untuk dimasukkan ke LMS.

Lakukan langkah tag **setelah** semua berkas Tugas 2 selesai diunggah, karena tag menunjuk ke kondisi repositori saat dibuat.

## Cara B: lewat terminal (Git)

Sekali saja, di folder hasil ekstrak:

```bash
git clone https://github.com/Wilenn/jakarta-pm25-2020-2023-Kelompok7.git
cd jakarta-pm25-2020-2023-Kelompok7
```

Salin berkas hasil kerja ke dalam folder ini (timpa yang lama), lalu:

```bash
git status                      # lihat apa yang berubah
git add .
git commit -m "Tugas 2: kualitas data dan EDA"
git push origin main
git tag tugas-2
git push origin tugas-2
```

Jika diminta masuk, gunakan akun GitHub dan *Personal Access Token* (bukan kata sandi) atau GitHub Desktop.

## Pemeriksaan akhir

- Halaman repositori menampilkan folder `figures/` dan `tables/`.
- Folder `data/raw/` dan `data/processed/` hanya berisi `.gitkeep`.
- Release `tugas-2` terlihat di kolom kanan.
