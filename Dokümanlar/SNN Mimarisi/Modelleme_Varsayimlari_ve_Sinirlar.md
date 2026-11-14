# Modelleme Varsayımları, Parametre Kütüğü ve Sınırlar (Modeling Assumptions, Parameter Registry, and Limitations)

> **Tarihsel M1/C1–C7 dokümanı — güncel M2 mimarisi değildir.** Aşağıdaki M1 devresi, parametreler ve sonuçlar eski çalışmanın denetim kaydı olarak korunmuştur. Güncel çalışan model M2-v2'dir. Güncel devre ve sade açıklama için `docs/nine_class_snn_review_2026-11-14.md`, tek tek varsayımlar için `Mapping Tablosu/Drosophila_Mapping_ve_Minimum_SNN.xlsx` içindeki `Assumptions` sayfasına bakın.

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

## 3. Konnektom ve Literatür Doğrulama Durumu (Janelia Male CNS v1.0, Query: 2026-11-04)

EM konnektomunda doğrulanmış anatomik bağlantılar ve durumları:

| Kenar ID | Kaynak Nöron | Hedef Nöron | Doğrulanan Hücre Çifti | Toplam Sinaps | Durum | Literatür & İşlev Açıklaması |
|---|---|---|---|---|---|---|
| **E5** | PFNa, PFNd, PFNm, PFNp, PFNv | hΔB | 568 | 24,522 | **Metin içi atıf (PDF taranmadı)** | Vektör koordinat dönüşümü [Lu et al. 2022 Nature, doi:10.1038/s41586-021-04268-9] |
| **E6** | E-PG | PFL3 | 113 | 1,182 | **Metin içi atıf (PDF taranmadı)** | Pusula (heading) -> Direksiyon girdisi [Westeinde et al. 2024 Nature; Green et al. 2017 Nature, doi:10.1038/nature22343] |
| **E7** | FC2A, FC2B, FC2C | PFL3 | 576 | 7,690 | **Metin içi atıf (PDF taranmadı)** | Hedef vektörü -> Direksiyon girdisi [Mussells Pires et al. 2024 Nature, doi:10.1038/s41586-023-07006-3] |
| **E8** | hΔB | PFL3 | 10 | 32 | **Doğrulandı (PDF tarandı)** | **Açık Madde (Open Item):** Anatomik sinaps mevcuttur [Hulse et al. 2021 eLife, doi:10.7554/eLife.66039]. Fonksiyonel fizyolojik rolü henüz kanıtlanmamıştır. |
| **E9** | PFL3 | DNa02 | 24 | 736 | **Metin içi atıf (PDF taranmadı)** | İnen motor komutu (descending premotor) [Rayshubskiy et al. 2020 bioRxiv / 2024 eLife] |
| **İnter** | Δ7 | E-PG / PB | - | - | **Doğrulandı (PDF tarandı)** | Karşıt sütunlu halka atraktör stabilizasyonu. **Nörotransmitter: Glutamaterjik** (VGlut-pozitif, GluCl üzerinden inhibitör etki; Hulse et al. 2021 eLife, s. 47). |

---

## 4. Açık Maddeler (Open Items) ve Bilimsel Çekinceler

1. **E8 Literatür Fonksiyonel Doğrulaması:** 
   - Hulse et al. (2021) ve neuPrint veritabanında hΔB → PFL3 arasında 32 sinaps doğrulanmıştır. Ancak hΔB'nin yönelim devresindeki fizyolojik rolü henüz Westeinde et al. (2024) tarafından PFL3 için tam karakterize edilmemiştir. Modelde opsiyonel bırakılmıştır.
2. **CO₂ Hız-Emisyon Eğrisi (Placeholder Durumu):**
   - Rota motoru üzerindeki yakıt/CO₂ tahmini, literatür temelli doğrulanmış bir U-eğrisi ampirik tablosu sağlanana kadar yer tutucu (placeholder) varsayımdır. IE1 (Endüstri Mühendisliği) onaylı COPERT tablosu gelene kadar CO₂ optimizasyon iddiasında bulunulamaz.
