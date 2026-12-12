"""08 final sonuçlarının salt okunur tutarlılık kontrolü (model eğitmez)."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
KEY = ['scenario', 'model', 'variant']
COUNTS = {'hourly_h1': (12, 6950), 'hourly_h24': (13, 6858),
          'hourly_h168': (12, 6659), 'daily_h1': (12, 258)}
ATOL = 1e-6


def verify(base):
    summary = base / 'ozet'
    m = pd.read_csv(summary / 'test_metrics.csv')
    p = pd.read_csv(summary / 'test_predictions.csv', parse_dates=['datetime'])
    b = pd.read_csv(base / 'holdout_boundaries.csv')
    errors = []

    def check(condition, message):
        if not condition:
            errors.append(message)

    check(len(m) == 49, 'Metrik satırı sayısı 49 değil.')
    check(len(p) == 255558, 'Tahmin satırı sayısı 255558 değil.')
    check(not m.duplicated(KEY).any(), 'Tekrarlı deney metriği.')
    check(not p.duplicated(KEY + ['datetime']).any(), 'Tekrarlı tahmin.')
    check(not p[KEY + ['datetime', 'y', 'prediction']].isna().any().any(), 'Eksik tahmin alanı.')
    check(np.isfinite(p[['y', 'prediction']].to_numpy()).all(), 'Sonlu olmayan hedef/tahmin.')
    check(set(m.scenario) == set(COUNTS), 'Beklenmeyen senaryo.')
    check(set(map(tuple, m[KEY].to_numpy())) == set(map(tuple, p[KEY].drop_duplicates().to_numpy())), 'Deney anahtarları eşleşmiyor.')
    for scenario, (experiments, n) in COUNTS.items():
        check(len(m[m.scenario == scenario]) == experiments, f'{scenario}: deney sayısı yanlış.')
        check((m.loc[m.scenario == scenario, 'n'] == n).all(), f'{scenario}: örneklem sayısı yanlış.')
    for scenario, group in p.groupby('scenario'):
        check(group.groupby('datetime')['y'].nunique().eq(1).all(), f'{scenario}: modeller arasında hedefler farklı.')
        check(group.datetime.dt.year.eq(2010).all(), f'{scenario}: 2010 dışı tahmin.')
        counts = group.groupby(KEY).size()
        check(group.datetime.nunique() == counts.max() == counts.min(), f'{scenario}: ortak test tarihleri farklı.')
    rows = []
    max_diff = {name: 0.0 for name in ['MAE', 'RMSE', 'MAPE %', 'MASE']}
    for key, group in p.groupby(KEY):
        ref = m.loc[
        (m[KEY] == pd.Series(key, index=KEY)).all(axis=1)
]
        if len(ref) != 1:
            errors.append(f'{key}: tek metrik kaydı bulunamadı.')
            continue
        ref = ref.iloc[0]
        y = group.y.to_numpy(float)
        pred = group.prediction.to_numpy(float)
        e = y - pred
        nz = y != 0
        mae = np.abs(e).mean()
        scale = ref['mase_scale']
        boundary = b.loc[b.scenario == key[0], 'mase_scale']
        check(len(boundary) == 1 and np.isclose(scale, boundary.iloc[0], atol=ATOL, rtol=0), f'{key}: MASE ölçeği sınır tablosuyla uyuşmuyor.')
        values = {'MAE': mae, 'RMSE': np.sqrt(np.mean(e**2)),
                  'MAPE %': np.mean(np.abs(e[nz]) / np.abs(y[nz])) * 100 if nz.any() else np.nan,
                  'MASE': mae / scale if np.isfinite(scale) and scale > 0 else np.nan}
        check(len(group) == ref['n'], f'{key}: n uyuşmuyor.')
        check(nz.sum() == ref['MAPE_n'], f'{key}: MAPE_n uyuşmuyor.')
        for name, value in values.items():
            saved = ref[name]
            check(np.isclose(value, saved, atol=ATOL, rtol=0, equal_nan=True), f'{key}: {name} hesaplanan={value}, kayıtlı={saved}')
            if np.isfinite(value) and np.isfinite(saved):
                max_diff[name] = max(max_diff[name], abs(value - saved))
        sst = np.sum((y - y.mean())**2)
        r2 = 1 - np.sum(e**2) / sst if sst > 0 else np.nan
        rows.append(dict(zip(KEY, key)) | values | {'R2 (ek)': r2, 'n': len(group)})
    print(pd.DataFrame(rows).to_string(index=False, float_format=lambda x: f'{x:.6f}'))
    print(f'\nDeney: {len(m)} | Tahmin: {len(p)}')
    for name, diff in max_diff.items():
        print(f'{name} maksimum mutlak fark: {diff:.3e}')
    print(f'Metrik karşılaştırma toleransı: {ATOL:g}')
    print('R2 ek olarak hesaplandı; orijinal final metriklerinde kayıtlı R2 yok.')
    print('MASE: kayıtlı eğitim ölçeği kullanıldı; ölçek eğitim verisinden yeniden üretilmedi.')
    if errors:
        print('\nBAŞARISIZ:')
        print('\n'.join(errors))
        return 1
    print('\nBAŞARILI: Kayıtlı final tahminleri ve metrikleri tutarlı.')
    print('Bu kontrol sıfırdan eğitim veya temiz klon doğrulaması değildir.')
    return 0


if __name__ == '__main__':
    raise SystemExit(verify(ROOT / 'results' / '08_final_degerlendirme'))
