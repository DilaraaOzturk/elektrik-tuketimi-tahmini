# Hane Elektrik Tüketimi Tahmini (Zaman Serisi)

UCI **Individual Household Electric Power Consumption** veri seti üzerinde elektrik tüketimi tahmini projesi.

## Veri seti
- Kaynak: [UCI Machine Learning Repository – Individual household electric power consumption](https://archive.ics.uci.edu/dataset/235/individual+household+electric+power+consumption)
- 2.075.259 dakikalık ölçüm, 9 sütun, Aralık 2006 – Kasım 2010
- Eksik değerler `?` ile kodlanmıştır (~%1,25)
- Dosya büyük olduğu için repoda **yoktur**. İndirip `household_power_consumption.txt` dosyasını `data/` klasörüne koyun.

## Kurulum
```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
jupyter notebook
```

## Yapı
```
data/        veri dosyası (git'e dahil değil)
notebooks/   01_eda.ipynb  -> keşifsel veri analizi
src/         ön işleme ve model kodları (ilerleyen aşamalar)
reports/     ara rapor ve final rapor
```

## İlerleme
- [x] Keşifsel veri analizi (`notebooks/01_eda.ipynb`)
- [ ] Ön işleme (eksik veri, özellik üretimi, zamana göre bölme)
- [ ] Baseline modeller (naive, SARIMA/ETS)
- [ ] Gelişmiş modeller (gradient boosting, LSTM/GRU)
- [ ] Değerlendirme ve final rapor

## İlk EDA bulguları (özet)
- Zaman damgaları eksiksiz; eksik veri %1,25 ve tüm sütunlarda aynı anlarda oluşuyor, çoğu 7 uzun boşlukta toplanıyor.
- Hedef değişken `Global_active_power` sağa çarpık (çarpıklık 1,79); normal dağılıma uymuyor.
- Güçlü günlük, haftalık ve yıllık mevsimsellik var; uzun vadeli trend zayıf.
- `Global_intensity` hedefle neredeyse aynı bilgiyi taşıdığı için girdi olarak kullanılmamalı (veri sızıntısı).
