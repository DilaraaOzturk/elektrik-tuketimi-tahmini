import numpy as np
import pandas as pd


def mase_scale(train_series, period, step):
    s = train_series.sort_index().dropna()
    lag = s.reindex(s.index - period * step).to_numpy()
    diff = np.abs(s.to_numpy() - lag)
    valid = np.isfinite(diff)
    return float(diff[valid].mean()) if valid.any() else np.nan


def metrics(y, p, scale=np.nan):
    y, p = np.asarray(y, dtype=float), np.asarray(p, dtype=float)
    if y.shape != p.shape or not y.size or not np.isfinite(y).all() or not np.isfinite(p).all():
        raise ValueError('Hedef ve tahmin aynı boyutta, sonlu ve boş olmamalı.')
    error = np.abs(y-p)
    nz = y != 0
    mae = float(error.mean())
    return {'MAE': mae, 'RMSE': float(np.sqrt(np.mean((y-p)**2))),
            'MAPE %': float(np.mean(error[nz]/np.abs(y[nz]))*100) if nz.any() else np.nan,
            'MASE': mae/scale if np.isfinite(scale) and scale > 0 else np.nan,
            'MAPE_n': int(nz.sum())}
