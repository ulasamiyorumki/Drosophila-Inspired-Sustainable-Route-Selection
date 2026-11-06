# Modelleme Varsayımları, Parametre Kütüğü ve Sınırlar (Modeling Assumptions, Parameter Registry, and Limitations)

> **Proje Sahibi ve Bilimsel Kural İlkesi:** 
> - Birincil modelimiz (**M1**), *Drosophila melanogaster* merkezi kompleks (CX) yönelim–hedef direksiyon devresinden (**E-PG + FC2 → PFL3 L/R**) esinlenen ve kısıtlanan hesaplamalı bir SNN modelidir. 
> - **Modelin doğası:** "Meyve sinekleri karayolu rotası seçer" şeklinde bir iddiada bulunulmaz; biyolojik pusula ve hedef takip ilkelerinin insan karayolu rota seçimi problemine aktarıldığı açıkça beyan edilir.
> - **Maliyet bağımsızlığı:** Mesafe, seyahat süresi ve CO₂ emisyonu **M1 modeline girdi veya maliyet ağırlığı olarak ASLA verilmez**. CO₂ yalnızca bir değerlendirme metriğidir.
> - **Tarafsızlık:** Başarı kriteri "M1 geleneksel yöntemleri yendi" değildir; devrenin published fizyolojik davranışları sergileyip sergilemediği ve kararlarının geometrik açı hatası kuralından ($B_5$) fark yaratıp yaratmadığının dürüstçe raporlanmasıdır.

---

## 1. Temel Modelleme Sorusu ve Deney Çerçevesi

Modelimiz şu temel araştırma sorusuna yanıt arar:
> **Önceden belirlenmiş alternatif karayolu rotaları verildiğinde, Drosophila CX yönelim–hedef direksiyon devresi ($M_1$) hangi rotayı seçer; bu seçim nöronsuz geometrik açı hatası kuralından ($B_5$) ve geleneksel optimizasyonlardan ($B_1$ En Kısa, $B_2$ En Hızlı) nasıl farklılaşır?**

### Model Hiyerarşisi
1. **$M_1$ (Birincil Model - CX Steering SNN):** Segment yönelim açısı ($\theta_i$), hedefin anlık azimut açısı ($g_i$) ve segment süresi ($\Delta t_i$) girdileriyle çalışır. Kümülatif dönüş eforunu ($\text{Effort} = \frac{1}{T}\sum |s(t)|\Delta t$) minimize eden rotayı seçer.
2. **$M_0$ (Yapay Karşılaştırma Modeli):** Mesafe, süre ve CO₂ maliyetlerinin doğrusal ağırlıklandırıldığı LIF + WTA devresidir.
3. **Nöronsuz Karşılaştırma Yöntemleri (Baselines):**
   - $B_1$: En Kısa Yol (Min mesafe)
   - $B_2$: En Hızlı Yol (Min süre)
   - $B_3$: En Düşük CO₂ (Min emisyon)
   - $B_4$: Rastgele Seçim (RNG seed)
   - $B_5$: Geometrik Açı Hatası Kuralı ($\sum |\Delta\theta_i|\Delta t_i$)
   - $B_6$: Minimum Toplam Mutlak Dönüş ($\sum |\Delta\theta_i|$)
   - $B_7$: Minimum Dönüş Yoğunluğu ($\text{deg/km}$)
   - $B_8$: Sabit Hedef Açı Hatası (Rotanın başlangıcından hedefe sabit vektör $G_0$)

---

## 2. Biyolojik Devre Parametre Kütüğü (Source/Model/config/m1_parameters.json)

Tüm parametreler dondurulmuş olup kaynak etiketleri açıkça belirtilmiştir:

| Parametre | Değer | Birim | Etiket | Kaynak / Açıklama |
|---|---|---|---|---|
| `v_rest` | -70.0 | mV | `literature` | Gouwens & Wilson (2009) J Neurophysiol (Drosophila projection/central neurons) |
| `v_thresh` | -45.0 | mV | `literature` | Gouwens & Wilson (2009); Turner-Evans et al. (2020) |
| `v_reset` | -65.0 | mV | `literature` | Gouwens & Wilson (2009) |
| `tau_m` | 20.0 | ms | `literature` | Suver et al. (2019) Current Biology |
| `refractory_period` | 2.0 | ms | `literature` | Gouwens & Wilson (2009) |
| `pfl3_phase_shift` | 0.785398 ($\pi/4$) | rad ($45^\circ$) | `literature` | Westeinde et al. (2024) Nature; Green et al. (2017) |
| `pfl2_phase_shift` | 3.141593 ($\pi$) | rad ($180^\circ$) | `literature` | Westeinde et al. (2024) Nature |
| `w_epg_pfl3` | 0.5 | dimensionless | `assumption` | Target-normalized synaptic weight matrix scaling |
| `w_fc2_pfl3` | 0.5 | dimensionless | `assumption` | Target-normalized synaptic weight matrix scaling |
| `weight_normalization`| `target_normalized`| text | `assumption` | Sinaps sayıları anatomik temas sayısıdır; hedef nöron başına L1 normalize edilir. |

