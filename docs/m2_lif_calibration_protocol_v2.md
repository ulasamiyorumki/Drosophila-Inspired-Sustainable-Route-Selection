# M2 LIF kalibrasyon protokolü v2 (rota verisi kullanılmadan)

**Protokol kilidi:** 14 Kasım 2026, ikinci kalibrasyon koşusundan önce.  
**Kapsam:** M2-v2 Aşama-6 PFL3 karşılaştırıcısı; sentetik, sabit heading-goal girdileri. Rota verisi kullanılmayacak.

## Hedef yanıt eğrisi

Kıyas eğrisi, projedeki analitik PFL3 modelinden (`PublishedPFLModel`, 16 sütun, 45° faz) üretilecek: her hata açısında `|PFL3_R − PFL3_L|`, kendi maksimumuna göre ölçeklenir. Böylece LIF yanıtı genel bir sinus varsayımına değil, projede C1 olarak kullanılan karşılaştırıcı mantığına uydurulur. İlk protokolde kullanılan `|sin(error)|` hedefi yalnızca ön incelemeydi; parametre seçmek için kullanılmadı ve ayrı dosyada saklandı.

## Önceden belirlenmiş kabul ve seçim kuralı

Hata açıları 0°–180° arasında 15° aralıklarla; ortak heading-goal yönü ayrıca 16 farklı azimut boyunca değiştirilecek.

1. **C1 eğrisine uyum:** Normalize LIF `|PFL3_R − PFL3_L|` eğrisi ile analitik C1 eğrisi arasında RMS-normalize RMSE `≤0.15`.
2. **Dönme değişmezliği:** Baş ve hedef birlikte döndürüldüğünde en büyük azimut dalgalanması `≤1%`.
3. **Ayna simetrisi:** `+δ` ve `−δ` yanıt büyüklükleri arasındaki en büyük fark `≤5%`.
4. **Uç noktalar:** 0° ve 180° yanıtları maksimum yanıtın `≤5%`’i.

Denenecek 27 ayar kombinasyonu, eşik `{0.75, 1.00, 1.25}`, `τ` `{15, 20, 25 ms}` ve PFL giriş kazancı `{0.75, 1.00, 1.25}` çarpanlarından oluşur. Diğer M2-v2 ayarları sabit kalır. Tüm eşikleri geçen adaylar içinden en düşük C1-eğri NRMSE seçilir; eşitlikte nominal ayara en yakın aday seçilir. Hiçbir aday geçmezse ayar seçilmez, M2-v2 değişmeden kalır. Hedef, ayar ızgarası ve geçiş eşikleri koşu öncesinde bu dosyada kilitlenmiştir.

## Sınır

Bu test yalnızca Aşama-6’nın sentetik açı yanıtını analitik C1’e göre kalibre eder. Rota başarısını veya biyolojik doğruluğu ölçmez. Önceki `|sin|` denemesi keşifsel ön incelemedir; ikinci protokolün eşiği/ızgarası başarısız ilk sonuçları iyileştirmek için değiştirilmedi, hedef eğrisi kaynak koddaki C1 karşılaştırıcısına bağlandı. İki deneme de hiçbir rota verisi kullanmaz.
