# Hane Elektrik Tüketimi Tahmini – Zaman Serisi

UCI Individual Household Electric Power Consumption veri seti üzerinde istatistiksel yöntemler ve makine öğrenmesi algoritmaları kullanılarak farklı zaman ufuklarında elektrik tüketimi tahmini gerçekleştirilmiştir.

- **Ders:** Veri Madenciliği
- **Proje konusu:** 9 – Hane Elektrik Tüketimi Tahmini
- **Hazırlayan:** Dilara Öztürk
- **Üniversite:** Düzce Üniversitesi – Bilgisayar Mühendisliği
- **Ana SEED:** 7014

## 1. Veri Seti ve Tahmin Senaryoları

| Özellik | Açıklama |
|---|---|
| Veri seti | Individual Household Electric Power Consumption |
| Kaynak | [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/235/individual+household+electric+power+consumption) |
| DOI | [10.24432/C58K54](https://doi.org/10.24432/C58K54) |
| Lisans | CC BY 4.0 |
| Gözlem sayısı | 2.075.259 |
| Sütun sayısı | 9 |
| Tarih aralığı | 16.12.2006 – 26.11.2010 |
| Ölçüm sıklığı | 1 dakika |
| Eksik veri oranı | Yaklaşık %1,25 |
| Hedef değişken | Global_active_power (kW) |

Çalışmada dört farklı tahmin senaryosu değerlendirilmiştir.

| Senaryo | Tahmin hedefi |
|---|---|
| hourly_h1 | 1 saat sonraki ortalama aktif güç |
| hourly_h24 | 24 saat sonraki ortalama aktif güç |
| hourly_h168 | 168 saat sonraki ortalama aktif güç |
| daily_h1 | Bir sonraki günün ortalama aktif gücü |

168 saatlik senaryo haftalık toplam tüketimi değil, bir hafta sonraki belirli saatin ortalama aktif gücünü ifade etmektedir.

## 2. Kurulum ve Çalıştırma

### Projeyi klonlama

```bash
git clone https://github.com/DilaraaOzturk/elektrik-tuketimi-tahmini.git
cd elektrik-tuketimi-tahmini
```

Depoya erişim için yetkilendirilmiş GitHub hesabı gerekebilir.

### Sanal ortam ve bağımlılıklar

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip check
```

Linux/macOS:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
```

Proje Windows ve Python 3.14 ortamında test edilmiştir. Linux/macOS üzerinde ayrıca çalışma testi yapılmamıştır. Paket sürümleri `requirements.txt` dosyasında sabitlenmiştir.

### Veri setini indirme

```bash
python src/download_data.py
```

Ham veri otomatik olarak UCI üzerinden indirilir ve aşağıdaki konuma yerleştirilir:

```text
data/raw/household_power_consumption.txt
```

Ham veri mevcutsa yeniden indirme yapılmaz.

### Notebook kontrolü

```bash
python run_all.py --check
```

Gerekli 10 notebook dosyasının varlığını kontrol eder. Model eğitimi gerçekleştirmez.

### Otomatik çalıştırma

```bash
python run_all.py
```

Deney zinciri sırasıyla çalıştırılır. Çalıştırılan notebook kopyaları ve işlem kayıtları `results/executed_notebooks/` klasörüne kaydedilir.

**Not:** Hiperparametre optimizasyonları nedeniyle tam çalıştırma donanıma ve mevcut checkpoint dosyalarına bağlı olarak saatler sürebilir. Mevcut sonuçların korunması için ayrı bir klonda çalıştırılması önerilir.

Notebook'lar ayrıca Jupyter Notebook veya VS Code üzerinden manuel olarak çalıştırılabilir.

## 3. Metodoloji

### Veri ön işleme ve özellik mühendisliği

- Eksik veri bloklarının uzunluğuna göre doldurma işlemleri
- Saatlik ve günlük veri toplulaştırma
- Gecikmeli tüketim ve sensör özellikleri
- Hareketli ortalama ve standart sapma
- Döngüsel zaman özellikleri
- Takvim, hafta sonu ve mevsim bilgileri
- k-NN için StandardScaler ve Pipeline kullanımı

Özellikler tahmin ufkuna uygun gecikmelerle oluşturulmuştur.

### Kullanılan modeller

| Model grubu | Yöntemler |
|---|---|
| Baseline | Naive, Seasonal Naive, Typical Weekly Profile |
| İstatistiksel | ARIMA, SARIMA ve log1p dönüşümlü sürümleri |
| Makine öğrenmesi | Random Forest, Histogram Gradient Boosting, CART, k-NN |

### Deneysel tasarım

- Eğitim ve doğrulama: 2010 öncesindeki veriler
- Nihai test: 2010 yılına ait uygun gözlemler
- Ana doğrulama: Beş katlı genişleyen pencere
- Ek doğrulama: Yıllık bazlı iki katlı değerlendirme
- Model seçim ölçütü: MAE
- Değerlendirme metrikleri: MAE, RMSE, MAPE ve MASE
- Ek metrik: R²

## 4. Hiperparametre Optimizasyonu ve Ablation

Üç farklı hiperparametre optimizasyonu gerçekleştirilmiştir.

| Deney | Yöntem | Süre (dk) |
|---|---|---:|
| 06 | Random Search | 31,6 |
| 06 deneme2 | İkinci Random Search | 50,8 |
| 06e | Grid Search + TPE tabanlı karma arama | 261 |

Karma aramada CART ve k-NN için grid araması, Random Forest ve Gradient Boosting için Optuna TPE ve rastgele fallback adayları kullanılmıştır.

Ana SEED 7014 olup ek aramalarda 7015 ve 7016 kullanılmıştır.

Toplam 72 ablation ve duyarlılık deneyinde takvim özellikleri, tüketim gecikmeleri, hareketli pencere özellikleri, sensör ölçümleri, ölçekleme ve alternatif eksik veri doldurma yöntemleri incelenmiştir.

Takvim özelliklerinin çıkarılması bütün temel senaryolarda doğrulama hatasını artırmıştır. Daha kapsamlı hiperparametre aramasının ise her modelde aynı düzeyde iyileşme sağlamadığı gözlenmiştir.

## 5. Nihai Test Sonuçları

Toplam **49 final deneyinde 255.558 tahmin kaydı** üretilmiştir.

### Tam özellikli modellerin test MAE değerleri (kW)

| Model | 1 saat | 24 saat | 168 saat | Günlük |
|---|---:|---:|---:|---:|
| Naive | 0.406431 | 0.557465 | 0.575312 | 0.218083 |
| Seasonal Naive | 0.577313 | 0.578679 | — | 0.254220 |
| Typical Weekly Profile | 0.488062 | 0.488597 | 0.486802 | 0.242299 |
| ARIMA (raw) | 0.410278 | 0.649327 | 0.648797 | 0.187875 |
| ARIMA (log1p) | 0.392454 | 0.626295 | 0.624200 | 0.184838 |
| SARIMA (raw) | 0.427355 | 0.504043 | 0.531823 | 0.193347 |
| SARIMA (log1p) | 0.419505 | 0.497675 | 0.524655 | 0.190683 |
| Random Forest | 0.322826 | 0.449661 | 0.464664 | 0.179490 |
| Gradient Boosting | **0.322304** | 0.454263 | **0.464230** | 0.179038 |
| CART | 0.351266 | 0.471232 | 0.486787 | 0.197515 |
| k-NN | 0.339382 | **0.438146** | 0.470348 | **0.178545** |

Kalın değerler ilgili senaryoda tam özellikli modeller arasındaki en düşük test MAE değerini göstermektedir.

### Doğrulama sonuçlarına göre seçilen modeller

| Senaryo | Model | CV MAE | Test MAE |
|---|---|---:|---:|
| 1 saat | Gradient Boosting – full | 0.358897 | 0.322304 |
| 24 saat | k-NN – no_rolling | 0.505940 | 0.438885 |
| 168 saat | Typical Weekly Profile | 0.521839 | 0.486802 |
| Günlük | Random Forest – full | 0.200697 | 0.179490 |

168 saatlik senaryonun makine öğrenmesi alternatifi olan Gradient Boosting – no_other_sensors modeli 0.525580 CV MAE ve 0.464397 test MAE elde etmiştir.

Model seçimleri nihai test sonuçlarına göre değiştirilmemiştir.

### Temel bulgular

- Kısa vadeli tahminlerde geçmiş tüketim ve sensör ölçümleri önemli rol oynamıştır.
- Uzun vadeli tahminlerde takvimsel ve dönemsel özellikler öne çıkmıştır.
- Makine öğrenmesi modelleri birçok senaryoda baseline yöntemlerinden daha düşük hata üretmiştir.
- Özellik çıkarma deneylerindeki doğrulama kazanımlarının tamamı teste yansımamıştır.
- Modeller ani tüketim zirvelerini yakalamakta zorlanmıştır.

Ayrıntılı metrikler, hiperparametre kombinasyonları, ablation sonuçları, özellik önemleri ve hata analizleri final raporunda ve `results/` klasöründe bulunmaktadır.

## 6. Proje Yapısı

```text
elektrik-tuketimi-tahmini/
├── data/
│   ├── raw/
│   └── processed/
├── notebooks/
│   ├── 01_eda.ipynb
│   ├── 02_onisleme.ipynb
│   ├── 03_model_denemesi.ipynb
│   ├── 04_altyapi_baseline_cv.ipynb
│   ├── 05_arima_sarima.ipynb
│   ├── 06_hiperparametre_optimizasyonu.ipynb
│   ├── 06_hiperparametre_optimizasyonu_deneme2.ipynb
│   ├── 06e_karma_optimizasyon_sifirdan.ipynb
│   ├── 06e_karma_optimizasyon_devam.ipynb
│   ├── 07_ablation_analizi.ipynb
│   └── 08_final_degerlendirme.ipynb
├── results/
├── reports/
├── src/
│   └── download_data.py
├── run_all.py
├── verify_results.py
├── requirements.txt
├── README.md
├── JOURNAL.md
└── .gitignore
```

Ham veri, işlenmiş veri ve sanal ortam Git deposuna dahil edilmemiştir.

GitHub dosya boyutu sınırını aşan `results/07_ablation/ozet/cv_predictions.csv` dosyası yerel ortamda korunmuştur. İlgili notebook ve diğer değerlendirme çıktıları depoda bulunmaktadır.

### Notebook açıklamaları

| Notebook | İçerik |
|---|---|
| 01 | Keşifsel veri analizi |
| 02 | Ön işleme ve özellik mühendisliği |
| 03 | İlk model denemeleri |
| 04 | Baseline ve zamansal çapraz doğrulama |
| 05 | ARIMA ve SARIMA |
| 06 | Birinci hiperparametre optimizasyonu |
| 06 deneme2 | İkinci hiperparametre optimizasyonu |
| 06e sıfırdan | Karma optimizasyon |
| 06e devam | Checkpoint destekli karma optimizasyon |
| 07 | Ablation ve duyarlılık analizi |
| 08 | Final test, özellik önemi ve hata analizi |

Otomatik çalıştırmada 06e devam sürümü kullanılmaktadır.

## 7. Sonuç Doğrulama ve Tekrarlanabilirlik

Kayıtlı sonuçların model eğitmeden doğrulanması:

```bash
python verify_results.py
```

| Kontrol | Sonuç |
|---|---:|
| Doğrulanan deney | 49/49 |
| Tahmin kaydı | 255.558 |
| MAE maksimum mutlak fark | 0.000e+00 |
| RMSE maksimum mutlak fark | 0.000e+00 |
| MAPE maksimum mutlak fark | 0.000e+00 |
| MASE maksimum mutlak fark | 0.000e+00 |
| Karşılaştırma toleransı | 1e-06 |

MASE için kayıtlı eğitim ölçeği kullanılmıştır. R² ek olarak hesaplanmakta, orijinal kayıtlarla karşılaştırılmamaktadır.

### Temiz klon kontrolleri

| Kontrol | Durum |
|---|---|
| Bağımsız GitHub klonu | Başarılı |
| Sanal ortam ve bağımlılık kurulumu | Başarılı |
| Otomatik veri indirme | Başarılı |
| 10 notebook dosyasının kontrolü | Başarılı |
| Kayıtlı sonuçların doğrulanması | Başarılı |
| 01–04 otomatik çalıştırma | Başarılı |
| 05–08 otomatik çalıştırma | Tamamlanması doğrulanmadı |
| Sıfırdan yeniden üretim ve ±0,01 kontrolü | Henüz doğrulanmadı |

Temiz klon testleri 12–13 Aralık 2026 tarihlerinde gerçekleştirilmiştir. İlk çalıştırmada 04 notebook'unda oluşan altyapı dosyası çakışması giderilmiş ve düzeltme ana depoya aktarılmıştır.

Kayıtlı metriklerin doğrulanması, modellerin sıfırdan yeniden eğitilmesiyle aynı işlem değildir.

## 8. Sınırlılıklar

- Veri setinin tek bir haneye ve 2006–2010 dönemine ait olması.
- Hava durumu gibi dışsal değişkenlerin bulunmaması.
- Eksik veri bloklarının geriye dönük sınıflandırılması.
- 2010 test döneminin ilk model denemelerinde de incelenmiş olması.
- Ani tüketim zirvelerinin düşük yakalanma oranı.
- Hiperparametre optimizasyonunun yüksek hesaplama maliyeti.
- Küçük performans farklılıkları için istatistiksel anlamlılık testi yapılmamış olması.

## 9. Rapor ve Geliştirme Süreci

- `reports/`: Proje raporları
- `results/`: Deney sonuçları, metrikler ve grafikler
- [JOURNAL.md](JOURNAL.md): Haftalık geliştirme süreci, karşılaşılan problemler ve alınan kararlar

Deneylerin bir bölümü yerel çalışma kopyalarında yürütülmüş, tamamlanan çıktılar daha sonra ana GitHub deposuna aktarılmıştır.

## 10. Kaynaklar

1. UCI Individual Household Electric Power Consumption. https://doi.org/10.24432/C58K54
2. Yan et al. (2018). https://doi.org/10.3390/en11113089
3. Le et al. (2019). https://doi.org/10.3390/app9204237
4. Cascone et al. (2023). https://doi.org/10.1016/j.bdr.2022.100360
5. Bouktif et al. (2018). https://doi.org/10.3390/en11071636
6. Ribeiro et al. (2022). https://doi.org/10.3390/en15030750
7. Bergmeir ve Benítez (2012). https://doi.org/10.1016/j.ins.2011.12.028
8. Hyndman ve Koehler (2006). https://doi.org/10.1016/j.ijforecast.2006.03.001
9. Akiba et al. (2019). https://doi.org/10.1145/3292500.3330701

---

**Dilara Öztürk**

Düzce Üniversitesi – Bilgisayar Mühendisliği

Veri Madenciliği Dönem Projesi – 2026
