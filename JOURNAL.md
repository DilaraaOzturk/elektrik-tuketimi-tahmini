# Proje Geliştirme Günlüğü (JOURNAL)

**Proje:** Hane Elektrik Tüketimi Tahmini  
**Ders:** Veri Madenciliği  
**Hazırlayan:** Dilara Öztürk  
**Proje konusu:** 9  
**Ana SEED:** 7014

## Geliştirme Süreci Hakkında

Proje geliştirme sürecinde veri analizi, modelleme, hiperparametre optimizasyonu ve değerlendirme çalışmaları farklı günlerde yerel çalışma ortamında gerçekleştirilmiştir. Özellikle yüksek hesaplama maliyetine sahip deneyler, ana projeden ayrı bir çalışma kopyasında yürütülmüştür.

Tamamlanan notebook dosyaları ve deney çıktıları, sonuçların incelenmesinin ardından ana GitHub deposuna aktarılmıştır. Bu nedenle bazı GitHub commit tarihleri, deneylerin gerçekleştirildiği tarihlerden farklıdır.

Bu çalışma günlüğü, GitHub commit geçmişinin yanı sıra yerel geliştirme ve deney süreçlerini de kapsamaktadır.

## Hafta 1 – Problem Tanımı ve Literatür Araştırması

- Hane elektrik tüketimi tahmini problemi incelendi ve UCI Individual Household Electric Power Consumption veri seti seçildi.
- Elektrik tüketimi tahmini, zaman serisi modelleme ve makine öğrenmesi üzerine akademik çalışmalar incelendi.
- Farklı zaman ufuklarında tahmin yapılmasının model başarısı üzerindeki etkisinin araştırılmasına karar verildi.
- Proje klasör yapısı oluşturuldu ve ana rastgelelik değeri 7014 olarak belirlendi.

## Hafta 2 – Keşifsel Veri Analizi

- 01_eda.ipynb notebook'u hazırlanarak 2.075.259 dakikalık gözlem üzerinde veri analizi gerçekleştirildi.
- Eksik veri dağılımı, boşluk blokları, değişken korelasyonları ve tüketim örüntüleri incelendi.
- Global_active_power değişkeninin sağa çarpık dağılıma sahip olduğu ve günlük, haftalık ve yıllık mevsimsel örüntüler içerdiği gözlendi.
- Global_intensity ile hedef değişken arasındaki yaklaşık 0,999 korelasyon nedeniyle aynı zamana ait ölçümlerin tahmin girdisi olarak kullanılmamasına karar verildi.
- Eksik verilerin büyük bölümünün uzun süreli boşluklardan oluşması nedeniyle boşluk uzunluğuna duyarlı bir ön işleme yaklaşımı planlandı.

## Hafta 3 – Veri Ön İşleme ve İlk Model Denemeleri

- 02_onisleme.ipynb notebook'u hazırlanarak dakikalık veriler saatlik ve günlük zaman serilerine dönüştürüldü.
- Eksik veriler boşluk uzunluklarına göre ele alındı; uzun süreli boşlukların doldurulmamasına karar verildi.
- Gecikmeli ölçümler, hareketli pencere istatistikleri ve döngüsel takvim özellikleri oluşturuldu.
- Uzun hareketli pencere özelliklerinin kullanılabilir veri miktarını azaltması ve günlük hedef oluşturma kriterlerinin yetersiz kalması nedeniyle ön işleme kararları yeniden değerlendirildi.
- 03_model_denemesi.ipynb üzerinden Naive, Random Forest ve Gradient Boosting modelleri karşılaştırılarak ara rapor için ilk sonuçlar elde edildi.

## Hafta 4 – Zamansal Çapraz Doğrulama ve İstatistiksel Modeller

- 04_altyapi_baseline_cv.ipynb notebook'u hazırlanarak beş katlı genişleyen pencere çapraz doğrulama altyapısı oluşturuldu.
- Naive, Seasonal Naive ve Typical Weekly Profile yöntemleri farklı tahmin ufuklarında karşılaştırıldı.
- 05_arima_sarima.ipynb üzerinden ham veri ve log1p dönüşümlü ARIMA/SARIMA modelleri değerlendirildi.
- Model derecelerinin belirlenmesinde eğitim verileri üzerinde AIC ölçütünden yararlanıldı.
- İstatistiksel modellerin ve baseline yöntemlerinin başarısının tahmin ufkuna göre farklılaştığı gözlendi.

## Hafta 5 – Hiperparametre Optimizasyonu

- Random Forest, Gradient Boosting, CART ve k-NN modelleri için hiperparametre arama uzayları oluşturuldu.
- Birinci Random Search çalışmasında 7014, ikinci aday aramasında ise aday çeşitliliğini artırmak amacıyla 7015 rastgelelik değeri kullanıldı.
- İlk ve ikinci optimizasyon sonuçları karşılaştırılarak farklı aday kümelerinin model başarısı üzerindeki etkisi incelendi.
- Daha kapsamlı bir arama gerçekleştirmek amacıyla CART ve k-NN için grid araması, Random Forest ve Gradient Boosting için Optuna TPE ve rastgele aday üretimini birleştiren karma bir yaklaşım tasarlandı.
- İlk iki optimizasyonun yaklaşık 31,6 ve 50,8 dakika sürmesi nedeniyle daha kapsamlı deneylerde hesaplama maliyetinin de değerlendirilmesine karar verildi.

