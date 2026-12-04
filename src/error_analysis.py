"""Tugas 3: analisis galat, residual, dan visualisasi hasil.

Membaca prediksi tingkat baris yang disimpan lokal oleh run_experiment.py
(data/processed/predictions/, tidak di-commit) dan menulis ringkasan agregat
ke tables/ serta gambar ke figures/.
Jalankan dari akar proyek:  python src/error_analysis.py
"""
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from model_utils import PROC, TABLES, FIG, TARGET

FIG.mkdir(exist_ok=True)
plt.rcParams.update({'figure.dpi': 110, 'axes.grid': True, 'grid.alpha': .3,
                     'axes.spines.top': False, 'axes.spines.right': False})
MODELS = ['persistence', 'mean_train', 'linear', 'rf']
LABEL = {'persistence': 'Persistensi', 'mean_train': 'Rata-rata latih', 'linear': 'Regresi linear', 'rf': 'Random Forest'}
COL = {'persistence': '#7f7f7f', 'mean_train': '#bcbd22', 'linear': '#1f77b4', 'rf': '#d62728'}
MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des']


def save(fig, name):
    fig.tight_layout(); fig.savefig(FIG / name, dpi=150); plt.close(fig)


def main():
    cfg = json.loads((TABLES / 'model_konfigurasi.json').read_text(encoding='utf-8'))
    sel = cfg['model_terpilih_keseluruhan']
    sel = 'linear' if sel == 'linear' else 'rf'
    tp = pd.read_csv(PROC / 'predictions/prediksi_uji_2023.csv', parse_dates=['date'])
    for m in MODELS:
        tp['err_' + m] = tp[m] - tp[TARGET]
    tp['bulan'] = tp.date.dt.month

    # ---- galat per bulan dan stasiun
    rows = []
    for (st, b), g in tp.groupby(['station', 'bulan']):
        r = {'stasiun': st, 'bulan': b, 'n_hari': len(g)}
        for m in ['persistence', 'linear', 'rf']:
            r['MAE_' + m] = g['err_' + m].abs().mean()
        rows.append(r)
    pm = pd.DataFrame(rows)
    pm.round(3).to_csv(TABLES / 'error_per_bulan_uji.csv', index=False)

    # ---- galat menurut tingkat konsentrasi teramati
    bins = [0, 20, 35, 50, np.inf]; labs = ['< 20', '20-35', '35-50', '> 50']
    tp['tingkat'] = pd.cut(tp[TARGET], bins=bins, labels=labs, right=False)
    lv = []
    for t, g in tp.groupby('tingkat', observed=True):
        r = {'tingkat_teramati_ug_m3': t, 'n': len(g)}
        for m in ['persistence', 'linear', 'rf']:
            r['MAE_' + m] = g['err_' + m].abs().mean(); r['bias_' + m] = g['err_' + m].mean()
        lv.append(r)
    pd.DataFrame(lv).round(3).to_csv(TABLES / 'error_per_tingkat_uji.csv', index=False)

    # ---- ringkasan residual (prediksi - teramati)
    rs = []
    for m in ['persistence', 'linear', 'rf']:
        for st in ['Jakarta Pusat', 'Jakarta Selatan', 'Gabungan']:
            g = tp if st == 'Gabungan' else tp[tp.station == st]
            e = g['err_' + m]
            ac = []
            for _, s in g.sort_values('date').groupby('station'):
                s = s.set_index('date')['err_' + m]
                prev = s.copy(); prev.index = prev.index + pd.Timedelta(days=1)
                j = pd.concat([s, prev], axis=1, join='inner').dropna()
                ac.append(j.iloc[:, 0].corr(j.iloc[:, 1]))
            rs.append({'model': m, 'kelompok': st, 'n': len(e), 'rata_rata_galat': e.mean(), 'simpangan_baku': e.std(ddof=1),
                       'persentil_5': e.quantile(.05), 'median': e.median(), 'persentil_95': e.quantile(.95),
                       'galat_absolut_maks': e.abs().max(), 'skewness': e.skew(),
                       'autokorelasi_galat_lag1_hari': float(np.nanmean(ac))})
    pd.DataFrame(rs).round(3).to_csv(TABLES / 'error_residual_uji.csv', index=False)

    # ---- hari dengan galat absolut terbesar (model terpilih)
    top = tp.assign(galat=tp['err_' + sel], galat_abs=tp['err_' + sel].abs()).nlargest(10, 'galat_abs')
    top = top[['station', 'date', 'galat', 'galat_abs']].rename(columns={'station': 'stasiun', 'date': 'tanggal'})
    top[['galat', 'galat_abs']] = top[['galat', 'galat_abs']].round(2)
    top.to_csv(TABLES / 'error_hari_terbesar_uji.csv', index=False)

    # ---- Gambar 8: observasi vs prediksi
    fig, axes = plt.subplots(2, 1, figsize=(11, 6.2), sharex=True, sharey=True)
    for ax, st in zip(axes, ['Jakarta Selatan', 'Jakarta Pusat']):
        g = tp[tp.station == st].sort_values('date')
        full = pd.date_range('2023-01-01', '2023-12-31')
        g = g.set_index('date').reindex(full)
        ax.plot(g.index, g[TARGET], color='k', lw=1, label='Teramati')
        ax.plot(g.index, g['persistence'], color=COL['persistence'], lw=.7, alpha=.8, label='Persistensi')
        ax.plot(g.index, g[sel], color=COL[sel], lw=.9, label=LABEL[sel])
        ax.set_title(st, loc='left', fontsize=10); ax.set_ylabel('PM2.5 harian (µg/m³)')
    axes[0].legend(ncol=3, fontsize=8, loc='upper left')
    save(fig, '08_teramati_vs_prediksi_uji.png')

    # ---- Gambar 9: diagnostik residual model terpilih
    fig, axes = plt.subplots(1, 3, figsize=(13, 4))
    e = tp['err_' + sel]
    axes[0].hist(e, bins=30, color=COL[sel], alpha=.7); axes[0].axvline(0, color='k', lw=1)
    axes[0].set_xlabel('Galat (prediksi − teramati, µg/m³)'); axes[0].set_ylabel('Jumlah hari')
    for st, c in [('Jakarta Selatan', '#1f77b4'), ('Jakarta Pusat', '#d62728')]:
        g = tp[tp.station == st]
        axes[1].scatter(g[sel], g['err_' + sel], s=7, alpha=.5, color=c, label=st)
        axes[2].scatter(g[TARGET], g[sel], s=7, alpha=.5, color=c, label=st)
    axes[1].axhline(0, color='k', lw=1); axes[1].set_xlabel('Prediksi (µg/m³)'); axes[1].set_ylabel('Galat (µg/m³)')
    lim = [0, tp[[TARGET, sel]].max().max() * 1.05]
    axes[2].plot(lim, lim, 'k--', lw=1); axes[2].set_xlabel('Teramati (µg/m³)'); axes[2].set_ylabel('Prediksi (µg/m³)')
    axes[1].legend(fontsize=8)
    save(fig, '09_diagnostik_residual_uji.png')

    # ---- Gambar 10: MAE per bulan
    fig, axes = plt.subplots(1, 2, figsize=(12, 4), sharey=True)
    for ax, st in zip(axes, ['Jakarta Selatan', 'Jakarta Pusat']):
        g = pm[pm.stasiun == st].set_index('bulan').reindex(range(1, 13))
        x = np.arange(12); w = .27
        for k, m in enumerate(['persistence', 'linear', 'rf']):
            ax.bar(x + (k - 1) * w, g['MAE_' + m], w, color=COL[m], label=LABEL[m])
        ax.set_xticks(x, [f'{MONTHS[i]}\nn={0 if pd.isna(g.n_hari.iloc[i]) else int(g.n_hari.iloc[i])}' for i in range(12)], fontsize=7)
        ax.set_title(st, fontsize=10)
    axes[0].set_ylabel('MAE (µg/m³)'); axes[0].legend(fontsize=8)
    save(fig, '10_mae_per_bulan_uji.png')

    # ---- Gambar 11: kestabilan lintas tahun
    fl = pd.read_csv(TABLES / 'model_kestabilan_lipatan.csv')
    fig, ax = plt.subplots(figsize=(7, 4))
    for m in ['persistence', 'linear', 'rf']:
        g = fl[fl.model == m]
        ax.plot(g.tahun_target, g.skor_utama_mae, marker='o', color=COL[m], label=LABEL[m])
    ax.set_xticks([2021, 2022, 2023]); ax.set_ylabel('Skor utama: rata-rata MAE dua stasiun (µg/m³)')
    ax.set_xlabel('Tahun target (latih = semua tahun sebelumnya)'); ax.legend(fontsize=8)
    save(fig, '11_kestabilan_lintas_tahun.png')

    # ---- Gambar 12: kepentingan fitur permutasi
    imp = pd.read_csv(TABLES / 'model_pentingnya_fitur.csv').sort_values('kenaikan_MAE_rata2')
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.barh(imp.fitur, imp.kenaikan_MAE_rata2, xerr=imp.simpangan_baku, color=COL[sel], alpha=.8)
    ax.axvline(0, color='k', lw=.8); ax.set_xlabel('Kenaikan MAE saat fitur diacak (µg/m³), data validasi')
    save(fig, '12_kepentingan_fitur_permutasi.png')
    print(pd.read_csv(TABLES / 'error_per_tingkat_uji.csv').to_string(index=False))
    print(pd.read_csv(TABLES / 'error_residual_uji.csv').to_string(index=False))
    print(pd.read_csv(TABLES / 'error_hari_terbesar_uji.csv').to_string(index=False))


if __name__ == '__main__':
    main()