3. **PFL3 Faz Kayması ve Kolon Tanımları (BIO2 Doğrulaması):**
   - Hulse et al. (2021) Şekil 39C ve 73B'de PFL3'ün anatomik olarak **2 kolonluk bir faz kaymasına** sahip olduğu gösterilmiştir. Fan-shaped Body (FB) 9 kolondan oluştuğu ve $360^\circ$'yi 8 aralıkta kapladığı için her kolon $\approx 45^\circ$'dir; dolayısıyla 2 kolonluk kayma tam $90^\circ$'ye denk gelmektedir ($2 \times 45^\circ = 90^\circ$).
   - Westeinde et al. (2024) fizyolojik ölçümlerinde direksiyon yanıtının tepe noktasını $\approx \pm 65^\circ - 75^\circ$ aralığında gözlemlemiştir. Konnektom ağırlık matrisimizden çıkan $\pm 73,0^\circ$ tepe noktası bu fizyolojik aralıkla örtüşmektedir.
   - Nominal $\pm 45^\circ$ değeri ise tek kolonluk kayma varsayımıdır. Duyarlılık analizinde gösterildiği üzere modelin rota sıralaması $30^\circ - 90^\circ$ aralığında değişmemektedir.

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

## 7. Sonuç ve Dürüst Bilimsel Değerlendirme (Hakem Denetimi ve Düzeltmeler)

### 1. Dondurulan PB Glomerulus Haritalaması ve Kalibrasyonun Belgelenmesi
- **Test Edilen Tüm PB Konfigürasyonları:**
  1. *Konfigürasyon 1 (Tek Taraflı Doğrusal Gradyan):* $0^\circ \to 360^\circ$ doğrusal 16 glomerulus dizilimi ($k \times 22,5^\circ$). Hemisferik simetriyi bozduğu ve kontralateral motor dönüşü sağlamadığı için P1 ve P2 testlerinde elendi; rota simülasyonunda çalıştırılmadı.
  2. *Konfigürasyon 2 (Yarım Daire Eşlemesi - İlk Hatalı Model):* Glomerulus başına $22,5^\circ$ adımla her yarım köprüye yalnızca $180^\circ$ atanması. 32 senaryoda çalıştırıldı ve $B_5$ ile **12 / 32 (%37,5)** uyum verdi. P6 testinde ($\text{std} = 0,1367$) başarısız olduğu için askıya alındı.
  3. *Konfigürasyon 3a (Bilateral Çift-Tümsek 360° Eşlemesi - Seçilen Model):* Her iki PB yarıküresine (R1..R8 ve L1..L8) 8 glomerulus ile $45^\circ$ adımlarla tam bir $360^\circ$ yön çemberi atanması ($R_k = 180^\circ - (k-1) \times 45^\circ$, $L_k = 180^\circ + (k-1) \times 45^\circ$). P1, P2, P3 ve P6 ($\text{std} = 0,0285$) testlerini geçti; 32 senaryoda **24 / 32 (%75,0)** uyum verdi.
  4. *Konfigürasyon 3b (Bilateral İçe Doğru 360° Eşlemesi):* $R_k = 180^\circ + (k-1) \times 45^\circ$, $L_k = 180^\circ - (k-1) \times 45^\circ$. Ters direksiyon işareti ürettiği için P3 testinde elendi; rota simülasyonunda çalıştırılmadı.
  5. *Konfigürasyon 3c (Orta Hat Sıfır Bilateral):* $R_k = (k-1) \times 45^\circ$, $L_k = -(k-1) \times 45^\circ$. Tepe açısı P1/P2 kriterlerini karşılamadı; rota simülasyonunda çalıştırılmadı.
- **Seçim Sürecinin Düzeltilmesi:** "Seçim hiçbir simülasyon çalıştırılmadan yapıldı" ifadesi günlüğe göre düzeltilmiştir: Konfigürasyon 3a, fizyolojik testleri geçtikten sonra 32 senaryo üzerinde test edilmiş ve 24/32 uyum gözlenmiştir. Bu nedenle mevcut 32 senaryodaki $C_4$ performansı **`Keşif Amaçlı / Kalibre Edilmiş (Exploratory / Post-hoc Calibrated)`** olarak sınıflandırılmalıdır.
- **Haritanın Dondurulması ve Yeni Senaryo İlkesi:** Konfigürasyon 3a eşlemesi kesin olarak **DONDURULMUŞTUR (FROZEN)**. Nihai ve tarafsız doğrulama, Endüstri Mühendisliği ekibinin sağlayacağı **hiç görülmemiş yeni senaryo kümesi (held-out validation set)** üzerinde gerçekleştirilecektir.

