"""Fungsi bersama untuk Tugas 3: data, metrik, dan pabrik model.

Tidak ada pemilihan model di sini. Semua keputusan dibuat di run_experiment.py
berdasarkan data validasi, bukan data uji.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / 'data/processed'
TABLES = ROOT / 'tables'
FIG = ROOT / 'figures'

SEED = 42
LAGS = (1, 2, 3, 7, 14)
FEATURES = [f'lag_{k}' for k in LAGS] + ['mean_previous_7_days', 'month_sin',
            'month_cos', 'weekday_sin', 'weekday_cos', 'station_central']
CONTINUOUS = [f'lag_{k}' for k in LAGS] + ['mean_previous_7_days']
TARGET = 'pm25_daily_ug_m3'
STATION_NAME = {0: 'Jakarta Selatan', 1: 'Jakarta Pusat'}
RF_GRID = [{'n_estimators': n, 'max_depth': d, 'min_samples_leaf': l}
           for n in (200, 500) for d in (5, 10, None) for l in (1, 3, 5)]


def load_features():
    src = PROC / 'forecast_features.csv'
    if not src.exists():
        raise FileNotFoundError(f'{src} belum ada. Jalankan python src/build_features.py terlebih dahulu.')
    df = pd.read_csv(src, dtype={'site_code': str})
    df['date'] = pd.to_datetime(df.date_wib)
    df['station'] = df.station_central.map(STATION_NAME)
    return df


def make_linear():
    pre = ColumnTransformer([('std', StandardScaler(), CONTINUOUS)], remainder='passthrough')
    return Pipeline([('prep', pre), ('lin', LinearRegression())])


def make_rf(params, seed=SEED):
    return RandomForestRegressor(random_state=seed, n_jobs=1, **params)


def complexity_key(name, params=None):
    """Urutan kesederhanaan untuk aturan seri: regresi linear < RF yang lebih dangkal/kecil."""
    if name == 'linear':
        return (0, 0, 0, 0)
    depth = 999 if params['max_depth'] is None else params['max_depth']
    return (1, depth, -params['min_samples_leaf'], params['n_estimators'])


def metrics(y, yhat):
    y, yhat = np.asarray(y, float), np.asarray(yhat, float)
    err = yhat - y
    ss_res = float((err ** 2).sum())
    ss_tot = float(((y - y.mean()) ** 2).sum())
    return {'n': len(y), 'MAE': float(np.abs(err).mean()), 'RMSE': float(np.sqrt((err ** 2).mean())),
            'R2': (1 - ss_res / ss_tot) if ss_tot > 0 else np.nan, 'bias_mean_error': float(err.mean())}


def score_table(df, pred_col, truth=TARGET):
    """Metrik per stasiun, rata-rata MAE dua stasiun (skor utama), dan gabungan."""
    rows = {}
    for st, g in df.groupby('station'):
        rows[st] = metrics(g[truth], g[pred_col])
    rows['Gabungan'] = metrics(df[truth], df[pred_col])
    primary = np.mean([rows['Jakarta Pusat']['MAE'], rows['Jakarta Selatan']['MAE']])
    return rows, float(primary)


def mean_baseline(train_all, rows):
    """Rata-rata target valid per stasiun pada periode latih (semua hari valid)."""
    m = train_all.dropna(subset=[TARGET]).groupby('station')[TARGET].mean()
    return rows.station.map(m).to_numpy()
