"""Menjalankan seluruh pipeline proyek dari data mentah sampai verifikasi.

Pemakaian (dari akar proyek, di dalam lingkungan virtual):
    python run_all.py                 # unduh (jika perlu) lalu semua tahap
    python run_all.py --lewati-unduh  # bila empat TSV sudah ada di data/raw/
    python run_all.py --tanpa-verifikasi
"""
import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TAHAP = [
    ('download_data.py', 'Akuisisi dan verifikasi SHA-256 (Tugas 1-2)'),
    ('profile_data.py', 'Profiling data mentah (Tugas 2)'),
    ('prepare_data.py', 'Cleaning, kalender WIB, target harian, audit (Tugas 1-2)'),
    ('build_features.py', 'Fitur lag dan kelayakan sampel (Tugas 1-2)'),
    ('eda.py', 'Analisis data eksploratif (Tugas 2)'),
    ('run_experiment.py', 'Baseline, regresi linear, Random Forest (Tugas 3)'),
    ('error_analysis.py', 'Analisis galat dan gambar hasil (Tugas 3)'),
    ('build_dashboard.py', 'Dasbor HTML dari tabel hasil (luaran Lampiran A)'),
    ('verify_reproduction.py', 'Bandingkan dengan hasil rujukan rilis final (Tugas 4)'),
]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--lewati-unduh', action='store_true', help='jangan jalankan download_data.py')
    ap.add_argument('--tanpa-verifikasi', action='store_true', help='jangan bandingkan dengan rujukan')
    args = ap.parse_args()
    env = dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8')
    mulai_total = time.time()
    for skrip, ket in TAHAP:
        if skrip == 'download_data.py' and args.lewati_unduh:
            continue
        if skrip == 'verify_reproduction.py' and args.tanpa_verifikasi:
            continue
        print(f'\n=== {skrip}: {ket}', flush=True)
        t0 = time.time()
        r = subprocess.run([sys.executable, str(ROOT / 'src' / skrip)], cwd=ROOT, env=env)
        print(f'--- selesai dalam {time.time() - t0:.0f} detik (kode keluar {r.returncode})', flush=True)
        if r.returncode != 0:
            sys.exit(f'Berhenti: {skrip} gagal. Baca pesan di atas dan bagian Pemecahan masalah di README.')
    print(f'\nSeluruh pipeline selesai dalam {(time.time() - mulai_total) / 60:.1f} menit.')


if __name__ == '__main__':
    main()