### 2. Simetrileştirme Deneyi ve Sınırları (`c4_symmetrized_comparison_32.csv`)
- $C_4$'e sol-sağ yansıma simetrisi uygulandığında ($s_{\text{sym}}(\theta, g) = \frac{1}{2}[s(\theta, g) - s(-\theta, -g)]$):
  - Titreşim standart sapması yalnızca **%5,3** düşmüştür ($0,0285 \to 0,0270$).
  - Net karar değişimi: **4 senaryo $B_5$'e yaklaşmış, 2 senaryo uzaklaşmış, net fark +2 / 32** olmuştur (uyum 24/32'den 26/32'ye çıkmıştır).
  - Düzelen 4 senaryonun 2'si (S04 marjin %0,12, S07 marjin %0,04) zaten $C_4$'ün beraberlik sınırında (yazı-tura düzeyinde) olduğu senaryolardır.
  - **Sonuç:** Kalan tüm ayrışmaları preparat asimetrisine bağlayan nedensel iddia kaldırılmıştır; 8 senaryoluk sapmanın büyük bölümü 8 glomerulusluk ayrıklaştırma dalgalanması ve conjunctive çarpım dinamiklerinden kaynaklanmaktadır.

### 3. Derece Koruyan Karıştırma Kontrolü ve Yorumu (250 Tohum)
- 250 bağımsız tohumlu derece/ağırlık koruyan permütasyon testi (`c4_calibrated_shuffled_control_250_seeds.csv`):
  - **Karıştırılmış Model Ortalaması:** **16,13 / 32 (%50,4)** (tam rastgele düzey).
  - **Standart Sapma:** 3,25 (%10,2); Min: 6, Maks: 25; 95. yüzdelik: 21,0.
  - **İntakt $C_4$ Modeli:** **24 / 32 (%75,0)**.
  - **Düzeltilmiş Ampirik Permütasyon $p$-değeri:**
    $$p = \frac{k + 1}{N + 1} = \frac{1 + 1}{250 + 1} = \frac{2}{251} \approx 0,0080$$
- **Bilimsel Çıkarım:** Gerçek anatomik bağlantı yapısı rastgele bağlantılardan belirgin biçimde ayrışmakta ve hedef–yön karşılaştırıcısına uygun bir faz yapısı taşımaktadır. Ancak ideal sürekli devreye ($C_1$, 29/32) göre daha gürültülü bir sürüm gibi davranmaktadır.

### 4. Beraberliklerin Paydadan Çıkarıldığı Modele Özgü Ayrıştırma Tablosu (`tie_breakdown_per_model_32.csv`)
Aday rotalar arasındaki farkın $\le \%2$ olduğu durumlar "beraberlik" kabul edilmiş, paydadan çıkarılarak kararlı kararlar üzerinden uyum oranları hesaplanmıştır:

| Model | Toplam Senaryo | Beraberlik ($\le \%2$) | Kararlı Senaryo (Payda) | Kararlı Uyum | Kararlı Ayrışmalar | Genel Katı Uyum (Tüm 32) |
|---|---|---|---|---|---|---|
| **$C_1$ (İdeal PFL3)** | 32 | **3** (S04, S18, S27) | **29** | **26 / 29 (%89,7)** | S06, S11, S17 (3 senaryo) | **29 / 32 (%90,6)** |
| **$C_6$ ($\alpha=1,0$)** | 32 | **1** (S04) | **31** | **30 / 31 (%96,8)** | S06 (1 senaryo) | **31 / 32 (%96,9)** |
| **$C_6$ ($\alpha=1,5$)** | 32 | **2** (S04, S06)* | **30** | **30 / 30 (%100,0)** | **Yok (0 senaryo)** | **31 / 32 (%96,9)** |
| **$C_4$ (Kalibre Konnektom, Keşifsel)** | 32 | **3** (S04, S07, S32)** | **29** | **24 / 29 (%82,8)** | S03, S06, S09, S17, S25 (5 senaryo) | **24 / 32 (%75,0)** |

*\*Not ($C_6, \alpha=1,5$): S06'da R2, R1 ve R3 arasındaki farklar sırasıyla %0,00, %1,15 ve %1,84'tür (tümü $\le \%1,84$). $B_5$'in tercihi R1, $C_6$'nın %2 beraberlik bandının içindedir.*  
*\*\*Not ($C_4$): S04 (%0,12), S07 (%0,04) ve S32 (%1,49) senaryolarında $C_4$'ün katı tercihi $B_5$'ten farklı görünse de en iyi alternatif ile $B_5$ arasındaki fark $\le \%1,49$'dur (beraberlik).*

