"""Profiling data mentah: skema, null, duplikasi, outlier, distribusi,
inkonsistensi, dan label. Data di data/raw/ hanya dibaca, tidak pernah diubah.

Keluaran: tables/profil_*.csv dan tables/profil_ringkasan.json
Jalankan dari akar proyek:  python src/profile_data.py
"""
from pathlib import Path
import hashlib
import json
import re

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data/raw'
TABLES = ROOT / 'tables'

EXPECTED_COLUMNS = ['Timestamp(UTC)', 'LONGITUDE(deg)', 'LATITUDE(deg)',
                    'STATION(-)', 'pm25(ug/m3)', 'SITE_NAME']
STATIONS = {'360JK1010001': 'Jakarta Selatan - US Embassy',
            '360JK1010002': 'Jakarta Pusat - US Embassy'}
# Koordinat acuan dari Tabel 1 laporan DLH DKI Jakarta 2023 (lihat prepare_data.py)
REFERENCE_COORDS = {'360JK1010001': (106.793287, -6.236677),
                    '360JK1010002': (106.834489, -6.182458)}
PHYSICAL_CAP = 500.0      # batas atas kasar konsentrasi per jam (ug/m3) untuk penanda
JUMP_THRESHOLD = 100.0    # lonjakan antarjam (ug/m3) yang ditandai untuk ditinjau
STUCK_RUN = 6             # nilai identik berturut-turut (jam) yang ditandai untuk ditinjau


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_raw():
    manifest = json.loads((ROOT / 'metadata/download_manifest.json').read_text(encoding='utf-8'))
    frames, schema_rows = [], []
    for entry in manifest:
        path = RAW / entry['filename']
        if not path.exists():
            raise FileNotFoundError(f'{path} belum ada. Jalankan python src/download_data.py')
        digest = sha256(path)
        header = path.read_text(encoding='utf-8').splitlines()[0].split('\t')
        df = pd.read_csv(path, sep='\t', dtype=str)
        raw_columns = list(df.columns)
        df.columns = df.columns.str.strip()
        df = df.apply(lambda c: c.str.strip())  # nilai mentah berisi spasi pengisi
        df['source_file'] = path.name
        df['year_file'] = entry['year_wib']
        frames.append(df)
        schema_rows.append({
            'file': path.name,
            'rows_found': len(df),
            'rows_manifest': entry['rows'],
            'rows_match': len(df) == entry['rows'],
            'sha256_match': digest == entry['sha256'],
            'n_columns': len(raw_columns),
            'columns_match_expected': list(df.columns[:6]) == EXPECTED_COLUMNS,
            'columns_have_padding_spaces': any(c != c.strip() for c in header),
            'columns_found': ' | '.join(c.strip() for c in header),
        })
    data = pd.concat(frames, ignore_index=True)
    schema = pd.DataFrame(schema_rows)
    schema['same_header_as_first_file'] = schema.columns_found.eq(schema.columns_found.iloc[0])
    return data, schema


def parse(data):
    d = data.copy()
    d['site_code'] = d['SITE_NAME'].str.strip().str.split(';').str[0]
    d['parameter_code'] = d['SITE_NAME'].str.split(';').str[1]
    d['qc_code'] = pd.to_numeric(d['SITE_NAME'].str.extract(r'qc:(\d+)')[0])
    d['pm25'] = pd.to_numeric(d['pm25(ug/m3)'], errors='coerce')
    d['lon'] = pd.to_numeric(d['LONGITUDE(deg)'], errors='coerce')
    d['lat'] = pd.to_numeric(d['LATITUDE(deg)'], errors='coerce')
    d['ts_utc'] = pd.to_datetime(d['Timestamp(UTC)'], utc=True, errors='coerce')
    d['ts_wib'] = d['ts_utc'].dt.tz_convert('Asia/Jakarta')
    d['station_name'] = d['site_code'].map(STATIONS)
    return d


def profile_nulls(raw, d):
    rows = []
    for (file), g in raw.groupby('source_file'):
        for col in EXPECTED_COLUMNS:
            s = g[col]
            blank = s.isna() | s.astype(str).str.strip().eq('')
            rows.append({'file': file, 'column': col, 'rows': len(g),
                         'null_or_blank': int(blank.sum()),
                         'pct': round(100 * blank.mean(), 4)})
    bad_numeric = {'pm25(ug/m3)': int(d.pm25.isna().sum()),
                   'LONGITUDE(deg)': int(d.lon.isna().sum()),
                   'LATITUDE(deg)': int(d.lat.isna().sum()),
                   'Timestamp(UTC)': int(d.ts_utc.isna().sum())}
    return pd.DataFrame(rows), bad_numeric