---

## 3. Konnektom Doğrulama Durumu (Janelia Male CNS v1.0, Query: 2026-11-04)

EM konnektomunda doğrulanmış anatomik bağlantılar ve durumları:

| Kenar ID | Kaynak Nöron | Hedef Nöron | Doğrulanan Hücre Çifti | Toplam Sinaps | Durum | Literatür & İşlev Açıklaması |
|---|---|---|---|---|---|---|
| **E5** | PFNa, PFNd, PFNm, PFNp, PFNv | hΔB | 568 | 24,522 | **Doğrulandı** | Vektör koordinat dönüşümü [Lu et al. 2022 Nature] |
| **E6** | E-PG | PFL3 | 113 | 1,182 | **Doğrulandı** | Pusula (heading) -> Direksiyon girdisi [Westeinde et al. 2024 Nature] |
| **E7** | FC2A, FC2B, FC2C | PFL3 | 576 | 7,690 | **Doğrulandı** | Hedef vektörü -> Direksiyon girdisi [Mussells Pires et al. 2024 Nature] |
| **E8** | hΔB | PFL3 | 10 | 32 | **Doğrulandı (Anatomik)** | **Açık Madde (Open Item):** Anatomik sinaps mevcuttur [Hulse et al. 2021 eLife]. Ancak fonksiyonel direksiyondaki rolü ve işareti henüz fizyolojik olarak kanıtlanmamıştır. |
| **E9** | PFL3 | DNa02 | 24 | 736 | **Doğrulandı** | İnen motor komutu (descending premotor) [Rayshubskiy et al. 2024/2025 eLife] |

---

## 4. Açık Maddeler (Open Items) ve Bilimsel Çekinceler

1. **E8 Literatür Fonksiyonel Doğrulaması:** 
   - Hulse et al. (2021) ve neuPrint veritabanında hΔB → PFL3 arasında 32 sinaps doğrulanmıştır. Ancak hΔB'nin yönelim devresindeki fizyolojik rolü henüz Westeinde et al. (2024) tarafından PFL3 için tam karakterize edilmemiştir. Modelde opsiyonel bırakılmıştır.
2. **CO₂ Hız-Emisyon Eğrisi (Placeholder Durumu):**
   - Rota motoru üzerindeki yakıt/CO₂ tahmini, literatür temelli doğrulanmış bir U-eğrisi ampirik tablosu sağlanana kadar yer tutucu (placeholder) varsayımdır. IE1 (Endüstri Mühendisliği) onaylı COPERT tablosu gelene kadar CO₂ optimizasyon iddiasında bulunulamaz.
3. **PFL3 ±45° Faz Kayması (BIO2 Onayı):**
   - Westeinde et al. (2024) Şekil 2 ve 3'teki anatomik kolon kayması $\pm 45^\circ$ ($\pm \pi/4$) faz farkını desteklemektedir. Biyoloji ekibiyle bu değer nihai raporda resmileştirilecektir.

---

## 5. Senaryo Hijyeni ve Veri Kümesi Seçimi

- **38'den 32 Senaryoya İndirgeme Gerekçesi:**
  - ORS geocoding eşleşmelerinde bazı yer adları şehir merkezi çakışması yaratarak kuşuçuşu mesafesi 2 km'nin altında anlamsız test çiftleri üretmiştir (Örn: Eski S04 "Kızılay → Çayyolu" koordinat hatası nedeniyle $d_{\text{straight}} = 0.354\text{ km}$ çıkmıştır).
  - Bilimsel titizlik gereği kuşuçuşu mesafesi $d_{\text{straight}} < 2.0\text{ km}$ olan tüm çiftler çıkarılmış, tam 32 doğrulanmış, koordinatları sabitlenmiş senaryo dondurulmuştur ($d_{\text{straight}}$ aralığı: $3,45\text{ km} - 46,58\text{ km}$, önceki rapordaki 451 km ifadesi 45,1/46,58 km için sehven yazılmış bir yazım hatasıdır).
  - 32 senaryo içerisinde 7 adet yüksek dolambaçlı ($I = d/d_{\text{straight}} > 2.0$) körfez ve boğaz geçiş senaryosu bulunmaktadır.
  - **Materyallik Eşiği Notu:** Raporda kullanılan $\ge \%1,0$ eşiği, Endüstri Mühendisliği ekibinden ampirik operasyonel eşikler gelene kadar kullanılan **geçici bir yer tutucudur (placeholder)**.

