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

## 7. Sonuç ve Dürüst Bilimsel Değerlendirme (8 Maddelik Hakem Denetimi)

### 1. Rotasyonel Dönüşümsüzlük Testi ve $C_4$'ün Geçersizliği
- **Dönüşümsüzlük Testi (Rotational Invariance - P6):** Doğru bir yönelim karşılaştırıcısı, pusulanın mutlak yönünden bağımsız olmalı ve her $\phi_0$ açısı için $s(\theta + \phi_0, g + \phi_0) = s(\theta, g)$ koşulunu sağlamalıdır.
  - Elle kurulan sürekli model $C_1$ ve dinamik atraktör $C_2$ ($\sigma=0$) bu testi kusursuz geçer ($\text{std} = 0,000000$).
  - Anatomik konnektom modeli $C_4$ ise **başarısız olmuştur** ($\Delta\theta = 30^\circ$ sabit hata altında yön döndürüldükçe direksiyon çıktısı $-0,2139$ ile $+0,1797$ arasında işaret değiştirmekte, $\text{std} = 0,1367$ çıkmaktadır). Hata $0^\circ$ iken dahi $-0,228$ ile $+0,225$ arasında yalancı direksiyon üretmektedir.
- **Model Durumu:** **$C_4$ resmi olarak `GEÇERSİZ (ROTASYONEL ASİMETRİ / KALİBRASYONSUZ GLOMERULUS ATAMASI)` olarak etiketlenmiştir.**
  - $C_4$'ün tüm rota seçimleri pusula yönü gürültüsünden etkilendiği için "Konnektom daha kötü rota seçiyor" gibi çıkarımlar bilimsel olarak geçersizdir ve yorumlanamaz.
