"""Tugas 3: baseline, regresi linear, Random Forest, seleksi di validasi, uji akhir.

Aturan (sesuai proposal Tugas 1):
  * latih 2020-2021, validasi 2022, uji akhir 2023 (berdasarkan tahun hari target);
  * kandidat dipilih dari MAE validasi rata-rata dua stasiun (bobot sama);
    bila sama hingga tiga desimal, dipilih model yang lebih sederhana;
  * model terpilih dilatih ulang pada 2020-2022 dan diuji pada 2023 tanpa
    memilih ulang parameter berdasarkan hasil uji.
Keluaran tabel ke tables/, prediksi tingkat baris ke data/processed/ (tidak di-commit).
Jalankan dari akar proyek:  python src/run_experiment.py
"""
import json
import platform
import numpy as np
import pandas as pd
import sklearn
from sklearn.inspection import permutation_importance

from model_utils import (FEATURES, CONTINUOUS, TARGET, RF_GRID, SEED, TABLES, PROC, load_features,
                         make_linear, make_rf, complexity_key, metrics, score_table, mean_baseline)

TABLES.mkdir(exist_ok=True)


def fit_predict(kind, params, tr, ev, seed=SEED):
    if kind == 'linear':
        m = make_linear()
    else:
        m = make_rf(params, seed)
    m.fit(tr[FEATURES], tr[TARGET])
    return m, m.predict(ev[FEATURES])


def evaluate_all(tr_rows, tr_all, ev, rf_params, seed=SEED):
    """Empat model pada baris evaluasi yang sama. Mengembalikan df prediksi."""
    out = ev[['site_code', 'station', 'date', TARGET]].copy()
    out['persistence'] = ev['lag_1'].to_numpy()
    out['mean_train'] = mean_baseline(tr_all, ev)
    out['linear'] = fit_predict('linear', None, tr_rows, ev)[1]
    out['rf'] = fit_predict('rf', rf_params, tr_rows, ev, seed)[1]
    return out


MODELS = ['persistence', 'mean_train', 'linear', 'rf']


def long_metrics(pred, label):
    rows = []
    for m in MODELS:
        t, primary = score_table(pred, m)
        for st, v in t.items():
            rows.append({'tahap': label, 'model': m, 'kelompok': st, **v, 'skor_utama_mae_2stasiun': primary})
    return pd.DataFrame(rows)


