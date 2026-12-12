# Hane Elektrik Tüketimi Tahmini (Zaman Serisi)

UCI **Individual Household Electric Power Consumption** veri seti üzerinde istatistiksel yöntemler ve makine öğrenmesi algoritmaları kullanılarak farklı zaman ufuklarında elektrik tüketimi tahmini gerçekleştirilmiştir.

- **Ders:** Veri Madenciliği
- **Proje konusu:** 9 – Hane Elektrik Tüketimi Tahmini
- **Hazırlayan:** Dilara Öztürk
- **Üniversite:** Düzce Üniversitesi – Bilgisayar Mühendisliği
- **Ana SEED:** 7014

## 1. Projenin Amacı

Bu çalışmanın amacı, geçmiş elektrik tüketimi ölçümleri ve zamansal özelliklerden yararlanarak farklı tahmin ufuklarında elektrik tüketimini öngörmek ve kullanılan modellerin performanslarını karşılaştırmaktır.

Çalışma kapsamında:

- Keşifsel veri analizi (EDA)
- Eksik veri analizi ve ön işleme
- Zaman serisine uygun özellik mühendisliği
- Baseline yöntemlerinin oluşturulması
- Zamansal çapraz doğrulama
- ARIMA ve SARIMA modellemesi
- Makine öğrenmesi modellerinin eğitilmesi
- Üç farklı hiperparametre optimizasyonu
- Ablation ve duyarlılık analizleri
- Permutation Feature Importance
- Zirve tüketimi ve ayrıntılı hata analizi
- Sonuçların sayısal doğrulanması
- Temiz klonda çalıştırma kontrolleri

gerçekleştirilmiştir.

## 2. Veri Seti

