"""Uji asap (smoke test) seluruh pipeline dengan data SINTETIS.

Tujuan: memeriksa dependensi, path, dan alur skrip dari lingkungan kosong
tanpa memerlukan data RSIG asli. Angka yang dihasilkan TIDAK bermakna dan
TIDAK menimpa tables/, figures/, atau reports/ di repositori: semua skrip
dijalankan pada salinan sementara proyek.

Jalankan dari akar proyek:  python tests/smoke_test_sintetis.py
"""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SITES = {'360JK1010001': (4057, 106.79324, -6.23670), '360JK1010002': (4058, 106.83424, -6.18254)}
HEADER = ['Timestamp(UTC)', 'LONGITUDE(deg)', 'LATITUDE(deg)', 'STATION(-)', 'pm25(ug/m3)', 'SITE_NAME']
STEPS = ['profile_data.py', 'prepare_data.py', 'build_features.py', 'eda.py',
         'run_experiment.py', 'error_analysis.py', 'build_dashboard.py']


def make_raw(dest: Path, rng):
    manifest = []
    for year in (2020, 2021, 2022, 2023):
        start = pd.Timestamp(f'{year}-01-01', tz='Asia/Jakarta').tz_convert('UTC')
        end = pd.Timestamp(f'{year + 1}-01-01', tz='Asia/Jakarta').tz_convert('UTC')
        hours = pd.date_range(start, end, freq='h', inclusive='left')
        rows = []
        for code, (sid, lon, lat) in SITES.items():
            doy = hours.dayofyear.to_numpy()
            level = 35 + 12 * np.sin(2 * np.pi * (doy - 100) / 365)
            noise = np.convolve(rng.normal(0, 6, len(hours) + 47), np.ones(48) / 48 * 6, 'valid')
            vals = np.clip(level + noise + rng.normal(0, 4, len(hours)), 0, None).round(1)
            keep = rng.random(len(hours)) > 0.05          # ~5% jam hilang
            keep[:24] = True                              # satu hari penuh untuk pemeriksaan
            for ts, v, k in zip(hours, vals, keep):
                if k:
                    rows.append([ts.strftime('%Y-%m-%dT%H:%M:%S-0000'), f'{lon:.5f}', f'{lat:.5f}', str(sid),
                                 f'{v:.1f}', f'{code};88101;US Embassy (sintetis);qc:0'])
        name = f'airnow_jakarta_{year}.tsv'
        text = '\t'.join(HEADER) + '\n' + '\n'.join('\t'.join(r) for r in rows) + '\n'
        (dest / name).write_text(text, encoding='utf-8')
        body = (dest / name).read_bytes()
        manifest.append({'year_wib': str(year), 'url': 'sintetis', 'filename': name,
                         'sha256': hashlib.sha256(body).hexdigest(), 'bytes': len(body), 'rows': len(rows)})
    return manifest


def main():
    rng = np.random.default_rng(0)
    with tempfile.TemporaryDirectory(prefix='pm25_smoke_') as tmp:
        work = Path(tmp) / 'proyek'
        shutil.copytree(ROOT / 'src', work / 'src')
        shutil.copytree(ROOT / 'metadata', work / 'metadata')
        for sub in ('dashboard', 'data/raw', 'data/processed', 'tables', 'figures', 'reports/audit'):
            (work / sub).mkdir(parents=True, exist_ok=True)
        manifest = make_raw(work / 'data/raw', rng)
        (work / 'metadata/download_manifest.json').write_text(json.dumps(manifest, indent=1), encoding='utf-8')
        for step in STEPS:
            print(f'--> {step}', flush=True)
            r = subprocess.run([sys.executable, str(work / 'src' / step)], cwd=work,
                               capture_output=True, text=True, encoding='utf-8', errors='replace')
            if r.returncode != 0:
                print(r.stdout[-2000:]); print(r.stderr[-4000:])
                sys.exit(f'GAGAL pada {step}')
        expected = ['tables/model_metrik.csv', 'tables/model_konfigurasi.json', 'tables/eda_ringkasan.json',
                    'figures/08_teramati_vs_prediksi_uji.png', 'figures/12_kepentingan_fitur_permutasi.png',
                    'data/processed/forecast_features.csv', 'reports/audit/summary.json', 'dashboard/index.html']
        missing = [p for p in expected if not (work / p).exists()]
        if missing:
            sys.exit(f'GAGAL: keluaran tidak ditemukan: {missing}')
        print('SMOKE TEST LULUS: seluruh 7 skrip pengolahan berjalan dan menghasilkan keluaran yang diharapkan.')


if __name__ == '__main__':
    main()