### 5. $C_6$ Formülasyonunun Statüsü ve $\alpha$ Bağımlılığı
- **Tasarım Niteliği:** $C_6$ formülü ($\text{Maliyet} = |\Delta\text{PFL3}| + \alpha \cdot \text{PFL2}$), Hulse et al. veya Westeinde et al. makalelerinde geçen bir denklem değil; PFL2 (anti-goal frenleme) ve PFL3 (direksiyon) hücrelerini rota düzeyinde birleştirmek üzere **bu proje ekibi tarafından önerilen ampirik bir davranışsal entegrasyon modelidir**.
- **$\alpha$'ya Bağlı Uyum:** Devrenin $B_5$'e yaklaşımı $\alpha$ kazancına doğrudan bağlıdır (`c6_pfl2_alpha_sensitivity.csv`):
  - $\alpha \in [0,0; 0,2] \implies \mathbf{29 / 32}$ (%90,6) (saf PFL3 davranışı)
  - $\alpha \in [0,3; 0,5] \implies \mathbf{30 / 32}$ (%93,8)
  - $\alpha \in [0,75; 1,5] \implies \mathbf{31 / 32}$ (%96,9) (kararlı senaryolarda $\alpha=1,5$ için %100,0)
  - $\alpha \in [2,0; 5,0] \implies \mathbf{32 / 32}$ (%100,0)
  - $\alpha \ge 10,0 \implies \mathbf{31 / 32}$ (%96,9)

### 6. Doğrulanmış Literatür Kanıtları (Kısa Sayfa ve Bölüm Atıfları)
- **Hulse et al. 2021 eLife (DOI: 10.7554/eLife.66039):**
  - $\Delta7$ Nörotransmitteri: Sayfa 47 (Bölüm: "The Δ7 neurons: sinusoidal reformatting of the head direction signal") uyarınca glutamaterjiktir (GluCl reseptörleri aracılığıyla inhibisyon sağlar).
  - PFL Faz Kaymaları: Sayfa 77, 79 (Şekil 39C), 139 ve 140 uyarınca PFL1 tek kolonluk ($\approx 45^\circ$), PFL2 dört kolonluk ($\approx 180^\circ$), PFL3 ise iki kolonluk ($\approx 90^\circ$) faz kaymasına sahiptir.
- **Faz Kayması Kökenleri:** Modeldeki $90^\circ$ değeri Hulse et al. 2-kolon kaymasından, $\pm 73^\circ$ değeri ise doğrudan Janelia konnektom sinaps matrisinin ağırlık merkezinden türetilmiştir. Westeinde et al.'a ait olduğu iddia edilen $\pm 65-75^\circ$ ifadesi kaynaksız olduğu için silinmiştir.
- **Mussells Pires et al. 2024 Nature:** DOI: `10.1038/s41586-023-07006-3`. Durum: `Metin içi atıf (PDF taranmadı)`.
- **Turner-Evans et al. 2020 Neuron:** DOI: `10.1016/j.neuron.2020.08.006`. Durum: `Metin içi atıf (PDF taranmadı)`.
- **Hulse et al. 2021 eLife:** DOI: `10.7554/eLife.66039`. Durum: **`DOĞRULANDI (PDF tam metin tarandı)`**.
  - **$\Delta7$ Nörotransmitteri (s. 47):** *"this EPG input is also transformed by a population of multi-glomerular interneurons, the **glutamatergic Δ7 neurons** (Figure 20A; Daniels et al., 2008; Turner-Evans et al., 2020)... of these **glutamatergic neurons** to the function of the fly compass circuit (Turner-Evans et al., 2020)."* Açıkça **Glutamaterjiktir**.
- **Rayshubskiy et al. 2020 bioRxiv / 2024 eLife:** Durum: `Metin içi atıf (Doğrulanmadı)`.

### 8. $C_7$ Uyum Readout'unun Keşifsel Değerlendirmesi
- $C_7$, **`Keşif Amaçlı (Exploratory)`** olarak etiketlenmiştir.
- $C_7$'nin seçtiği rotaların otoyol oranı **%35,82**, $B_5$'inki ise **%35,83**'tür (aradaki fark %0,01'dir). Hız eşiğine dayalı otoyol tanımının hız ile kısmi dairesellik taşıdığı not edilmiştir.