def main():
    df = load_features()
    elig = df[df.eligible].copy()
    train = elig[elig.split == 'train']
    val = elig[elig.split == 'validation']
    test = elig[elig.split == 'test']
    print('n latih / validasi / uji:', len(train), len(val), len(test))

    # ---- 1. seleksi kandidat di validasi (model dilatih hanya pada 2020-2021)
    cand = [('linear', {})] + [('rf', p) for p in RF_GRID]
    rows, val_preds = [], {}
    for i, (kind, p) in enumerate(cand):
        _, yhat = fit_predict(kind, p, train, val)
        v = val.assign(pred=yhat)
        t, primary = score_table(v, 'pred')
        name = 'linear' if kind == 'linear' else f'rf_{p["n_estimators"]}_{p["max_depth"]}_{p["min_samples_leaf"]}'
        val_preds[name] = yhat
        rows.append({'kandidat': name, 'jenis': kind, 'n_estimators': p.get('n_estimators'),
                     'max_depth': p.get('max_depth'), 'min_samples_leaf': p.get('min_samples_leaf'),
                     'MAE_val_Pusat': t['Jakarta Pusat']['MAE'], 'MAE_val_Selatan': t['Jakarta Selatan']['MAE'],
                     'skor_utama_val': primary, 'RMSE_val_gabungan': t['Gabungan']['RMSE'],
                     'R2_val_gabungan': t['Gabungan']['R2']})
    grid = pd.DataFrame(rows)
    grid['mae_bulat3'] = grid.skor_utama_val.round(3)
    grid['kunci_kesederhanaan'] = [complexity_key(r.jenis, {'max_depth': r.max_depth, 'min_samples_leaf': r.min_samples_leaf,
                                                            'n_estimators': r.n_estimators} if r.jenis == 'rf' else None)
                                   for r in grid.itertuples()]
    grid['peringkat'] = grid.sort_values(['mae_bulat3', 'kunci_kesederhanaan']).reset_index().reset_index() \
        .set_index('index')['level_0'].add(1)
    grid = grid.sort_values('peringkat')
    best_rf = grid[grid.jenis == 'rf'].iloc[0]
    best_rf_params = {'n_estimators': int(best_rf.n_estimators),
                      'max_depth': None if pd.isna(best_rf.max_depth) else int(best_rf.max_depth),
                      'min_samples_leaf': int(best_rf.min_samples_leaf)}
    selected = grid.iloc[0]
    selected_kind = selected.jenis
    grid.drop(columns=['kunci_kesederhanaan']).round(4).to_csv(TABLES / 'model_validasi_kandidat.csv', index=False)
    print('RF terbaik di validasi:', best_rf_params, '| terpilih keseluruhan:', selected.kandidat)

    # ---- 2. metrik validasi (latih 2020-2021) untuk semua model
    vp = evaluate_all(train, df[(df.split == 'train')], val, best_rf_params)
    vm = long_metrics(vp, 'validasi 2022 (latih 2020-2021)')

    # ---- 3. latih ulang 2020-2022 dan uji akhir 2023
    tr2 = elig[elig.split.isin(['train', 'validation'])]
    tr2_all = df[df.split.isin(['train', 'validation'])]
    tp = evaluate_all(tr2, tr2_all, test, best_rf_params)
    tm = long_metrics(tp, 'uji 2023 (latih 2020-2022)')
    allm = pd.concat([vm, tm], ignore_index=True)
    base = allm[(allm.model == 'persistence')].set_index(['tahap', 'kelompok']).MAE
    allm['penurunan_MAE_vs_persistensi_pct'] = [
        np.nan if r.model == 'persistence' else 100 * (base[(r.tahap, r.kelompok)] - r.MAE) / base[(r.tahap, r.kelompok)]
        for r in allm.itertuples()]
    allm['dipilih_di_validasi'] = [(r.model == 'linear' and selected_kind == 'linear') or (r.model == 'rf' and selected_kind == 'rf')
                                   for r in allm.itertuples()]
    allm.round(4).to_csv(TABLES / 'model_metrik.csv', index=False)

    # prediksi tingkat baris: disimpan lokal (data observasi turunan tidak di-commit)
    out_dir = PROC / 'predictions'
    out_dir.mkdir(exist_ok=True)
    vp.to_csv(out_dir / 'prediksi_validasi_2022.csv', index=False)
    tp.to_csv(out_dir / 'prediksi_uji_2023.csv', index=False)

    # ---- 4. kestabilan: lipatan jendela meluas per tahun target
    fold_rows = []
    for yr in (2021, 2022, 2023):
        tr = elig[elig.year_wib < yr]
        ev = elig[elig.year_wib == yr]
        if len(tr) == 0 or len(ev) == 0:
            continue
        p = evaluate_all(tr, df[df.year_wib < yr], ev, best_rf_params)
        for m in MODELS:
            t, primary = score_table(p, m)
            fold_rows.append({'tahun_target': yr, 'n_latih': len(tr), 'n_evaluasi': len(ev), 'model': m,
                              'MAE_Pusat': t['Jakarta Pusat']['MAE'], 'MAE_Selatan': t['Jakarta Selatan']['MAE'],
                              'skor_utama_mae': primary, 'RMSE_gabungan': t['Gabungan']['RMSE']})
    pd.DataFrame(fold_rows).round(4).to_csv(TABLES / 'model_kestabilan_lipatan.csv', index=False)

    # ---- 5. kestabilan terhadap seed Random Forest
    seed_rows = []
    for s in (0, 1, 2, 3, 4, 42):
        _, yv = fit_predict('rf', best_rf_params, train, val, s)
        _, yt = fit_predict('rf', best_rf_params, tr2, test, s)
        seed_rows.append({'seed': s, 'skor_utama_val': score_table(val.assign(p=yv), 'p')[1],
                          'skor_utama_uji': score_table(test.assign(p=yt), 'p')[1]})
    pd.DataFrame(seed_rows).round(4).to_csv(TABLES / 'model_kestabilan_seed.csv', index=False)

    # ---- 6. bootstrap blok (7 hari kalender, tanggal dibagi kedua stasiun) pada uji 2023
    rng = np.random.default_rng(SEED)
    dates = np.array(sorted(test.date.unique()))
    by_date = {d: np.flatnonzero((tp.date == d).to_numpy()) for d in dates}
    ae = {m: (tp[m] - tp[TARGET]).abs().to_numpy() for m in MODELS}
    st = tp.station.to_numpy()
    B, L = 2000, 7
    nb = int(np.ceil(len(dates) / L))
    boot = {m: [] for m in MODELS if m != 'persistence'}
    boot_abs = {m: [] for m in MODELS}
    for _ in range(B):
        starts = rng.integers(0, len(dates) - L + 1, nb)
        idx = np.concatenate([by_date[d] for s0 in starts for d in dates[s0:s0 + L]])
        def prim(m):
            a = ae[m][idx]; s = st[idx]
            return np.mean([a[s == 'Jakarta Pusat'].mean(), a[s == 'Jakarta Selatan'].mean()])
        pp = prim('persistence')
        for m in MODELS:
            v = prim(m)
            boot_abs[m].append(v)
            if m != 'persistence':
                boot[m].append(v - pp)
    brow = []
    for m in MODELS:
        a = np.array(boot_abs[m]); 
        row = {'model': m, 'skor_utama_MAE_uji': float(np.mean([ae[m][st == s].mean() for s in ('Jakarta Pusat', 'Jakarta Selatan')])),
               'CI95_bawah': np.percentile(a, 2.5), 'CI95_atas': np.percentile(a, 97.5)}
        if m != 'persistence':
            d = np.array(boot[m])
            row.update({'selisih_vs_persistensi_rata2': float(d.mean()), 'selisih_CI95_bawah': np.percentile(d, 2.5),
                        'selisih_CI95_atas': np.percentile(d, 97.5), 'proporsi_bootstrap_lebih_baik_dari_persistensi': float((d < 0).mean())})
        brow.append(row)
    pd.DataFrame(brow).round(4).to_csv(TABLES / 'model_bootstrap_uji.csv', index=False)

    # ---- 7. sensitivitas terhadap dua periode yang ditandai pada EDA
    sens = []
    def run_case(label, tr_mask_fn, val_drop=None):
        tr_a = train[tr_mask_fn(train)]
        val_a = val if val_drop is None else val[val_drop(val)]
        pv = evaluate_all(tr_a, df[(df.split == 'train')].pipe(lambda d: d[tr_mask_fn(d)]), val_a, best_rf_params)
        tr_b = tr2[tr_mask_fn(tr2)]
        pt = evaluate_all(tr_b, tr2_all[tr_mask_fn(tr2_all)], test, best_rf_params)
        for m in MODELS:
            sens.append({'skenario': label, 'model': m, 'n_latih_uji': len(tr_b), 'n_validasi': len(val_a),
                         'skor_utama_val': score_table(pv, m)[1], 'skor_utama_uji': score_table(pt, m)[1]})
    anomaly = lambda d: ~((d.station_central == 1) & (d.date >= '2022-07-01') & (d.date <= '2022-07-26'))
    first_half_2020 = lambda d: ~((d.date >= '2020-01-01') & (d.date <= '2020-06-30'))
    run_case('Semua data (rujukan)', lambda d: np.ones(len(d), bool))
    run_case('Tanpa Pusat 1-26 Juli 2022 (anomali + efek lag)', anomaly, val_drop=anomaly)
    run_case('Tanpa Januari-Juni 2020 pada latih', first_half_2020)
    pd.DataFrame(sens).round(4).to_csv(TABLES / 'model_sensitivitas.csv', index=False)

    # ---- 8. kepentingan fitur (deskriptif, bukan sebab-akibat): permutasi pada validasi
    m_val, _ = fit_predict(selected_kind if selected_kind == 'linear' else 'rf', best_rf_params, train, val)
    pi = permutation_importance(m_val, val[FEATURES], val[TARGET], scoring='neg_mean_absolute_error',
                                n_repeats=30, random_state=SEED)
    imp = pd.DataFrame({'fitur': FEATURES, 'kenaikan_MAE_rata2': pi.importances_mean,
                        'simpangan_baku': pi.importances_std}).sort_values('kenaikan_MAE_rata2', ascending=False)
    imp['model'] = 'linear' if selected_kind == 'linear' else 'rf'
    imp.round(4).to_csv(TABLES / 'model_pentingnya_fitur.csv', index=False)
    if selected_kind == 'linear':
        coefs = m_val.named_steps['lin'].coef_
        names = [f for f in FEATURES if f in CONTINUOUS] + [f for f in FEATURES if f not in CONTINUOUS]
        pd.DataFrame({'fitur': names, 'koefisien_(lag dan rata2 terstandardisasi)': coefs}).round(4).to_csv(
            TABLES / 'model_koefisien_linear.csv', index=False)

    # ---- 9. konfigurasi dan versi
    cfg = {'versi_data': 'snapshot AirNow/EPA RSIG 6 September 2026; checksum pada metadata/download_manifest.json',
           'seed_global': SEED, 'seed_rf_stabilitas': [0, 1, 2, 3, 4, 42], 'seed_bootstrap': SEED,
           'fitur': FEATURES, 'target': TARGET,
           'pembagian': {'latih': '2020-2021', 'validasi': '2022', 'uji': '2023', 'n_latih': int(len(train)),
                         'n_validasi': int(len(val)), 'n_latih_ulang_2020_2022': int(len(tr2)), 'n_uji': int(len(test))},
           'grid_rf': RF_GRID, 'rf_terbaik_validasi': best_rf_params,
           'model_terpilih_keseluruhan': selected.kandidat, 'skor_utama_validasi_terpilih': float(selected.skor_utama_val),
           'aturan_seri': 'MAE validasi sama hingga 3 desimal -> model lebih sederhana',
           'bootstrap': {'ulangan': B, 'panjang_blok_hari': L, 'unit': 'tanggal kalender dibagi kedua stasiun'},
           'versi_perangkat_lunak': {'python': platform.python_version(), 'scikit-learn': sklearn.__version__,
                                     'numpy': np.__version__, 'pandas': pd.__version__}}
    (TABLES / 'model_konfigurasi.json').write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(json.dumps(cfg, indent=2, ensure_ascii=False, default=str)[:1500])
    print(allm[allm.kelompok.isin(['Gabungan'])][['tahap', 'model', 'MAE', 'RMSE', 'R2', 'skor_utama_mae_2stasiun']].round(3).to_string(index=False))


if __name__ == '__main__':
    main()
