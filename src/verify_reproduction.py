"""Bandingkan hasil yang baru dihasilkan dengan hasil rujukan rilis final.

Rujukan disimpan di reports/reproducibility/referensi/ (salinan tabel saat rilis
`final`). Skrip ini dijalankan SETELAH pipeline selesai (lihat run_all.py).
Angka dianggap sama bila selisih absolutnya <= TOLERANSI. Hitungan sampel harus
identik. Hasil ditulis ke reports/reproducibility/hasil_verifikasi.md.

Jalankan dari akar proyek:  python src/verify_reproduction.py
"""
from datetime import datetime, timezone
from pathlib import Path
import json
import platform
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / 'reports/reproducibility/referensi'
OUT = ROOT / 'reports/reproducibility/hasil_verifikasi.md'
TOLERANSI = 1e-3
PASANGAN = {  # berkas rujukan -> berkas hasil baru
    'model_metrik.csv': 'tables/model_metrik.csv',
    'model_validasi_kandidat.csv': 'tables/model_validasi_kandidat.csv',
    'model_bootstrap_uji.csv': 'tables/model_bootstrap_uji.csv',
    'model_sensitivitas.csv': 'tables/model_sensitivitas.csv',
    'model_kestabilan_seed.csv': 'tables/model_kestabilan_seed.csv',
    'model_kestabilan_lipatan.csv': 'tables/model_kestabilan_lipatan.csv',
    'eda_statistik_deskriptif.csv': 'tables/eda_statistik_deskriptif.csv',
    'eda_perbandingan_stasiun.csv': 'tables/eda_perbandingan_stasiun.csv',
    'error_per_tingkat_uji.csv': 'tables/error_per_tingkat_uji.csv',
    'model_eligibility.csv': 'reports/audit/model_eligibility.csv',
    'summary.json': 'reports/audit/summary.json',
}
ABAIKAN_JSON = {'audit_utc'}  # waktu eksekusi, wajar berbeda


def banding_csv(ref_path, new_path):
    a, b = pd.read_csv(ref_path), pd.read_csv(new_path)
    if list(a.columns) != list(b.columns) or a.shape != b.shape:
        return False, f'struktur berbeda: rujukan {a.shape}, baru {b.shape}', np.nan
    maks, catatan = 0.0, []
    for c in a.columns:
        if pd.api.types.is_numeric_dtype(a[c]) and pd.api.types.is_numeric_dtype(b[c]):
            x, y = a[c].to_numpy(float), b[c].to_numpy(float)
            both_nan = np.isnan(x) & np.isnan(y)
            d = np.where(both_nan, 0.0, np.abs(x - y))
            if np.isnan(d).any():
                catatan.append(f'{c}: pola nilai kosong berbeda')
                continue
            maks = max(maks, float(d.max()) if len(d) else 0.0)
            if (d > TOLERANSI).any():
                catatan.append(f'{c}: selisih maks {d.max():.4g}')
        elif not a[c].astype(str).equals(b[c].astype(str)):
            catatan.append(f'{c}: teks berbeda')
    return not catatan, '; '.join(catatan) or 'cocok', maks


def banding_json(ref_path, new_path):
    a = json.loads(ref_path.read_text(encoding='utf-8'))
    b = json.loads(new_path.read_text(encoding='utf-8'))
    beda = []
    for k in sorted(set(a) | set(b)):
        if k in ABAIKAN_JSON:
            continue
        va, vb = a.get(k), b.get(k)
        if isinstance(va, (int, float)) and isinstance(vb, (int, float)):
            if abs(va - vb) > TOLERANSI:
                beda.append(f'{k}: {va} vs {vb}')
        elif va != vb:
            beda.append(f'{k}: {va} vs {vb}')
    return not beda, '; '.join(beda) or 'cocok', 0.0


def versi(paket):
    try:
        return __import__(paket).__version__
    except Exception:  # noqa: BLE001
        return 'tidak terpasang'


def main():
    hasil = []
    for ref_name, new_rel in PASANGAN.items():
        ref_path, new_path = REF / ref_name, ROOT / new_rel
        if not new_path.exists():
            hasil.append((new_rel, False, 'berkas hasil tidak ditemukan', np.nan))
            continue
        fn = banding_json if ref_name.endswith('.json') else banding_csv
        ok, ket, maks = fn(ref_path, new_path)
        hasil.append((new_rel, ok, ket, maks))
    lulus = all(r[1] for r in hasil)
    waktu = datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
    baris = [
        '# Hasil verifikasi reproduksi', '',
        f'- Waktu: {waktu}',
        f'- Sistem operasi: {platform.platform()}',
        f'- Python: {platform.python_version()}',
        f"- pandas {versi('pandas')}, numpy {versi('numpy')}, scikit-learn {versi('sklearn')}, matplotlib {versi('matplotlib')}",
        f'- Toleransi selisih absolut: {TOLERANSI}',
        f"- **Status keseluruhan: {'LULUS' if lulus else 'BERBEDA (lihat tabel)'}**", '',
        '| Berkas | Status | Selisih maks | Keterangan |', '| --- | --- | --- | --- |',
    ]
    for rel, ok, ket, maks in hasil:
        smaks = '' if np.isnan(maks) else f'{maks:.2g}'
        baris.append(f"| `{rel}` | {'cocok' if ok else 'BERBEDA'} | {smaks} | {ket} |")
    OUT.write_text('\n'.join(baris) + '\n', encoding='utf-8')
    print('\n'.join(baris))
    print(f'\nDitulis ke {OUT.relative_to(ROOT)}')
    sys.exit(0 if lulus else 1)


if __name__ == '__main__':
    main()