def profile_duplicates(d):
    key = ['site_code', 'ts_utc']
    dup_key = d.duplicated(key, keep=False)
    full_cols = EXPECTED_COLUMNS
    dup_full = d.duplicated(full_cols, keep=False)
    cross_file = d[dup_key].groupby(key).source_file.nunique().gt(1).sum() if dup_key.any() else 0
    out = pd.DataFrame([
        {'check': 'duplikat kunci (site_code, timestamp_utc)', 'rows': int(dup_key.sum())},
        {'check': 'duplikat seluruh kolom', 'rows': int(dup_full.sum())},
        {'check': 'kunci duplikat lintas berkas tahunan', 'rows': int(cross_file)},
    ])
    if dup_key.any():
        d.loc[dup_key].to_csv(TABLES / 'profil_duplikat_detail.csv', index=False)
    return out


def profile_consistency(d):
    rows = []
    for code, g in d.groupby('site_code'):
        lon0, lat0 = REFERENCE_COORDS.get(code, (np.nan, np.nan))
        rows.append({
            'site_code': code,
            'station_name': STATIONS.get(code, 'TIDAK DIKENAL'),
            'rows': len(g),
            'unique_station_id': g['STATION(-)'].nunique(),
            'station_ids': ','.join(sorted(g['STATION(-)'].unique())),
            'unique_lon': g.lon.nunique(), 'unique_lat': g.lat.nunique(),
            'max_abs_dev_lon_vs_dlh': float((g.lon - lon0).abs().max()),
            'max_abs_dev_lat_vs_dlh': float((g.lat - lat0).abs().max()),
            'parameter_codes': ','.join(sorted(g.parameter_code.dropna().unique())),
            'qc_codes': ','.join(str(int(x)) for x in sorted(g.qc_code.dropna().unique())),
            'qc_missing_rows': int(g.qc_code.isna().sum()),
            'timestamp_not_on_the_hour': int(((g.ts_utc.dt.minute != 0) | (g.ts_utc.dt.second != 0)).sum()),
            'earliest_wib': g.ts_wib.min().isoformat(),
            'latest_wib': g.ts_wib.max().isoformat(),
        })
    out = pd.DataFrame(rows)
    window_lo = pd.Timestamp('2020-01-01', tz='Asia/Jakarta')
    window_hi = pd.Timestamp('2024-01-01', tz='Asia/Jakarta')
    extra = {
        'rows_outside_2020_2023_wib': int(((d.ts_wib < window_lo) | (d.ts_wib >= window_hi)).sum()),
        'unknown_site_codes': sorted(set(d.site_code.dropna()) - set(STATIONS)),
        'siteName_without_qc_token': int(d.qc_code.isna().sum()),
        'siteName_pattern_variants': int(
            d['SITE_NAME'].str.replace(r'\d', '9', regex=True).nunique()),
        'timestamp_string_patterns': sorted(
            d['Timestamp(UTC)'].str.replace(r'\d', '9', regex=True).unique())[:5],
    }
    # kesesuaian pasangan kode situs - ID RSIG
    pairs = d.groupby(['site_code', 'STATION(-)']).size().reset_index(name='rows')
    return out, extra, pairs


def run_lengths(values):
    """Panjang run nilai identik berturut-turut (nilai, panjang)."""
    v = values.to_numpy()
    if len(v) == 0:
        return []
    change = np.r_[True, v[1:] != v[:-1]]
    idx = np.flatnonzero(change)
    lengths = np.diff(np.r_[idx, len(v)])
    return list(zip(v[idx], lengths))