---

## 6. Tarafsız Benchmark Bulguları (CSV'lerden Doğrudan Çıkarılan Sayılar)

### Kohort Bazında Uyum Oranları ($N=32$)
| Kohort | Senaryo Sayısı | $C_1 \text{ vs } B_5$ (Geom) | $C_1 \text{ vs } B_1$ (Kısa) | $C_1 \text{ vs } B_2$ (Hızlı) | $B_1 \text{ vs } B_5$ | $C_3 \text{ vs } B_8$ (Fixed) | Efor = Min Dolambaç | Süre vs Mesafe Eforu |
|---|---|---|---|---|---|---|---|---|
| **Tüm Senaryolar** | 32 | **29/32 (%90.6)** | 27/32 (%84.4) | 21/32 (%65.6) | 27/32 (%84.4) | 27/32 (%84.4) | 27/32 (%84.4) | 30/32 (%93.8) |
| **Ödünleşim ($B_1 \ne B_2$)** | 11 | **10/11 (%90.9)** | 8/11 (%72.7) | 2/11 (%18.2) | 7/11 (%63.6) | 9/11 (%81.8) | 8/11 (%72.7) | 10/11 (%90.9) |
| **Ödünleşimsiz ($B_1 = B_2$)**| 21 | **19/21 (%90.5)** | 19/21 (%90.5) | 19/21 (%90.5) | 20/21 (%95.2) | 18/21 (%85.7) | 19/21 (%90.5) | 20/21 (%95.2) |

### Anatomik Konnektom Modeli ($C_4$) ve Nitel T2 Doğrulaması
- İlk $C_4$ testi nöronları numerik `bodyId` sırasına göre dizdiği için **geçersiz bir testti** (sağ/sol yön ters çıkıyordu).
- Yeniden kurulan anatomik modelde:
  - E-PG hücreleri PB glomeruluslarına ($L1..L8, R1..R8$) göre açılandırılmıştır [Green et al. 2017].
  - FC2 hücreleri FB kolonlarına ($C1..C9$) göre açılandırılmıştır [Mussells Pires et al. 2024].
  - PFL3 çapraz projeksiyonu (PFL3_L $\rightarrow$ DNa02_R, PFL3_R $\rightarrow$ DNa02_L) neuPrint ve literatür [Rayshubskiy et al. 2024/2025] ile doğrulanmıştır.
- **T2 Nitel Testleri:** PFL3-R tepe ($-73,0^\circ$, GEÇTİ), PFL3-L ayna tepe ($+74,0^\circ$, GEÇTİ), $0^\circ$ ve $180^\circ$ sıfırlanma (GEÇTİ), yöneliş işareti $s(-45^\circ) = +0,213 > 0$ (GEÇTİ).

### Baz Çizgiler Karşılaştırması ($C_2, C_4, C_7$ vs Baselines, $N=32$)
| Model | $B_5$ (Statik Geom) | $B_{5\text{-int}}$ (Entegre $\sigma=0$) | $B_6$ (Min Dönüş) | $B_7$ (Dönüş Yoğunluğu) | $B_8$ (Sabit Hedef) |
|---|---|---|---|---|---|
| **$C_2$ (Dinamik Atraktör, $\sigma=0$)** | 29/32 (%90,6) | 29/32 (%90,6) | 17/32 (%53,1) | 12/32 (%37,5) | 25/32 (%78,1) |
| **$C_4$ (Anatomik Konnektom)** | 12/32 (%37,5) | 12/32 (%37,5) | 16/32 (%50,0) | 16/32 (%50,0) | 10/32 (%31,2) |
| **$C_7$ (Uyum Readout)** | 14/32 (%43,8) | 14/32 (%43,8) | 18/32 (%56,2) | **21/32 (%65,6)** | 16/32 (%50,0) |

*Açıklama:* $C_7$ kuralı rota bazında dönüş yoğunluğu en düşük ($B_7$, %65,6) ve toplam dönüşü en az ($B_6$, %56,2) olan düz karayollarını tercih etmektedir.

