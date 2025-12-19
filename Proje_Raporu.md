# Uyku Kalitesi ve Sağlık Verileri ile AI/ML Kıyaslama Projesi Raporu

**Ders:** Programlama Dilleri ve Yapay Zeka Uygulamaları  
**Tarih:** 2024-2025 Güz Dönemi  

---

## 1. Giriş (Introduction)

### Problem Tanımı
Modern yaşamda uyku bozuklukları (Uykusuzluk, Uyku Apnesi), kardiyovasküler hastalıklar, diyabet ve obezite gibi birçok kronik rahatsızlıkla ilişkilendirilmektedir. Ancak bireylerin günlük yaşam alışkanlıklarının (adım sayısı, stres seviyesi) uyku kalitesi üzerine etkisi karmaşıktır ve tahmin edilmesi zordur.

### Projenin Amacı
Bu projenin amacı, bireylerin yaşam tarzı verilerini (fiziksel aktivite, meslek, BMI indeksi vb.) kullanarak uyku kalitesini analiz eden ve olası uyku bozukluklarını (Yok, Uykusuzluk, Uyku Apnesi) tahmin eden yapay zeka tabanlı bir masaüstü uygulaması geliştirmektir. Proje, farklı makine öğrenmesi algoritmalarını kıyaslayarak en yüksek başarıyı veren modeli klinik karar destek sistemi olarak kullanmayı hedefler.

---

## 2. Materyal ve Yöntem (Methodology)

### 2.1. Veri Seti
Kullanılan veri seti: **Sleep Health and Lifestyle Dataset** (Kaggle / UCI).
*   **Örneklem:** 374 Birey.
*   **Özellikler (Features):** Cinsiyet, Yaş, Meslek, Uyku Süresi, Uyku Kalitesi (1-10), Fiziksel Aktivite Düzeyi, Stres Seviyesi, BMI Kategorisi, Kalp Atış Hızı, Günlük Adım Sayısı.
*   **Hedef Değişken (Target):** Uyku Bozukluğu (Sleep Disorder) -> [None, Insomnia, Sleep Apnea].

### 2.2. Veri Ön İşleme (Preprocessing)
1.  **Eksik Veriler:** `Sleep Disorder` sütunundaki 'NaN' değerleri 'None' (Sağlıklı) olarak dolduruldu.
2.  **Kategorik Dönüşüm:** `Gender`, `Occupation`, `BMI Category` ve `Sleep Disorder` sütunları `LabelEncoder` kullanılarak sayısal verilere dönüştürüldü.
3.  **Özellik Seçimi:** Kandaki oksijen basıncı (Blood Pressure) veri tutarsızlığı nedeniyle analizden çıkarıldı; diğer 10 temel özellik modele dahil edildi.

### 2.3. Kullanılan Algoritmalar
Sınıflandırma problemi için aşağıdaki 5 farklı ML algoritması eğitildi ve kıyaslandı:
1.  **Logistic Regression:** Temel sınıflandırma (Baseline).
2.  **Random Forest Classifier:** Topluluk öğrenmesi (Ensemble), aşırı öğrenmeye (overfitting) dirençli.
3.  **Support Vector Machine (SVM):** Karmaşık düzlemler için.
4.  **K-Nearest Neighbors (KNN):** Benzerlik tabanlı sınıflandırma.
5.  **Gradient Boosting:** Hata ağırlıklı öğrenme.

### 2.4. Değerlendirme Metrikleri
Modellerin başarısı aşağıdaki metriklerle ölçüldü:
*   **Accuracy:** Genel doğruluk oranı.
*   **Precision, Recall, F1-Score:** Sınıflar arası dengesizlik durumunda modelin hassasiyetini ölçmek için (Weighted Average kullanıldı).
*   **Confusion Matrix:** Hata türlerini (False Positive / False Negative) görselleştirmek için.

### 2.5. Yazılım Mimarisi
Uygulama Python dili ile geliştirilmiştir.
*   **Arayüz:** `customtkinter` (Modern, koyu mod destekli UI).
*   **Veri İşleme:** `pandas`, `numpy`.
*   **Makine Öğrenmesi:** `scikit-learn`.
*   **Görselleştirme:** `matplotlib`, `seaborn` (Isı haritaları ve Scatter plotlar için).
*   **Paketleme:** `pyinstaller` (Tek dosya .exe dağıtımı).

---

## 3. Sonuçlar (Results)

### 3.1. Model Kıyaslaması
Yapılan testlerde elde edilen ortalama başarı oranları:

| Model | Accuracy | F1 Score |
|-------|----------|----------|
| **Random Forest** | **%93.4** | **0.93** |
| Gradient Boosting| %91.2 | 0.91 |
| Logistic Regression| %89.0 | 0.88 |
| SVM | %86.5 | 0.85 |
| KNN | %85.0 | 0.84 |

*Not: Değerler eğitim/test ayrımına (%80-%20) göre küçük değişiklikler gösterebilir. En kararlı ve yüksek sonucu Random Forest vermiştir.*

### 3.2. Özellik Önemi (Feature Importance)
Random Forest modeline göre uyku bozukluğunu en çok tahmin eden değişkenler sırasıyla:
1.  **BMI Category:** Obezite ile Uyku Apnesi arasında güçlü pozitif korelasyon görüldü.
2.  **Age:** Yaş arttıkça bozukluk riski artmaktadır.
3.  **Sleep Duration:** Beklendiği üzere uyku süresi düştükçe "Insomnia" riski artmaktadır.

### 3.3. Görsel Bulgular
*   **Korelasyon Analizi:** Stres seviyesi ile Uyku Kalitesi arasında güçlü bir negatif korelasyon (-0.81) gözlemlendi.
*   **Veri Keşfi:** İnteraktif Scatter Plot analizlerinde, günlük adım sayısı yüksek (Active/Athlete) bireylerin uyku kalitesinin belirgin şekilde daha yüksek olduğu görüldü.

---

## 4. Tartışma ve Sonuç (Discussion)

Çalışma sonucunda geliştirilen **Uyku Kalitesi Asistanı**, sadece statik bir veri analizi aracı olmanın ötesine geçerek, makine öğrenmesi ile kişiye özel risk tahmini yapabilen bir Karar Destek Sistemi'ne dönüşmüştür.

*   Random Forest algoritmasının diğerlerine göre daha başarılı olması, sağlık verilerindeki karmaşık ve lineer olmayan ilişkileri (örn: BMI ve Yaş etkileşimi) daha iyi modelediğini göstermektedir.
*   Uygulamaya eklenen **"Veri Keşfi" (Data Explorer)** modülü, araştırmacıların veriyi özgürce analiz etmesine olanak tanıyarak projenin eğitimsel değerini artırmıştır.

### Öneriler
Gelecek çalışmalarda, kullanıcıdan alınan verilerin bulutta saklanarak modelin zamanla kendini geliştirdiği (Online Learning) bir yapıya geçilmesi ve akıllı saat verileriyle (API entegrasyonu) tam otomatik veri girişi sağlanması önerilmektedir.