def profile_outliers(d):
    rows, flagged = [], []
    for code, g in d.dropna(subset=['pm25']).groupby('site_code'):
        g = g.sort_values('ts_utc')
        x = g.pm25
        q1, q3 = x.quantile(.25), x.quantile(.75)
        iqr = q3 - q1
        hi = q3 + 1.5 * iqr
        hi3 = q3 + 3 * iqr
        z = (x - x.mean()) / x.std(ddof=1)
        diff = g.ts_utc.diff().dt.total_seconds().div(3600)
        jump = (x.diff().abs() > JUMP_THRESHOLD) & diff.eq(1)
        runs = [(v, n) for v, n in run_lengths(x) if n >= STUCK_RUN]
        rows.append({
            'site_code': code, 'station_name': STATIONS.get(code, code), 'n': len(x),
            'mean': x.mean(), 'std': x.std(ddof=1), 'q1': q1, 'q3': q3,
            'iqr_upper_fence_1.5': hi, 'n_above_fence_1.5': int((x > hi).sum()),
            'iqr_upper_fence_3.0': hi3, 'n_above_fence_3.0': int((x > hi3).sum()),
            'n_abs_z_gt_3': int((z.abs() > 3).sum()),
            'n_zero': int((x == 0).sum()), 'n_negative': int((x < 0).sum()),
            f'n_above_{int(PHYSICAL_CAP)}': int((x > PHYSICAL_CAP).sum()),
            'max': x.max(),
            f'n_hourly_jump_gt_{int(JUMP_THRESHOLD)}': int(jump.sum()),
            f'n_runs_identical_ge_{STUCK_RUN}h': len(runs),
            'longest_identical_run_h': max([n for _, n in runs], default=0),
        })
        top = g.loc[x > hi3, ['station_name', 'ts_wib', 'pm25']].nlargest(20, 'pm25')
        flagged.append(top)
    out = pd.DataFrame(rows)
    flagged = pd.concat(flagged) if flagged else pd.DataFrame()
    return out, flagged


def profile_distribution(d):
    rows = []
    groups = [('Semua stasiun', d)] + [(STATIONS.get(c, c), g) for c, g in d.groupby('site_code')]
    for name, g in groups:
        x = g.pm25.dropna()
        q = x.quantile([.01, .05, .25, .5, .75, .95, .99])
        rows.append({'kelompok': name, 'n': len(x), 'mean': x.mean(), 'std': x.std(ddof=1),
                     'min': x.min(), 'p01': q[.01], 'p05': q[.05], 'q1': q[.25], 'median': q[.5],
                     'q3': q[.75], 'p95': q[.95], 'p99': q[.99], 'max': x.max(),
                     'skewness': x.skew(), 'excess_kurtosis': x.kurt()})
    bins = [0, 12, 35.5, 55.5, 150.5, 250.5, np.inf]
    labels = ['0-12', '12.1-35.4', '35.5-55.4', '55.5-150.4', '150.5-250.4', '>=250.5']
    cat = pd.cut(d.pm25, bins=bins, labels=labels, right=False)
    hist = d.assign(kelas=cat).groupby(['station_name', 'kelas'], observed=False).size().reset_index(name='jam')
    hist['pct'] = 100 * hist.jam / hist.groupby('station_name').jam.transform('sum')
    return pd.DataFrame(rows), hist


def main():
    TABLES.mkdir(exist_ok=True)
    raw, schema = load_raw()
    d = parse(raw)

    schema.to_csv(TABLES / 'profil_skema.csv', index=False)
    nulls, bad_numeric = profile_nulls(raw, d)
    nulls.to_csv(TABLES / 'profil_null.csv', index=False)
    dups = profile_duplicates(d)
    dups.to_csv(TABLES / 'profil_duplikasi.csv', index=False)
    cons, extra, pairs = profile_consistency(d)
    cons.to_csv(TABLES / 'profil_konsistensi_stasiun.csv', index=False)
    pairs.to_csv(TABLES / 'profil_pasangan_kode_id.csv', index=False)
    outl, flagged = profile_outliers(d)
    outl.to_csv(TABLES / 'profil_outlier.csv', index=False)
    flagged.to_csv(TABLES / 'profil_outlier_tertinggi.csv', index=False)
    dist, hist = profile_distribution(d)
    dist.to_csv(TABLES / 'profil_distribusi.csv', index=False)
    hist.to_csv(TABLES / 'profil_kelas_konsentrasi.csv', index=False)

    summary = {
        'rows_total': int(len(d)),
        'files': schema[['file', 'rows_found', 'rows_match', 'sha256_match',
                         'columns_match_expected', 'same_header_as_first_file']].to_dict('records'),
        'schema_identical_across_files': bool(schema.same_header_as_first_file.all()
                                              and schema.columns_match_expected.all()),
        'unparseable_values': bad_numeric,
        'duplicates': dups.set_index('check').rows.to_dict(),
        'consistency_extra': extra,
        'labels_in_data': sorted(d.site_code.dropna().unique()),
    }
    (TABLES / 'profil_ringkasan.json').write_text(
        json.dumps(summary, indent=2, ensure_ascii=False, default=str) + '\n', encoding='utf-8')
    print(json.dumps(summary, indent=2, ensure_ascii=False, default=str))
    print('\nTabel profiling ditulis ke tables/profil_*.csv')


if __name__ == '__main__':
    main()