### Karıştırma Kontrolü Permütasyon Analizi (Anatomik Fazlar Üzerinde 200 Tohum)
- Anatomik $C_4$'ün $B_5$ uyumu: **12/32 (%37,5)**.
- 200 tohumlu derece-koruyan karıştırma dağılımı: Ortalama = 16,52/32 (%51,6), Std = 3,14, Min-Max = [8, 24].
- Permütasyon p-değeri: **$p = 0,9450$**.
- Üniform rastgele seçim beklentisi ($B_4$): **14,00/32 (%43,8)**.

### LIF Spiking SNN vs Oran (Rate) Modeli Karşılaştırması ($N=32$)
- Tüm 32 senaryo `SpikingPFLModel` (LIF: $v_{\text{rest}}=-70$, $v_{\text{thresh}}=-45$, $v_{\text{reset}}=-65\text{ mV}$, $\tau_m=20\text{ ms}$, refrakter=$2\text{ ms}$; tümü `assumption`) üzerinde çalıştırılmıştır.
- **LIF ile Oran Modeli Seçim Uyumu: 31/32 (%96,9)**. Yalnızca tek bir sınır senaryoda (S04) karar farklılaşmıştır.

---

## 7. Sonuç ve Dürüst Bilimsel Değerlendirme (7 Maddelik Teknik Denetim)

