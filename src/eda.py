"""Exploratory Data Analysis PM2.5 Jakarta 2020-2023.

Membaca data/processed/ (hasil prepare_data.py) dan menulis:
  tables/eda_*.csv, tables/eda_ringkasan.json, figures/*.png
Pertanyaan analitik: PA1 (distribusi dan pola), PA2 (dua stasiun), PA3 (lag).
Jalankan dari akar proyek:  python src/eda.py
"""
from pathlib import Path
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / 'data/processed'
TABLES = ROOT / 'tables'
FIG = ROOT / 'figures'

SHORT = {'Jakarta Selatan - US Embassy': 'Jakarta Selatan',
         'Jakarta Pusat - US Embassy': 'Jakarta Pusat'}
COLOR = {'Jakarta Selatan': '#1f77b4', 'Jakarta Pusat': '#d62728'}
LAGS_REPORTED = (1, 2, 3, 7, 14)
MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des']
DAYS = ['Sen', 'Sel', 'Rab', 'Kam', 'Jum', 'Sab', 'Min']
plt.rcParams.update({'figure.dpi': 110, 'axes.grid': True, 'grid.alpha': .3,
                     'axes.spines.top': False, 'axes.spines.right': False})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(FIG / name, dpi=150)
    plt.close(fig)


def load():
    daily = pd.read_csv(PROC / 'pm25_daily_wib_2020_2023.csv', dtype={'site_code': str})
    daily['date'] = pd.to_datetime(daily.date_wib)
    daily['station'] = daily.station_name.map(SHORT)
    hourly = pd.read_csv(PROC / 'pm25_hourly_wib_2020_2023.csv', dtype={'site_code': str})
    hourly['ts'] = pd.to_datetime(hourly.timestamp_wib, utc=True).dt.tz_convert('Asia/Jakarta')
    hourly['station'] = hourly.station_name.map(SHORT)
    return daily, hourly


def describe(x):
    x = x.dropna()
    return pd.Series({'n_hari_target': len(x), 'rata_rata': x.mean(), 'median': x.median(),
                      'simpangan_baku': x.std(ddof=1), 'minimum': x.min(),
                      'kuartil_1': x.quantile(.25), 'kuartil_3': x.quantile(.75),
                      'persentil_95': x.quantile(.95), 'maksimum': x.max(), 'skewness': x.skew()})


