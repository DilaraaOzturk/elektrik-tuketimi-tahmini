from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.model_selection import TimeSeriesSplit

ROOT = Path(__file__).resolve().parents[1]
SEED = 7014
TEST_START = pd.Timestamp('2010-01-01')
SCENARIOS = {
    'hourly_h1': dict(file='hourly_features_h1.csv', h=1, hourly=True, seasonal='GAP_lag168'),
    'hourly_h24': dict(file='hourly_features_h24.csv', h=24, hourly=True, seasonal='GAP_lag168'),
    'hourly_h168': dict(file='hourly_features_h168.csv', h=168, hourly=True, seasonal=None),
    'daily_h1': dict(file='daily_features_h1.csv', h=1, hourly=False, seasonal='GAP_lag7'),
}

def step_for(sc):
    return pd.Timedelta(hours=1) if sc['hourly'] else pd.Timedelta(days=1)

def read_table(name):
    x = pd.read_csv(ROOT/'data'/'processed'/name, index_col='datetime', parse_dates=True).sort_index()
    assert x.index.is_unique
    return x

def load_features(sc):
    x = read_table(sc['file'])
    assert np.isfinite(x.to_numpy()).all()
    return x

def real_series(sc):
    x = read_table('hourly_clean.csv' if sc['hourly'] else 'daily_clean.csv')
    return x['GAP'].where((x.obs_min >= 48) & (x.seasonal_filled == 0)) if sc['hourly'] else x['GAP']

def split_holdout(x, sc):
    test = x.loc[x.index >= TEST_START]
    if test.empty: raise ValueError('Test yok')
    cutoff = test.index.min() - sc['h'] * step_for(sc)
    train = x.loc[(x.index < TEST_START) & (x.index <= cutoff)]
    return train, test

def cv_splits(x, sc, scheme='five'):
    x = x.loc[x.index < TEST_START]
    step = step_for(sc)
    if scheme == 'five':
        grid = pd.date_range(x.index.min(), TEST_START-step, freq=step)
        intervals = [(grid[v[0]], grid[v[-1]]+step) for _, v in TimeSeriesSplit(n_splits=5).split(grid)]
    elif scheme == 'annual':
        intervals = [(pd.Timestamp(f'{y}-01-01'), pd.Timestamp(f'{y+1}-01-01')) for y in (2008,2009)]
    else: raise ValueError(scheme)
    for k, (start, end) in enumerate(intervals, 1):
        val = x.loc[(x.index >= start) & (x.index < end)]
        if val.empty: raise ValueError('Boş doğrulama katı')
        cutoff = val.index.min() - sc['h']*step
        tr = x.loc[(x.index < start) & (x.index <= cutoff)]
        assert not tr.empty and tr.index.max() <= cutoff and val.index.max() < TEST_START
        yield k, tr, val