### 1. Konnektom Ayar Eğrisi (|s| vs Hata) ve Marjin Ayrıştırması
- **Ayar Eğrisi (`steering_magnitude_tuning_curves.csv`):**
  - Elle kurulan $C_1$, $\pm 68,0^\circ$'de tepe yapmakta (maks $|s|=3,152$), $0^\circ$ ve $180^\circ$'de sıfırlanmaktadır.
  - Anatomik $C_4$, $+74,0^\circ$ (Sol, $|s|=0,256$) ve $-73,0^\circ$ (Sağ, $|s|=0,213$)'de tepe yapmakta, $0^\circ$ ve $180^\circ$'de sıfırlanmaktadır.
  - **Allosentrik Anizotropi:** $C_4$'ün en kritik sorunu, yönelim hatası sıfır ($\text{error}=0$) iken bile pusula yönü döndürüldüğünde $-0,228$ ile $+0,225$ arasında yalancı direksiyon üretmesidir. Çünkü eldeki konnektom kesiti iki yarıküreyi homojen kapsamamaktadır.
  - **T2 Nitel Durumu:** $C_4$ P1–P3 testlerini geçer; P4 başarısızdır (PFL2 alt devrede yoktur); P5 başarısızdır (toplam PFL3 aktivitesi $0^\circ$ yerine $\pm 73^\circ$'de çift tepe vermektedir).
- **Marjin Dilimleri (`c1_c4_b5_detailed_margins.csv`):**
  - Düşük $B_5$ Marjini (< %15): $C_1 = 10/11$ (%90,9), $C_4 = 5/11$ (%45,5)
  - Orta $B_5$ Marjini (%15 - %35): $C_1 = 10/10$ (%100,0), $C_4 = 5/10$ (%50,0)
  - Yüksek $B_5$ Marjini (> %35): $C_1 = 9/11$ (%81,8), **$C_4 = 2/11$ (%18,2)!**
  - Adaylar arasındaki geometrik fark açıldıkça $C_4$ ters yönde karar vermektedir; çünkü $180^\circ$ sıfırlanması ve rotasyonel eşitsizlik, aşırı sapan rotalardaki düz segmentleri ödüllendirmektedir.

### 2. PFL3 Faz Kayması Parametre Dayanıklılığı (`c1_phase_shift_sensitivity.csv`)
- $\Delta\phi \in \{30^\circ, 45^\circ, 60^\circ, 73^\circ, 90^\circ\}$ faz kaymalarında $C_1$'in $B_5$ uyumu:
  - $30^\circ$: 29/32 (%90,6), $45^\circ$: 29/32 (%90,6), $60^\circ$: 29/32 (%90,6), $73^\circ$: 29/32 (%90,6), $90^\circ$: 30/32 (%93,8).
  - $C_1 \approx B_5$ eşdeğerliği faz kayması parametresine karşı son derece dayanıklıdır.

### 3. Gürültü Ölçeği ve Analitik Rastgele Seçim Tabanı (`c2_vs_b5int_identical_noise_comparison.csv`)
- $\sigma_{\text{drift}}$ birimi $\text{rad}/\sqrt{\text{s}}$'dir. Ortalama rota süresi $T = 1717,0\text{ s}$ (28,6 dk) boyunca biriken beklenen yön hatası $\mathbb{E}[|\Delta\theta_{\text{end}}|] = \sigma \sqrt{T} \cdot \frac{180}{\pi}$ formülüyle hesaplanır.
- $\sigma = 0,05$ değerinde beklenen sapma $118,7^\circ$'ye ulaştığı için kararlar rastgeleye döner.
- 2 adaylı senaryolarda rastgele seçim tutarlılık beklentisi $E[K] = \%62,3$, 3 adaylılarda $E[K] = \%49,2$, senaryo ağırlıklı taban **%57,4**'tür. $\sigma=0,05$'te $C_2$ $K=\%57,5$, $B_{5\text{-int}}$ $K=\%59,4$ ile tam bu analitik tabana oturmaktadır.

### 4. $\sigma=0$'da $C_2 / C_1$'in $B_5$'ten Ayrıştığı 3 Senaryo (`c2_zero_noise_divergent_scenarios.csv`)
- Gürültüsüz ortamda $C_1$ ve $C_2$, $B_5$'ten yalnızca S06, S11 ve S17'de ayrışır.
- **Atraktör Gecikmesi Sıfırdır:** Sürekli entegrasyonda ortalama atraktör gecikmesi $0,0^\circ$'dir. Ayrışmanın sebebi atraktör gecikmesi değildir.
- **Gerçek Neden: $180^\circ$ Yalancı Sıfırlanma (False Nulling):**
  - S06: R3 rotası süresinin %14,1'ini hedefin tersine giderek ($146,3^\circ$ hata) geçirir. Sinüs devresi ters yönü sıfırladığı için R3'ün eforunu 1,3994'e düşürür ve $B_5$'in seçtiği R1 (efor 1,8977, hata 23,73°) yerine R3'ü seçer.
  - S11: R2 rotası %14,1 süreyle $174,9^\circ$ açıyla ters gider; $|s|=0,16$'ya düşer. Devre R2'yi (efor 1,5827) R1'e (efor 1,9125) tercih eder.
  - S17: R3 rotası %9,7 süreyle $173,1^\circ$ açıyla ters gider ($|s|=0,22$). Devre R3'ü (0,8130), $B_5$'in seçtiği R2'ye (0,9249) tercih eder.
- **PFL2 Doğrulaması ($C_6$):** $180^\circ$ ceza terimi olan biyolojik PFL2 ($C_6$) devreye alındığında, S11 ve S17 derhal $B_5$'in seçimine (R1 ve R2) döner.

### 5. Literatür Doğrulama Konumları
- PB Glomerulus $\rightarrow$ Açı: Green et al. 2017 Nature, Şekil 1–3; Turner-Evans et al. 2020 Neuron, Şekil 2. (22,5° eşit aralık varsayımı `unverified assumption` olarak etiketlenmiştir).
- FB Kolon $\rightarrow$ Açı: Mussells Pires et al. 2024 Nature, Şekil 2 ve 4.
- PFL3 Çaprazlama & DNa02: Hulse et al. 2021 eLife, Şekil 39C, 73B, s. 77–79, 139–140; Rayshubskiy et al. 2020/2024 eLife, Şekil 2, 3, 6.

### 6. $C_7$'nin Karayolu Tercihinin Sayısal Kanıtı (`c7_speed_highway_analysis.csv`)
- Tüm 32 senaryoda $C_7$'nin seçtiği rotaların ortalama hızı **$53,63\text{ km/h}$**, en kısa rota $B_1$'in ortalama hızı ise **$50,62\text{ km/h}$**'dir ($+3,01\text{ km/h}$ daha hızlı).
- $C_7$'nin otoyol mesafe payı **%35,82**, $B_1$'in ise **%30,78**'dir ($+\%5,04$).
- Ödünleşim senaryolarında ($N=11$, En Kısa $\ne$ En Hızlı): $C_7$, en hızlı rotayı ($B_2$) **7 / 11 (%63,6)** oranında seçerken, en kısa rotayı ($B_1$) yalnızca **4 / 11 (%36,4)** oranında seçmiştir.
- $C_7$ hızı ödünleşimde $51,71\text{ km/h}$ vs $B_1$ $48,25\text{ km/h}$'dir. Bu bulgu, $C_7$'nin otoyolları tercih ettiği iddiasını doğrulamaktadır.