# ---------------------------------------------------------------- PA1
def pa1(daily, hourly, summary):
    obs = daily.dropna(subset=['pm25_daily_ug_m3'])
    stats = obs.groupby('station').pm25_daily_ug_m3.apply(describe).unstack()
    stats.insert(1, 'n_hari_kalender', daily.groupby('station').size())
    stats.insert(2, 'cakupan_hari_pct', 100 * stats.n_hari_target / stats.n_hari_kalender)
    stats.round(2).to_csv(TABLES / 'eda_statistik_deskriptif.csv')
    summary['statistik'] = stats.round(2).to_dict('index')

    yearly = obs.groupby(['station', 'year_wib']).pm25_daily_ug_m3.apply(describe).unstack()
    yearly.round(2).to_csv(TABLES / 'eda_statistik_tahunan.csv')

    obs = obs.assign(bulan=obs.date.dt.month)
    monthly = obs.groupby(['station', 'bulan']).pm25_daily_ug_m3.agg(
        n_hari='size', rata_rata='mean', median='median', simpangan_baku='std')
    monthly.round(2).to_csv(TABLES / 'eda_pola_bulanan.csv')
    ym = obs.assign(tahun=obs.date.dt.year).groupby(['station', 'tahun', 'bulan']).pm25_daily_ug_m3.agg(
        n_hari='size', rata_rata='mean')
    ym.round(2).to_csv(TABLES / 'eda_rata_rata_bulan_tahun.csv')

    # Gambar 1: deret waktu harian, celah tetap terlihat
    fig, axes = plt.subplots(2, 1, figsize=(11, 6), sharex=True, sharey=True)
    for ax, st in zip(axes, ['Jakarta Selatan', 'Jakarta Pusat']):
        g = daily[daily.station == st].sort_values('date')
        ax.plot(g.date, g.pm25_daily_ug_m3, lw=.8, color=COLOR[st])
        missing = g[g.pm25_daily_ug_m3.isna()]
        ax.plot(missing.date, np.zeros(len(missing)), '|', color='k', ms=6, label='hari tanpa target')
        ax.set_title(st, loc='left', fontsize=10)
        ax.set_ylabel('PM2.5 harian (µg/m³)')
        ax.legend(loc='upper right', fontsize=8)
    fig.suptitle('Celah pada garis = data tidak tersedia; tanda | = hari tanpa target (kurang dari 18 jam)',
                 fontsize=9, y=.995)
    save(fig, '01_deret_waktu_harian.png')

    # Gambar 2: boxplot bulanan
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), sharey=True)
    for ax, st in zip(axes, ['Jakarta Selatan', 'Jakarta Pusat']):
        g = obs[obs.station == st]
        data = [g.loc[g.bulan == m, 'pm25_daily_ug_m3'].values for m in range(1, 13)]
        ax.boxplot(data, tick_labels=[f'{MONTHS[i]}\nn={len(v)}' for i, v in enumerate(data)],
                   showfliers=True, flierprops={'marker': '.', 'ms': 3},
                   patch_artist=True, boxprops={'facecolor': COLOR[st], 'alpha': .35})
        ax.set_title(st, fontsize=10)
        ax.tick_params(axis='x', labelsize=7)
    axes[0].set_ylabel('PM2.5 harian (µg/m³)')
    save(fig, '02_boxplot_bulanan.png')

    # Gambar 3: histogram harian
    fig, ax = plt.subplots(figsize=(7, 4))
    top = obs.pm25_daily_ug_m3.quantile(.995)
    bins = np.linspace(0, top, 40)
    for st in ['Jakarta Selatan', 'Jakarta Pusat']:
        ax.hist(obs.loc[obs.station == st, 'pm25_daily_ug_m3'], bins=bins, alpha=.5,
                color=COLOR[st], label=st)
    ax.set_xlabel('PM2.5 harian (µg/m³)')
    ax.set_ylabel('Jumlah hari')
    ax.legend()
    save(fig, '03_histogram_harian.png')

    # Gambar 4: peta warna kelengkapan bulanan
    h = hourly.assign(bulan=hourly.ts.dt.strftime('%Y-%m'))
    cov = h.groupby(['station', 'bulan']).usable_for_daily.mean().mul(100).unstack(0)
    cov.round(2).to_csv(TABLES / 'eda_kelengkapan_bulanan.csv')
    fig, ax = plt.subplots(figsize=(12, 2.6))
    im = ax.imshow(cov.T.values, aspect='auto', cmap='RdYlGn', vmin=0, vmax=100)
    ax.set_yticks(range(cov.shape[1]), cov.columns)
    years = [i for i, b in enumerate(cov.index) if b.endswith('-01')]
    ax.set_xticks(years, [cov.index[i][:4] for i in years])
    ax.grid(False)
    fig.colorbar(im, ax=ax, label='% jam tersedia', pad=.01)
    ax.set_title('Kelengkapan data per bulan', loc='left', fontsize=10)
    save(fig, '04_kelengkapan_bulanan.png')

    # Gambar 5: pola jam dan hari dalam minggu
    h = hourly.dropna(subset=['pm25_ug_m3'])
    hour = h.groupby(['station', h.ts.dt.hour.rename('jam_wib')]).pm25_ug_m3.agg(n='size', rata_rata='mean', median='median')
    hour.round(2).to_csv(TABLES / 'eda_pola_jam.csv')
    wd = obs.groupby(['station', obs.date.dt.dayofweek.rename('hari_ke_0_senin')]).pm25_daily_ug_m3.agg(
        n_hari='size', rata_rata='mean', median='median')
    wd.round(2).to_csv(TABLES / 'eda_pola_hari_dalam_minggu.csv')
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
    for st in ['Jakarta Selatan', 'Jakarta Pusat']:
        axes[0].plot(hour.loc[st].index, hour.loc[st].rata_rata, marker='o', ms=3, color=COLOR[st], label=st)
        axes[1].plot(wd.loc[st].index, wd.loc[st].rata_rata, marker='o', color=COLOR[st], label=st)
    axes[0].set_xlabel('Jam (WIB)'); axes[0].set_ylabel('Rata-rata PM2.5 (µg/m³)')
    axes[0].set_xticks(range(0, 24, 3))
    axes[1].set_xticks(range(7), DAYS); axes[1].set_xlabel('Hari dalam minggu')
    axes[0].legend(fontsize=8)
    save(fig, '05_pola_jam_dan_hari.png')

    # Hari tertinggi per stasiun (untuk ditinjau, bukan dihapus)
    peaks = (obs.sort_values('pm25_daily_ug_m3', ascending=False).groupby('station').head(10)
             [['station', 'date_wib', 'hours_usable', 'pm25_daily_ug_m3']])
    peaks.round(2).to_csv(TABLES / 'eda_hari_tertinggi.csv', index=False)