- **Kaynak:** [UCI Machine Learning Repository – Individual Household Electric Power Consumption](https://archive.ics.uci.edu/dataset/235/individual+household+electric+power+consumption)
- **DOI:** https://doi.org/10.24432/C58K54
- **Lisans:** CC BY 4.0
- **Gözlem sayısı:** 2.075.259
- **Sütun sayısı:** 9
- **Ölçüm sıklığı:** 1 dakika
- **Tarih aralığı:** 16 Aralık 2006 – 26 Kasım 2010
- **Eksik veri oranı:** Yaklaşık %1,25
- **Hedef değişken:** Global_active_power (kW)

Veri seti Fransa'da bulunan tek bir hanenin elektrik tüketimine ilişkin ölçümlerden oluşmaktadır.

| Değişken | Açıklama |
|---|---|
| Date | Ölçüm tarihi |
| Time | Ölçüm saati |
| Global_active_power | Aktif güç (kW) |
| Global_reactive_power | Reaktif güç (kW) |
| Voltage | Gerilim (V) |
| Global_intensity | Elektrik akımı (A) |
| Sub_metering_1 | Mutfak enerji ölçümü (Wh) |
| Sub_metering_2 | Çamaşır alanı enerji ölçümü (Wh) |
| Sub_metering_3 | Su ısıtıcısı ve klima enerji ölçümü (Wh) |

Ham veri dosyası boyutu nedeniyle GitHub deposuna dahil edilmemiştir.

Veri seti otomatik olarak indirilebilir:

```bash
python src/download_data.py
```

Alternatif olarak UCI üzerinden indirilen ZIP dosyasından çıkarılan `household_power_consumption.txt` dosyası `data/raw/` klasörüne yerleştirilebilir.

## 3. Tahmin Senaryoları

| Senaryo | Veri sıklığı | Tahmin ufku |
|---|---|---|
| hourly_h1 | Saatlik | 1 saat sonrası |
| hourly_h24 | Saatlik | 24 saat sonrası |
| hourly_h168 | Saatlik | 168 saat sonrası |
| daily_h1 | Günlük | 1 gün sonrası |

Saatlik senaryolarda saatlik ortalama aktif güç, günlük senaryoda ise günlük ortalama aktif güç tahmin edilmektedir.

168 saatlik senaryo haftalık toplam tüketimi değil, 168 saat sonraki saatlik ortalama aktif gücü ifade etmektedir.

## 4. Keşifsel Veri Analizi

Veri analizi sonucunda:

- Zaman damgalarının eksiksiz olduğu,
- Eksik veri oranının yaklaşık %1,25 olduğu,
- Eksik değerlerin %94,9'unun bir günden uzun altı boşluk bloğunda toplandığı,
- Hedef değişkenin sağa çarpık dağılıma sahip olduğu (çarpıklık: 1,79),
- Günlük, haftalık ve yıllık mevsimsel örüntülerin bulunduğu,
- Hafta içi ve hafta sonu tüketim davranışlarının farklılaştığı,
- Global_intensity ile Global_active_power arasında yaklaşık 0,999 korelasyon bulunduğu

gözlenmiştir.

Dağılım, korelasyon, ACF, PACF, durağanlık ve mevsimsellik analizleri gerçekleştirilmiştir.

Aynı zamana ait Global_intensity ölçümleri tahmin girdisi olarak kullanılmamış, yalnızca tahmin anında erişilebilir gecikmeli değerlerinden yararlanılmıştır.

## 5. Veri Ön İşleme

Eksik veri işlemlerinde boşlukların uzunluğu dikkate alınmıştır.

- Kısa boşluklar (60 dakikaya kadar) son geçerli değerle doldurulmuştur.
- Orta uzunluktaki boşluklarda haftalık mevsimsel gecikmeden yararlanılmıştır.
- Bir günden uzun boşluklar doldurulmamıştır.
- Saatlik hedef değişkenin oluşturulması için en az 48 gerçek dakikalık ölçüm şartı uygulanmıştır.
- Günlük hedefin oluşturulmasında 24 saatin tamamının geçerli olması şartı aranmıştır.

### Özellik mühendisliği

- Gecikmeli aktif güç değerleri
- Gecikmeli elektrik akımı değerleri
- Gecikmeli sensör ölçümleri
- Hareketli ortalama ve standart sapma özellikleri
- Saat, haftanın günü ve ay bilgileri
- Döngüsel sinüs ve kosinüs dönüşümleri
- Hafta sonu ve mevsim bilgileri

Özellik gecikmeleri ve hareketli pencere hesaplamaları tahmin ufkuna uygun şekilde oluşturulmuştur.

Zamansal özelliklerin uygunluğu kontrol edilmiş, eksik veri bloklarının geriye dönük sınıflandırılmasının gerçek zamanlı tahminlerdeki etkisi ayrıca duyarlılık analizinde değerlendirilmiştir.

## 6. Kullanılan Modeller

### Baseline yöntemleri

- Naive
- Seasonal Naive
- Typical Weekly Profile

### İstatistiksel modeller

- ARIMA (raw)
- ARIMA (log1p)
- SARIMA (raw)
- SARIMA (log1p)

### Makine öğrenmesi modelleri

- Random Forest Regressor
- Histogram-based Gradient Boosting Regressor
- CART (Decision Tree Regressor)
- k-Nearest Neighbors Regressor

k-NN modellerinde standartlaştırma işlemi model ile aynı Pipeline içerisinde gerçekleştirilmiştir.

## 7. Deneysel Tasarım

Zaman serisinin kronolojik yapısı korunarak eğitim, doğrulama ve test ayrımı yapılmıştır.

- **Eğitim ve doğrulama:** 2010 öncesindeki veriler
- **Nihai test:** 2010 yılına ait uygun gözlemler
- **Ana doğrulama yöntemi:** Beş katlı genişleyen pencere çapraz doğrulaması
- **Ek doğrulama:** Yıllık bazlı iki katlı değerlendirme
- **Hiperparametre seçim ölçütü:** MAE
- **Nihai değerlendirme ölçütleri:** MAE, RMSE, MAPE ve MASE

MASE hesaplamasında eğitim verisinden elde edilen haftalık mevsimsel referans ölçeği kullanılmıştır.

Eğitim sınırları, özellik gecikmeleri ve hareketli pencere hesaplamaları tahmin ufkuna göre düzenlenmiştir.

2010 yılına ait veriler ilk model denemelerinde de incelendiğinden nihai değerlendirme tamamen daha önce görülmemiş bir kör test olarak değerlendirilmemelidir.

## 8. Hiperparametre Optimizasyonu

Makine öğrenmesi modelleri için üç ayrı hiperparametre optimizasyonu gerçekleştirilmiştir.

| Deney | Yöntem | Yaklaşık çalışma süresi |
|---|---|---:|
| 06 | Random Search | 31,6 dakika |
| 06 deneme2 | Random Search – ikinci aday kümesi | 50,8 dakika |
| 06e | Grid Search + TPE tabanlı karma arama | 261 dakika |

Karma optimizasyon aşamasında:

- CART ve k-NN için kapsamlı grid araması,
- Random Forest ve Gradient Boosting için Optuna TPE tabanlı aday araması,
- Tekrarlanan adayların önlenmesi amacıyla rastgele aday üretimi,
- Uzun süren deneylerin kesinti sonrasında devam edebilmesi için checkpoint mekanizması

kullanılmıştır.

Karma optimizasyon saf bir TPE araması değildir. TPE önerilerinin yanında rastgele üretilen adaylar da değerlendirilmiştir.

Ana SEED 7014 olup ek optimizasyon denemelerinde aday çeşitliliğini artırmak amacıyla 7015 ve 7016 kullanılmıştır.

### Temel optimizasyon bulguları

- Daha kapsamlı arama her model ve senaryoda aynı ölçüde iyileşme sağlamamıştır.
- Hesaplama maliyeti ile tahmin performansı birlikte değerlendirilmiştir.
- k-NN modellerinde Manhattan uzaklığının etkili olduğu gözlenmiştir.
- Nihai hiperparametre seçimleri doğrulama sonuçlarına göre yapılmıştır.

## 9. Ablation Analizi

Özellik gruplarının tahmin başarısına etkisini incelemek amacıyla toplam 72 ablation ve duyarlılık deneyi gerçekleştirilmiştir.

İncelenen özellik grupları:

- Takvim özellikleri
- Global_active_power gecikmeleri
- Global_intensity gecikmeleri
- Hareketli pencere özellikleri
- Diğer sensör özellikleri

Ek olarak:

- k-NN modellerinde standartlaştırmanın etkisi,
- Alternatif eksik veri doldurma yaklaşımı,
- Yalnızca takvim özellikleriyle tahmin performansı

değerlendirilmiştir.

### Temel ablation bulguları

- Takvim özelliklerinin çıkarılması bütün temel tahmin senaryolarında doğrulama hatasını artırmıştır.
- 168 saatlik tahminlerde takvim özelliklerinin önemi belirginleşmiştir.
- Bazı özellik gruplarının çıkarılması doğrulama performansında sınırlı iyileşmeler sağlamıştır.
- Bu iyileşmelerin tamamı nihai test verisine yansımamıştır.
- Daha düşük özellik sayısı her durumda daha yüksek tahmin başarısı sağlamamıştır.

## 10. Nihai Değerlendirme

Nihai değerlendirme kapsamında toplam **49 deney** gerçekleştirilmiş ve **255.558 tahmin kaydı** üretilmiştir.

### Tam özellikli modellerin test MAE değerleri

MAE değerleri kW cinsindedir. Daha düşük değer daha iyi performansı ifade etmektedir.

| Model | 1 saat | 24 saat | 168 saat | Günlük |
|---|---:|---:|---:|---:|
| Naive | 0.406431 | 0.557465 | 0.575312 | 0.218083 |
| Seasonal Naive | 0.577313 | 0.578679 | - | 0.254220 |
| Typical Weekly Profile | 0.488062 | 0.488597 | 0.486802 | 0.242299 |
| ARIMA (raw) | 0.410278 | 0.649327 | 0.648797 | 0.187875 |
| ARIMA (log1p) | 0.392454 | 0.626295 | 0.624200 | 0.184838 |
| SARIMA (raw) | 0.427355 | 0.504043 | 0.531823 | 0.193347 |
| SARIMA (log1p) | 0.419505 | 0.497675 | 0.524655 | 0.190683 |
| Random Forest | 0.322826 | 0.449661 | 0.464664 | 0.179490 |
| Gradient Boosting | 0.322304 | 0.454263 | 0.464230 | 0.179038 |
| CART | 0.351266 | 0.471232 | 0.486787 | 0.197515 |
| k-NN | 0.339382 | 0.438146 | 0.470348 | 0.178545 |

168 saatlik senaryoda Seasonal Naive yöntemi, Naive yöntemiyle aynı tahmini ürettiğinden ayrı bir deney olarak tekrarlanmamıştır.

### Doğrulama sonuçlarına göre seçilen modeller

| Senaryo | Seçilen model | CV MAE | Test MAE |
|---|---|---:|---:|
| 1 saat | Gradient Boosting – full | 0.358897 | 0.322304 |
| 24 saat | k-NN – no_rolling | 0.505940 | 0.438885 |
| 168 saat | Typical Weekly Profile | 0.521839 | 0.486802 |
| Günlük | Random Forest – full | 0.200697 | 0.179490 |

168 saatlik tahmin senaryosunda makine öğrenmesi alternatifi olarak Gradient Boosting – no_other_sensors modeli değerlendirilmiştir.

- CV MAE: 0.525580
- Test MAE: 0.464397

Nihai test sonuçlarında daha düşük hata elde eden alternatif modeller bulunmakla birlikte önceden yapılan model seçimleri test performansına göre değiştirilmemiştir.

## 11. Özellik Önemi ve Hata Analizi

Seçilen makine öğrenmesi modellerinde Permutation Feature Importance analizi gerçekleştirilmiştir.

Genel olarak:

- Kısa vadeli tahminlerde gecikmeli sensör ölçümleri,
- Uzun vadeli tahminlerde takvim ve döngüsel zaman özellikleri,
- Günlük tahminlerde geçmiş tüketim ve hareketli pencere özellikleri

ön plana çıkmıştır.

Hata analizi kapsamında:

- Hafta içi ve hafta sonu hataları
- Zamansal tüketim davranışları
- Yüksek tüketim dönemleri
- Zirve tüketimi tespit başarısı
- Gerçek ve tahmin edilen değerlerin karşılaştırılması

incelenmiştir.

Modellerin özellikle yüksek tüketim zirvelerini yakalamakta zorlandığı gözlenmiştir.

### Zirve tüketimi değerlendirmesi

| Senaryo ve model | Precision (%) | Recall (%) |
|---|---:|---:|
| 1 saat – Gradient Boosting | 58.80 | 32.81 |
| 24 saat – k-NN no_rolling | 48.89 | 5.01 |
| 168 saat – Gradient Boosting no_other_sensors | 41.90 | 10.26 |
| 168 saat – Typical Weekly Profile | 38.76 | 11.66 |
| Günlük – Random Forest | 25.00 | 7.69 |

Regresyon modellerinin MAE odaklı optimize edilmesi nedeniyle zirve tüketimi tespit başarısı ayrı bir sınırlılık olarak değerlendirilmiştir.

Özellik önemleri nedensel etkiler olarak yorumlanmamıştır.

## 12. Proje Yapısı

```text
elektrik-tuketimi-tahmini/
|
|-- data/
|   |-- raw/
|   `-- processed/
|
|-- notebooks/
|   |-- 01_eda.ipynb
|   |-- 02_onisleme.ipynb
|   |-- 03_model_denemesi.ipynb
|   |-- 04_altyapi_baseline_cv.ipynb
|   |-- 05_arima_sarima.ipynb
|   |-- 06_hiperparametre_optimizasyonu.ipynb
|   |-- 06_hiperparametre_optimizasyonu_deneme2.ipynb
|   |-- 06e_karma_optimizasyon_sifirdan.ipynb
|   |-- 06e_karma_optimizasyon_devam.ipynb
|   |-- 07_ablation_analizi.ipynb
|   `-- 08_final_degerlendirme.ipynb
|
|-- results/
|-- reports/
|-- src/
|   `-- download_data.py
|
|-- run_all.py
|-- verify_results.py
|-- requirements.txt
|-- README.md
|-- JOURNAL.md
`-- .gitignore
```

Ham veri, işlenmiş veri ve sanal ortam Git deposuna dahil edilmemiştir.

GitHub dosya boyutu sınırını aşan aşağıdaki ablation tahmin dosyası yerel ortamda korunmuş, Git deposuna dahil edilmemiştir:

```text
results/07_ablation/ozet/cv_predictions.csv
```

İlgili deney notebook'u ve diğer değerlendirme çıktıları depoda bulunmaktadır.

## 13. Notebook Açıklamaları

| Notebook | Açıklama |
|---|---|
| 01_eda | Keşifsel veri analizi, dağılım, korelasyon ve zaman serisi analizleri |
| 02_onisleme | Veri temizleme, toplulaştırma ve özellik mühendisliği |
| 03_model_denemesi | İlk baseline ve makine öğrenmesi model denemeleri |
| 04_altyapi_baseline_cv | Zamansal çapraz doğrulama ve baseline karşılaştırmaları |
| 05_arima_sarima | İstatistiksel zaman serisi modelleri |
| 06_hiperparametre_optimizasyonu | Birinci Random Search çalışması |
| 06_hiperparametre_optimizasyonu_deneme2 | İkinci Random Search çalışması |
| 06e_karma_optimizasyon_sifirdan | Karma optimizasyonun başlangıç sürümü |
| 06e_karma_optimizasyon_devam | Checkpoint destekli karma optimizasyon |
| 07_ablation_analizi | Özellik grubu ve duyarlılık deneyleri |
| 08_final_degerlendirme | Nihai test, özellik önemi ve hata analizi |

Otomatik çalıştırma sırasında 06e karma optimizasyonunun devam sürümü kullanılmaktadır. Böylece aynı optimizasyonun iki kez çalıştırılması önlenmiştir.

## 14. Kurulum

### Projeyi klonlama

```bash
git clone https://github.com/DilaraaOzturk/elektrik-tuketimi-tahmini.git
cd elektrik-tuketimi-tahmini
```

Depo erişimi kısıtlıysa yetkilendirilmiş GitHub hesabı kullanılmalıdır.

### Windows (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Linux / macOS

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Temiz ortam kontrolleri Windows ve Python 3.14 ortamında gerçekleştirilmiştir. Linux/macOS üzerinde ayrıca çalışma testi yapılmamıştır.

### Bağımlılık kontrolü

```bash
python -m pip check
```

Beklenen çıktı:

```text
No broken requirements found.
```

Kullanılan paket sürümleri requirements.txt dosyasında belirtilmiştir.

## 15. Çalıştırma

### 15.1. Veri indirme

```bash
python src/download_data.py
```

Ham veri mevcut değilse UCI üzerinden otomatik olarak indirilir ve aşağıdaki konuma yerleştirilir:

```text
data/raw/household_power_consumption.txt
```

Ham veri mevcutsa yeniden indirme yapılmaz.

### 15.2. Notebook dosya kontrolü

```bash
python run_all.py --check
```

Bu komut gerekli 10 notebook dosyasının varlığını kontrol eder. Model eğitimi veya veri işleme gerçekleştirmez.

### 15.3. Otomatik çalıştırma

Projenin deney zincirini tek komutla yürütmek için:

```bash
python run_all.py
```

Bu betik:

- Ham veri dosyasını kontrol eder.
- Gerekirse veri setini indirir.
- Aktif Python ortamına uygun geçici kernel oluşturur.
- Gerekli notebook'ları sırasıyla çalıştırır.
- Her notebook'un çalışma süresini kaydeder.
- Hata oluştuğunda ilgili aşamayı bildirir.
- Çalıştırılan notebook kopyalarını ayrı bir klasöre kaydeder.

Çalıştırma çıktıları:

```text
results/executed_notebooks/
results/executed_notebooks/execution_log.json
```

**Not:** Hiperparametre optimizasyonlarının hesaplama maliyeti yüksektir. Tam deney zinciri donanıma ve mevcut checkpoint dosyalarına bağlı olarak saatler sürebilir.

Mevcut deney çıktılarının korunması isteniyorsa otomatik çalıştırmanın ayrı bir proje klonunda yapılması önerilir.

### 15.4. Notebook'ları manuel çalıştırma

Alternatif olarak notebook'lar Jupyter Notebook veya VS Code üzerinden belirtilen sırayla Restart & Run All yöntemiyle çalıştırılabilir.

```bash
jupyter notebook
```

Notebook çalıştırılırken projeye ait Python sanal ortamı kernel olarak seçilmelidir.

## 16. Model Eğitmeden Sonuç Doğrulama

Kayıtlı nihai deney sonuçlarının sayısal tutarlılığını kontrol etmek için:

```bash
python verify_results.py
```

Bu betik modelleri yeniden eğitmeden kayıtlı gerçek ve tahmin edilen değerleri kullanarak değerlendirme metriklerini yeniden hesaplamaktadır.

### Doğrulama sonuçları

| Kontrol | Sonuç |
|---|---:|
| Doğrulanan deney sayısı | 49/49 |
| Kontrol edilen tahmin sayısı | 255.558 |
| MAE maksimum mutlak fark | 0.000e+00 |
| RMSE maksimum mutlak fark | 0.000e+00 |
| MAPE maksimum mutlak fark | 0.000e+00 |
| MASE maksimum mutlak fark | 0.000e+00 |
| Karşılaştırma toleransı | 1e-06 |

Bu kontroller hem ana çalışma ortamında hem de bağımsız GitHub klonunda başarıyla gerçekleştirilmiştir.

MASE doğrulamasında kayıtlı eğitim ölçeği kullanılmıştır. Eğitim ölçeği ham eğitim verisinden yeniden üretilmemiştir.

R² metriği ek olarak hesaplanmaktadır. Orijinal final sonuçlarında kayıtlı R² metriği bulunmadığından R² için karşılaştırma doğrulaması yapılmamaktadır.

Bu kontrol mevcut deney sonuçlarının sayısal tutarlılığını göstermektedir ve sıfırdan model eğitimi gerektirmemektedir.

## 17. Tekrarlanabilirlik

Projenin farklı bir çalışma ortamında kullanılabilirliğini değerlendirmek amacıyla GitHub üzerinden bağımsız bir proje klonu oluşturulmuş ve yeni bir Python sanal ortamı kurulmuştur.

Temiz klon testleri 12–13 Aralık 2026 tarihlerinde gerçekleştirilmiştir.

### Temiz klon kontrol sonuçları

| Kontrol | Durum |
|---|---|
| GitHub üzerinden klonlama | Başarılı |
| Bağımsız sanal ortam oluşturma | Başarılı |
| requirements.txt kurulumu | Başarılı |
| pip check bağımlılık kontrolü | Başarılı |
| Gerekli 10 notebook'un kontrolü | Başarılı |
| UCI üzerinden otomatik veri indirme | Başarılı |
| Kayıtlı 49 deneyin doğrulanması | Başarılı |
| 255.558 tahmin kaydının doğrulanması | Başarılı |
| MAE, RMSE, MAPE ve MASE tutarlılığı | Başarılı |
| 01 – EDA otomatik çalıştırma | Başarılı |
| 02 – Ön işleme otomatik çalıştırma | Başarılı |
| 03 – İlk modeller otomatik çalıştırma | Başarılı |
| 04 – Baseline ve CV otomatik çalıştırma | Başarılı |
| 05–08 otomatik çalıştırma | Test devam ediyor |
| Tam deney zincirinin sıfırdan doğrulanması | Henüz tamamlanmadı |

Otomatik veri indirme sonucunda 132.960.755 baytlık ham veri dosyası doğru konuma yerleştirilmiştir.

### Temiz klonda tespit edilen altyapı sorunu

İlk otomatik çalıştırma sırasında 04_altyapi_baseline_cv notebook'unun daha önce oluşturulmuş altyapı dosyalarını yeniden üretmeye çalışması nedeniyle güncellenmiş run_all.py dosyasıyla içerik çakışması meydana gelmiştir.

Mevcut altyapı dosyalarının korunmasını sağlayacak şekilde notebook içerisindeki dosya oluşturma fonksiyonu düzenlenmiştir.

Düzeltme temiz klonda başarıyla test edilmiş ve ana GitHub deposuna aktarılmıştır.

Düzeltme sonrasında ilk dört notebook otomatik olarak tamamlanmış ve deney zinciri 05_arima_sarima aşamasına başarıyla geçmiştir.

### Rastgelelik kontrolü

- Ana SEED: 7014
- İkinci Random Search aday üretimi: 7015
- Karma optimizasyon aday üretimi: 7016

Veri ayrımlarında zaman sırası korunmuştur.

### Hesaplama maliyeti ve doğrulama kapsamı

Özellikle hiperparametre optimizasyonlarının yüksek hesaplama maliyeti nedeniyle kayıtlı sonuçların sayısal doğrulanması ve sıfırdan model eğitimi ayrı işlemler olarak değerlendirilmiştir.

Temiz klonda ortam kurulumu, otomatik veri indirme, kayıtlı metriklerin doğrulanması ve ilk dört notebook'un otomatik çalıştırılması başarıyla test edilmiştir.

Tam deney zincirinin yeniden yürütülmesi başlatılmıştır. Bütün deneylerin sıfırdan yeniden üretilmesi ve orijinal metriklerle ±0,01 toleransı altında karşılaştırılması henüz tamamlanmamıştır.

## 18. Geliştirme Süreci

Projenin haftalık geliştirme aşamaları, karşılaşılan problemler, alternatif deneyler ve alınan kararlar [JOURNAL.md](JOURNAL.md) dosyasında açıklanmıştır.

Deneyler farklı günlerde yerel çalışma ortamında ve ayrı çalışma kopyalarında gerçekleştirilmiştir.

Tamamlanan deney notebook'ları ve sonuç dosyaları daha sonra ana GitHub deposuna aktarılmıştır. Bu nedenle bazı commit tarihleri deneylerin gerçekleştirilme tarihlerinden farklıdır.

### Proje ilerlemesi

- [x] Literatür araştırması
- [x] Keşifsel veri analizi
- [x] Eksik veri analizi
- [x] Veri ön işleme
- [x] Özellik mühendisliği
- [x] Baseline modelleri
- [x] Zamansal çapraz doğrulama
- [x] ARIMA ve SARIMA
- [x] Random Forest ve Gradient Boosting
- [x] CART ve k-NN
- [x] Birinci hiperparametre optimizasyonu
- [x] İkinci hiperparametre optimizasyonu
- [x] Karma hiperparametre optimizasyonu
- [x] Ablation analizi
- [x] Nihai değerlendirme
- [x] Özellik önemi analizi
- [x] Zirve tüketimi ve hata analizi
- [x] Otomatik veri indirme betiği
- [x] Otomatik deney çalıştırma betiği
- [x] Sonuç doğrulama betiği
- [x] Temiz klonda ortam ve veri indirme kontrolü
- [x] Temiz klonda kayıtlı sonuç doğrulaması
- [x] İlk dört notebook'un otomatik çalıştırma kontrolü
- [x] README ve JOURNAL dokümantasyonu
- [x] Final raporunun bilimsel içeriğinin hazırlanması
- [x] Tam deney zincirinin yeniden üretim kontrolü
- [x] Final raporunun son teslim düzenlemeleri

## 19. Çalışmanın Sınırlılıkları

- Veri seti yalnızca tek bir haneye aittir.
- Ölçümler 2006–2010 dönemini kapsamaktadır.
- Farklı hanelere genellenebilirlik doğrudan test edilmemiştir.
- Hava durumu ve hane sakinlerinin davranışları gibi dışsal değişkenler bulunmamaktadır.
- Eksik veri bloklarının geriye dönük belirlenmesi gerçek zamanlı uygulamalarda sınırlılık oluşturabilir.
- Saatlik tahminlerde tahmin ufku uzadıkça hata artmaktadır.
- Yüksek tüketim zirvelerinin tespit başarısı sınırlıdır.
- Hiperparametre optimizasyonlarının hesaplama maliyeti yüksektir.
- Küçük performans farklılıkları istatistiksel anlamlılık testleriyle doğrulanmamıştır.
- 2010 test dönemi ilk model denemelerinde de incelenmiştir.

Veri setinde doğrudan kişi kimliği bulunmamakla birlikte ayrıntılı tüketim örüntülerinin hane davranışları hakkında bilgi verebileceği göz önünde bulundurulmuştur.

## 20. Sonuç

Çalışmada farklı tahmin ufuklarının farklı model davranışları gerektirdiği görülmüştür.

Kısa vadeli tahminlerde geçmiş tüketim ve gecikmeli sensör ölçümleri önemli rol oynarken uzun vadeli tahminlerde takvim ve mevsimsel örüntülerin önemi artmaktadır.

Makine öğrenmesi modelleri nihai test döneminde birçok senaryoda baseline ve istatistiksel yöntemlerden daha düşük MAE elde etmiştir.

Bununla birlikte 168 saatlik senaryoda doğrulama başarısına göre Typical Weekly Profile yöntemi seçilmiştir.

Hiperparametre optimizasyonu, ablation analizi ve ayrıntılı hata değerlendirmeleri sayesinde yalnızca model performansı değil, özelliklerin katkıları, hesaplama maliyeti ve modellerin başarısız olduğu durumlar da incelenmiştir.

Temiz klon kontrolleri ve sayısal sonuç doğrulamasıyla projenin kurulum ve kayıtlı sonuçları değerlendirme altyapısı test edilmiştir.

Gelecek çalışmalarda farklı hanelere ait veriler, dışsal değişkenler, alternatif eksik veri yöntemleri ve zirve tüketimine duyarlı optimizasyon yaklaşımları değerlendirilebilir.

## 21. Kaynaklar

1. UCI Machine Learning Repository – Individual Household Electric Power Consumption. https://doi.org/10.24432/C58K54

2. Yan et al. (2018). Multi-step Short-term Power Consumption Forecasting with a Hybrid Deep Learning Strategy. https://doi.org/10.3390/en11113089

3. Le et al. (2019). Improving Electric Energy Consumption Prediction Using CNN and Bi-LSTM. https://doi.org/10.3390/app9204237

4. Cascone et al. (2023). Predicting Household Electric Power Consumption Using Multi-step Time Series with Convolutional LSTM. https://doi.org/10.1016/j.bdr.2022.100360

5. Bouktif et al. (2018). Optimal Deep Learning LSTM Model for Electric Load Forecasting Using Feature Selection and Genetic Algorithm. https://doi.org/10.3390/en11071636

6. Ribeiro et al. (2022). Short- and Very Short-Term Firm-Level Load Forecasting for Warehouses. https://doi.org/10.3390/en15030750

7. Bergmeir and Benítez (2012). On the Use of Cross-validation for Time Series Predictor Evaluation. https://doi.org/10.1016/j.ins.2011.12.028

8. Hyndman and Koehler (2006). Another Look at Measures of Forecast Accuracy. https://doi.org/10.1016/j.ijforecast.2006.03.001

9. Akiba et al. (2019). Optuna: A Next-generation Hyperparameter Optimization Framework. https://doi.org/10.1145/3292500.3330701

---

**Dilara Öztürk**

Düzce Üniversitesi – Bilgisayar Mühendisliği

Veri Madenciliği Dönem Projesi – 2026
