"""Audit forecasting eligibility; no model is fitted or evaluated here."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
LAGS = (1, 2, 3, 7, 14)
FEATURES = [f'lag_{k}' for k in LAGS] + ['mean_previous_7_days', 'month_sin',
            'month_cos', 'weekday_sin', 'weekday_cos', 'station_central']


def build_features(daily):
    data = daily.copy()
    data['date_wib'] = pd.to_datetime(data.date_wib)
    data = data.sort_values(['site_code', 'date_wib']).reset_index(drop=True)
    if data.duplicated(['site_code', 'date_wib']).any():
        raise ValueError('Duplicate station-days')
    for _, station in data.groupby('site_code'):
        expected = pd.date_range('2020-01-01', '2023-12-31', freq='D')
        if list(station.date_wib) != list(expected):
            raise ValueError('Use a full daily calendar before computing lags')
    for lag in LAGS:
        data[f'lag_{lag}'] = data.groupby('site_code').pm25_daily_ug_m3.shift(lag)
    data['mean_previous_7_days'] = data.groupby('site_code').pm25_daily_ug_m3.transform(
        lambda x: x.shift(1).rolling(7, min_periods=7).mean())
    for label, values, period in [('month', data.date_wib.dt.month - 1, 12),
                                   ('weekday', data.date_wib.dt.dayofweek, 7)]:
        data[label + '_sin'] = np.sin(2 * np.pi * values / period)
        data[label + '_cos'] = np.cos(2 * np.pi * values / period)
    data['station_central'] = data.site_code.astype(str).eq('360JK1010002').astype(int)
    data['split'] = np.select([data.date_wib.dt.year <= 2021, data.date_wib.dt.year == 2022],
                              ['train', 'validation'], default='test')
    data['eligible'] = data[['pm25_daily_ug_m3'] + FEATURES].notna().all(axis=1)
    return data


def main():
    src = ROOT / 'data/processed/pm25_daily_wib_2020_2023.csv'
    if not src.exists():
        raise FileNotFoundError(f'{src} belum ada. Jalankan python src/prepare_data.py terlebih dahulu.')
    daily = pd.read_csv(src,
                        dtype={'site_code': str})
    features = build_features(daily)
    features.to_csv(ROOT / 'data/processed/forecast_features.csv', index=False)
    counts = features.groupby(['station_name', 'year_wib', 'split'], as_index=False).agg(
        expected_days=('eligible', 'size'), eligible_days=('eligible', 'sum'))
    counts.to_csv(ROOT / 'reports/audit/model_eligibility.csv', index=False)
    print(counts.to_string(index=False))
    print('Eligible station-days by split:', features.groupby('split').eligible.sum().to_dict())


if __name__ == '__main__':
    main()