## Hafta 6 – Karma Optimizasyon ve Ablation Analizi

- Uzun süren karma optimizasyon deneylerinin kesinti durumunda tamamen baştan başlamasını önlemek amacıyla checkpoint destekli devam notebook'u hazırlandı.
- Karma optimizasyon yaklaşık 261 dakika sürdü ve elde edilen sonuçlar önceki Random Search deneyleriyle karşılaştırıldı.
- Daha yüksek hesaplama maliyetinin her model ve tahmin senaryosunda aynı oranda performans artışı sağlamadığı gözlendi.
- 07_ablation_analizi.ipynb notebook'u üzerinden toplam 72 ablation ve duyarlılık deneyi gerçekleştirilerek özellik gruplarının model performansına katkısı araştırıldı.
- Takvim özelliklerinin önemi, k-NN modellerinde standartlaştırmanın etkisi ve alternatif eksik veri doldurma yaklaşımı değerlendirildi.

## Hafta 7 – Nihai Değerlendirme ve Hata Analizi

- Çapraz doğrulama ve ablation sonuçlarına göre nihai modeller ve özellik kümeleri belirlendi.
- 08_final_degerlendirme.ipynb notebook'u üzerinden 49 deney gerçekleştirildi ve toplam 255.558 tahmin kaydı üretildi.
- MAE, RMSE, MAPE ve MASE metrikleri kullanılarak baseline, istatistiksel modeller ve makine öğrenmesi modelleri karşılaştırıldı.
- Permutation Feature Importance, hafta içi/hafta sonu hataları ve zirve tüketimi analizleri gerçekleştirildi.
- Uzun tahmin ufuklarında ve yüksek tüketim zirvelerinde modellerin zorlandığı gözlendi; bu durum çalışmanın sınırlılıkları kapsamında değerlendirildi.

## Son Aşama – Proje Teslimi ve Tekrarlanabilirlik

### 12–13 Aralık 2026

- Ayrı çalışma ortamında tamamlanan notebook'lar ve deney sonuçları ana GitHub deposuna aktarıldı. GitHub dosya boyutu sınırını aşan ablation tahmin dosyası yerel ortamda korunarak .gitignore kapsamına alındı.
- requirements.txt dosyası güncellendi, run_all.py betiği bütün gerekli deney aşamalarını kapsayacak şekilde düzenlendi ve verify_results.py doğrulama betiği hazırlandı.
- Ana proje ve temiz GitHub klonu üzerinde 49 deneyin 255.558 tahmin kaydı kontrol edildi; MAE, RMSE, MAPE ve MASE metriklerinde kayıtlı sonuçlarla maksimum mutlak fark 0,000 olarak bulundu.
- Temiz klonda bağımsız sanal ortam kurulumu, paket bağımlılıkları, otomatik veri indirme ve ilk dört notebook'un çalıştırılması kontrol edildi. 04 notebook'unda tespit edilen altyapı dosyası çakışması giderilerek güncel proje dosyalarının korunması sağlandı.
- Final raporu, deneysel bulgular, karşılaştırmalı tablolar, grafikler, matematiksel yöntem açıklamaları ve sınırlılıklar ile genişletildi; README dosyası nihai proje yapısına göre güncellendi.

## Güncel Tekrarlanabilirlik Durumu

- [x] Bağımsız GitHub klonu oluşturuldu.
- [x] Sanal ortam ve paket kurulumu tamamlandı.
- [x] Otomatik ham veri indirme işlemi doğrulandı.
- [x] Gerekli notebook dosyaları kontrol edildi.
- [x] Kayıtlı 49 deneyin metrikleri doğrulandı.
- [x] İlk üç notebook otomatik olarak yeniden çalıştırıldı.
- [x] 04 notebook'undaki dosya çakışması giderildi ve notebook yeniden çalıştırıldı.
- [x] Tam otomatik deney zincirinin yürütülmesi tamamlanacak.
- [x] Yeniden üretilen sonuçlar orijinal deney metrikleriyle karşılaştırılacak.
- [x] Tekrarlanabilirlik bulguları final raporuna eklenecek.

## Genel Değerlendirme

Proje geliştirme sürecinde yalnızca düşük tahmin hatası elde edilmesi değil, kullanılan yöntemlerin karşılaştırılması, özelliklerin model başarısına etkisinin anlaşılması, hesaplama maliyetinin değerlendirilmesi ve başarısız deneylerden çıkarımlar yapılması hedeflenmiştir.

Deneylerin sonuçları doğrultusunda veri ön işleme, model seçimi ve hiperparametre optimizasyonu aşamalarında çeşitli değişiklikler gerçekleştirilmiştir. Projenin son aşamasında kodların farklı bir çalışma ortamında kullanılabilirliği ve kayıtlı sonuçların sayısal tutarlılığı kontrol edilmiştir.