# ---------------------------------------------------------------- PA2
def pa2(daily, summary):
    wide = daily.pivot(index='date', columns='station', values='pm25_daily_ug_m3')
    both = wide.dropna()
    both = both.assign(selisih=both['Jakarta Pusat'] - both['Jakarta Selatan'])
    n_pairs = len(both)
    out = {'n_hari_berpasangan': n_pairs,
           'rata_rata_selisih_pusat_minus_selatan': both.selisih.mean(),
           'median_selisih': both.selisih.median(),
           'simpangan_baku_selisih': both.selisih.std(ddof=1),
           'rata_rata_selisih_absolut': both.selisih.abs().mean(),
           'korelasi_pearson': both['Jakarta Pusat'].corr(both['Jakarta Selatan']),
           'korelasi_spearman': both['Jakarta Pusat'].corr(both['Jakarta Selatan'], method='spearman'),
           'persen_hari_pusat_lebih_tinggi': 100 * (both.selisih > 0).mean()}
    pd.Series(out).round(3).to_csv(TABLES / 'eda_perbandingan_stasiun.csv', header=['nilai'])
    summary['perbandingan_stasiun'] = {k: round(float(v), 3) for k, v in out.items()}

    # Periode yang menonjol pada grafik selisih: tinjauan, bukan penghapusan
    review = wide.loc['2022-06-20':'2022-07-12'].copy()
    review['selisih_pusat_minus_selatan'] = review['Jakarta Pusat'] - review['Jakarta Selatan']
    review.round(2).to_csv(TABLES / 'eda_tinjauan_juni_juli_2022.csv', index_label='tanggal')

    m = both.groupby(both.index.to_period('M')).selisih.agg(
        n_hari='size', rata_rata_selisih='mean', median_selisih='median', simpangan_baku='std')
    m.index = m.index.astype(str)
    m.round(2).to_csv(TABLES / 'eda_selisih_bulanan.csv', index_label='bulan')

    fig, axes = plt.subplots(1, 2, figsize=(11, 4), gridspec_kw={'width_ratios': [1, 1.6]})
    ax = axes[0]
    ax.scatter(both['Jakarta Selatan'], both['Jakarta Pusat'], s=8, alpha=.5)
    lim = max(both[['Jakarta Selatan', 'Jakarta Pusat']].max()) * 1.05
    ax.plot([0, lim], [0, lim], 'k--', lw=1, label='garis 1:1')
    ax.set_xlabel('Jakarta Selatan (µg/m³)'); ax.set_ylabel('Jakarta Pusat (µg/m³)')
    ax.set_title(f'n = {n_pairs} hari berpasangan, r = {out["korelasi_pearson"]:.2f}', fontsize=10)
    ax.legend(fontsize=8)
    ax = axes[1]
    ax.plot(both.index, both.selisih, lw=.7, color='#444')
    ax.axhline(0, color='k', lw=.8)
    ax.set_ylabel('Pusat − Selatan (µg/m³)')
    ax.set_title('Selisih harian pada tanggal yang sama', fontsize=10)
    save(fig, '06_perbandingan_dua_stasiun.png')