- **T2 Nitel Durumu:** $C_4$ P1–P3 testlerini geçer; **P4 "TEST EDİLMEDİ (PFL2 alt devrede yok)"** olarak düzeltilmiştir. P5 başarısızdır (toplam PFL3 aktivitesi $0^\circ$ yerine $\pm 73^\circ$'de çift tepe vermektedir).

### 2. Marjin Dilimleri ve Binom Anlamlılık Testi (`c1_c4_b5_detailed_margins.csv`)
- $B_5$ bağıl marjin dilimlerinde:
  - Düşük Marjin (< %15): $C_1 = 10/11$ (%90,9), $C_4 = 5/11$ (%45,5)
  - Orta Marjin (%15 - %35): $C_1 = 10/10$ (%100,0), $C_4 = 5/10$ (%50,0)
  - Yüksek Marjin (> %35): $C_1 = 9/11$ (%81,8), $C_4 = 2/11$ (%18,2)
- **Binom Testi:** Yüksek marjindeki 2/11 (%18,2) uyum, rastgele seçim baz çizgisine ($p=0,4375$) göre test edildiğinde tek yönlü **$p = 0,0764$** çıkmaktadır. $p > 0,05$ olduğundan, $C_4$'ün sistematik olarak kötü rotayı seçtiği iddia edilemez; sonuç istatistiksel olarak rotasyonel gürültüden farksızdır.
- $C_1$'in uyumu da yüksek marjinde düşmektedir (%81,8), bu da sapmaların rastgele değil büyük açı farklılıklarında yoğunlaştığını gösterir.

### 3. Faz Kayması ve Kolon/Glomerulus Tanımlarının Tutarlılığı
- Rapordaki açı değerlerinin tek ve tutarlı anatomik tanımı:
  - $22,5^\circ$: Elipsoid Gövde'deki (EB) 16 kama diliminin açı adımıdır.
  - $45,0^\circ$: Protosefalik Köprü (PB, 18 glomerulus $\approx$ yarıküre başına 8 fonksiyonel kolon) ve Yelpaze Gövde (FB, 9 kolon) içindeki 8 fonksiyonel kolonun her birinin açısal genişliğidir.
  - $73,0^\circ$: Janelia konnektom sinaps matrisinden doğrudan çıkan ampirik tepe direksiyon açısıdır (Westeinde et al. 2024 Nature $\pm 65^\circ-75^\circ$ fizyolojik ölçümüyle tam uyumlu).
  - $90,0^\circ$: Hulse et al. (2021) eLife tarafından tanımlanan kanonik **2 kolonluk anatomik faz kaymasıdır** ($2 \times 45^\circ = 90^\circ$).
- $\Delta\phi \in \{30^\circ, 45^\circ, 60^\circ, 73^\circ, 90^\circ\}$ aralığında yapılan testlerde $C_1$'in $B_5$ uyumu 29/32 (%90,6) veya 30/32 (%93,8) çıkmaktadır. Faz kayması genliği ölçeklese de aday rotalar arasındaki bağıl efor sıralamasını değiştirmemektedir.

### 4. Gürültü Formülü Düzeltmesi ve Nöral Atraktör Kararlılığı
- **Formül Düzeltmesi:** Wiener sürüklenme sürecinde $\sigma \sqrt{T}$ ifadesi beklenen mutlak sapma değil, açısal sapmanın **standart sapmasıdır** ($\Delta\theta \sim \mathcal{N}(0, \sigma^2 T)$). Beklenen ortalama mutlak hata:
  $$\mathbb{E}[|\Delta\theta|] = \sigma \sqrt{T} \sqrt{\frac{2}{\pi}} \approx 0,7979 \cdot \sigma \sqrt{T}$$
- Sohbet içi türetilen $(1+1/M)/2$ formülü belgelerden çıkarılmıştır; 2 adaylıda %62,3, 3 adaylıda %49,2 ve ağırlıklı **%57,4** taban değerleri çoklu-tohumlu rastgele seçim simülasyonundan elde edilen ampirik tutarlılık tabanıdır.
- **Nöral Halka Bulgusu:** Dört gürültü seviyesinin ($\sigma \in \{0,001; 0,005; 0,01; 0,05\}$) tamamında nöral atraktör $C_2$'nin tutarlılığı ($K$), nöronsuz geometrik entegratör $B_{5\text{-int}}$'ten hafifçe düşüktür (Örn: $\sigma=0,001$'de %94,4 vs %97,8). Bu açık-döngü formunda nöral halka kararlılığı artırmamakta, sayısal gürültü duyarlılığını bir miktar yükseltmektedir.

### 5. S06, S11, S17, %2 Beraberlik Eşiği ve Yayımlanmış Devre ($C_6$)
- **Okuma Düzeltmesi:** S11'de %14,1, rota süresinin $90^\circ$'yi aşan kısmının oranıdır; $174,9^\circ$ ise o rota boyunca görülen anlık maksimum yön hatasıdır (ikisi aynı segment olmak zorunda değildir). S06-R3 (%14,06) ve S11-R2 (%14,07) değerlerinin %14,1'e yuvarlanması tam bir sayısal tesadüftür.
- **%2 Beraberlik (Tie) Kuralı:** S06'da PFL2'li modelde ($C_6$) efor skorları R2 = 2,0178, R1 = 2,0396 (+%1,08) ve R3 = 2,0553 (+%1,86)'tür. Üç rota arasındaki fark %2'nin altında olduğundan pratik bir beraberliktir (indifference zone).
- **Yayımlanmış Devreye Sadık Model ($C_6$: PFL3 + PFL2):**
  - Drosophila literatüründe (Westeinde et al. 2024 Nature), PFL3 devresi tek başına izole çalışmaz; bilateral PFL2 nöronları $180^\circ$ ters yönü cezalandıran anti-hedef itkisini sağlar. "Saf PFL3" ($C_1$), devrenin eksik bir ablasyonudur.
  - Yayımlanmış devreye sadık $C_6$ varyantı, $B_5$ geometrik kuralı ile **31 / 32 (%96,9)** uyum göstermektedir ($p = 1,37 \times 10^{-10}$); false nulling sorununu çözerek devrenin eksiksiz haliyle geometrik kurala yaklaştığını kanıtlamaktadır.

### 6. Literatür Tablosu ve DOI Doğrulamaları
- **Green et al. 2017 Nature:** Doğru DOI: `10.1038/nature22343` (Nature 546:101–106). Durum: `Metin içi atıf (PDF taranmadı)`.
- **Mussells Pires et al. 2024 Nature:** Doğru DOI: `10.1038/s41586-023-07006-3` (Nature 627:828–836). Durum: `Metin içi atıf (PDF taranmadı)`.
- **Hulse et al. 2021 eLife:** DOI: `10.7554/eLife.66039`. Durum: **`DOĞRULANDI (PDF tam metin tarandı)`**.
  - **$\Delta7$ Nörotransmitter:** Açıkça **Glutamaterjik** (VGlut-pozitif, yerel devrede GluCl reseptörleri üzerinden inhibitör; Hulse et al. 2021 eLife, s. 47). GABA ifadesi düzeltilmiştir.
- **Rayshubskiy et al. 2020 bioRxiv / 2024 eLife:** Durum: `Metin içi atıf (Doğrulanmadı)`.

### 7. $C_7$ Uyum Readout'unun Keşifsel Değerlendirmesi
- $C_7$, **`Keşif Amaçlı (Exploratory)`** olarak etiketlenmiştir.
- $C_7$'nin seçtiği rotaların otoyol oranı **%35,82**, geometrik kural $B_5$'inki ise **%35,83**'tür (aradaki fark %0,01 olup farksızdır). Otoyol tanımı hız eşiğine ($\ge 65\text{ km/h}$) dayandığı için hız ile dairesellik taşımaktadır. $C_7$'nin davranışı bilinçli bir otoyol optimizasyonu değil, açısal yön dönüşlerinden kaçınmanın doğal bir sonucudur.
