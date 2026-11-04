# Hane Elektrik Tüketimi Tahmini (Zaman Serisi)

UCI **Individual Household Electric Power Consumption** veri seti üzerinde elektrik tüketimi tahmini projesi.
Veri Madenciliği dönem projesi, Konu 9. **SEED = 7014**

## Veri seti
- Kaynak: [UCI Machine Learning Repository – Individual household electric power consumption](https://archive.ics.uci.edu/dataset/235/individual+household+electric+power+consumption)
- 2.075.259 dakikalık ölçüm, 9 sütun (`Date`, `Time` + 7 ölçüm), 16 Aralık 2006 – 26 Kasım 2010
- Eksik değerler `?` ile kodlanmıştır (~%1,25)
- Ham dosya büyük olduğu için repoda **yoktur**. UCI sayfasındaki "Download" düğmesiyle zip dosyasını indirin, içinden çıkan `household_power_consumption.txt` dosyasını **`data/raw/`** klasörüne koyun.

## Kurulum
```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
jupyter notebook
```

## Çalıştırma sırası
Notebook'ları `notebooks/` klasöründen, sırayla ve baştan sona (Restart & Run All) çalıştırın:

| Notebook | Ne yapar? | Çıktı |
|---|---|---|
| `01_eda.ipynb` | Keşifsel veri analizi | grafikler, bulgular |
| `02_onisleme.ipynb` | Ham veriyi temizler, saatlik/günlük seriye çevirir, lag ve takvim özellikleri üretir, sızıntı testleri yapar | `data/processed/` (7 CSV) |
| `03_model_denemesi.ipynb` | Baseline ve ilk modelleri (Random Forest, Gradient Boosting) zamana göre bölünmüş veride dener | `results/tables`, `results/figures` |

## Tekrarlanabilirlik
- Tüm rastgele işlemlerde `SEED = 7014` kullanılır.
- Örnekleme veya rastgele bölme yoktur; eğitim/test ayrımı **zamana göre** yapılır (2010 öncesi eğitim, 2010 sonrası test).
- Özellikler tahmin ufkuna göre (1 saat, 1 gün, 1 hafta) üretilir; her lag, o ufukta bilinebilecek geçmişe aittir (veri sızıntısı yok).

## Yapı
```
data/
  raw/         ham veri (git'e dahil değil)
  processed/   02_onisleme çıktıları (temiz seriler ve öznitelik tabloları)
notebooks/     01_eda, 02_onisleme, 03_model_denemesi
src/           ortak kodlar (ilerleyen aşamalar)
results/       tablolar ve şekiller
reports/       ara rapor ve final rapor
JOURNAL.md     haftalık çalışma günlüğü
```

## İlerleme
- [x] Keşifsel veri analizi (`01_eda`)
- [x] Ön işleme: eksik veri, saatlik/günlük seri, lag ve takvim özellikleri, sızıntı testleri (`02_onisleme`)
- [x] İlk model denemesi: naive baseline, Random Forest, Gradient Boosting (`03_model_denemesi`)
- [ ] SARIMA ekleme
- [ ] Zaman sıralı çapraz doğrulama ve hiperparametre ayarı
- [ ] Değerlendirme, özellik önemleri, ufuk karşılaştırması
- [ ] Ham veri indirme betiği
- [ ] Final rapor

## Bulgular (özet)
**EDA**
- Zaman damgaları eksiksiz; eksik veri %1,25 ve tüm sütunlarda aynı anlarda oluşuyor. Kaybın %94,9'u 1 günden uzun 6 blokta toplanıyor.
- Hedef değişken `Global_active_power` sağa çarpık (çarpıklık 1,79); normal dağılıma uymuyor.
- Güçlü günlük, haftalık ve yıllık mevsimsellik var; uzun vadeli trend zayıf.
- `Global_intensity` hedefle neredeyse aynı bilgiyi taşır (r = 0,999). Aynı anki değeri girdi olarak kullanılmaz (veri sızıntısı); yalnızca gecikmeli halleri kullanılır.

**Ön işleme**
- Kısa boşluklar (≤ 1 saat) son değerle, orta boşluklar (≤ 1 gün) bir hafta önceki aynı saatle doldurulur; uzun boşluklar doldurulmaz.
- Hedef (`y`), yalnızca en az 48 gerçek ölçümden oluşan saatlerde tanımlıdır.