# ---------------------------------------------------------------- PA3
def pa3(daily, summary):
    rows, acf = [], []
    for st in ['Jakarta Selatan', 'Jakarta Pusat']:
        s = daily[daily.station == st].set_index('date').pm25_daily_ug_m3.sort_index()
        s = s.reindex(pd.date_range('2020-01-01', '2023-12-31', freq='D'))  # kalender lengkap
        train_mask = s.index <= '2021-12-31'
        for lag in range(1, 31):
            y, x = s[train_mask], s.shift(lag)[train_mask]
            ok = y.notna() & x.notna()
            r = y[ok].corr(x[ok]) if ok.sum() > 2 else np.nan
            rho = y[ok].corr(x[ok], method='spearman') if ok.sum() > 2 else np.nan
            acf.append({'station': st, 'lag_hari': lag, 'n_pasangan': int(ok.sum()),
                        'pearson': r, 'spearman': rho})
        # rata-rata 7 hari sebelumnya
        m7 = s.shift(1).rolling(7, min_periods=7).mean()
        ok = s[train_mask].notna() & m7[train_mask].notna()
        acf.append({'station': st, 'lag_hari': 'rata2_7_hari', 'n_pasangan': int(ok.sum()),
                    'pearson': s[train_mask][ok].corr(m7[train_mask][ok]),
                    'spearman': s[train_mask][ok].corr(m7[train_mask][ok], method='spearman')})
    acf = pd.DataFrame(acf)
    acf.round(4).to_csv(TABLES / 'eda_korelasi_lag_latih_semua.csv', index=False)
    rep = acf[acf.lag_hari.isin(list(LAGS_REPORTED) + ['rata2_7_hari'])]
    rep.round(4).to_csv(TABLES / 'eda_korelasi_lag_latih.csv', index=False)
    summary['korelasi_lag_latih'] = rep.round(3).to_dict('records')

    fig, ax = plt.subplots(figsize=(8, 4))
    num = acf[acf.lag_hari != 'rata2_7_hari'].copy()
    num['lag_hari'] = num.lag_hari.astype(int)
    for st in ['Jakarta Selatan', 'Jakarta Pusat']:
        g = num[num.station == st]
        ax.plot(g.lag_hari, g.pearson, marker='o', ms=3, color=COLOR[st], label=st)
    for lag in LAGS_REPORTED:
        ax.axvline(lag, color='grey', lw=.5, ls=':')
    ax.set_xlabel('Lag (hari kalender)'); ax.set_ylabel('Korelasi Pearson (data latih 2020–2021)')
    ax.legend()
    save(fig, '07_korelasi_lag.png')


def main():
    TABLES.mkdir(exist_ok=True)
    FIG.mkdir(exist_ok=True)
    daily, hourly = load()
    summary = {}
    pa1(daily, hourly, summary)
    pa2(daily, summary)
    pa3(daily, summary)
    (TABLES / 'eda_ringkasan.json').write_text(
        json.dumps(summary, indent=2, ensure_ascii=False, default=float) + '\n', encoding='utf-8')
    print(json.dumps(summary, indent=2, ensure_ascii=False, default=float))
    print('\nTabel di tables/eda_*.csv, gambar di figures/')


if __name__ == '__main__':
    main()
