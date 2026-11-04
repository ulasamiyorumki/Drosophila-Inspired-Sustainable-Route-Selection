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
  - Bilimsel titizlik gereği kuşuçuşu mesafesi $d_{\text{straight}} < 2.0\text{ km}$ olan tüm çiftler çıkarılmış, tam 32 doğrulanmış, koordinatları sabitlenmiş senaryo dondurulmuştur ($d_{\text{straight}}$ aralığı: $3.45\text{ km} - 451.2\text{ km}$).
  - 32 senaryo içerisinde 7 adet yüksek dolambaçlı ($I = d/d_{\text{straight}} > 2.0$) körfez ve boğaz geçiş senaryosu bulunmaktadır.

---

## 6. Tarafsız Benchmark Bulguları (CSV'lerden Doğrudan Çıkarılan Sayılar)

Tüm sonuçlar `Source/benchmark_results/t10_cohort_summary.csv` ve `t10_ablation_comparison.csv` dosyalarından okunmuştur:

### Kohort Bazında Uyum Oranları ($N=32$)
| Kohort | Senaryo Sayısı | $C_1 \text{ vs } B_5$ (Geom) | $C_1 \text{ vs } B_1$ (Kısa) | $C_1 \text{ vs } B_2$ (Hızlı) | $B_1 \text{ vs } B_5$ | $C_3 \text{ vs } B_8$ (Fixed) | Efor = Min Dolambaç | Süre vs Mesafe Eforu |
|---|---|---|---|---|---|---|---|---|
| **Tüm Senaryolar** | 32 | **29/32 (%90.6)** | 27/32 (%84.4) | 21/32 (%65.6) | 27/32 (%84.4) | 27/32 (%84.4) | 27/32 (%84.4) | 30/32 (%93.8) |
| **Ödünleşim ($B_1 \ne B_2$)** | 11 | **10/11 (%90.9)** | 8/11 (%72.7) | 2/11 (%18.2) | 7/11 (%63.6) | 9/11 (%81.8) | 8/11 (%72.7) | 10/11 (%90.9) |
| **Ödünleşimsiz ($B_1 = B_2$)**| 21 | **19/21 (%90.5)** | 19/21 (%90.5) | 19/21 (%90.5) | 20/21 (%95.2) | 18/21 (%85.7) | 19/21 (%90.5) | 20/21 (%95.2) |

### Hedefli Ablasyon Deneyleri ($N=32$)
| Durum Kodu | Açıklama | $C_1$ ile Uyum | $B_5$ ile Uyum |
|---|---|---|---|
| **C2** | Dinamik Halka Atraktör ($H_1$, Açısal Hız Entegrasyonu) | 20/32 (%62.5) | 21/32 (%65.6) |
| **C3** | Sabit Saklanan Hedef ($G_0$) | 28/32 (%87.5) | 25/32 (%78.1) |
| **C4** | Konnektom Ağırlık Matrisi | 14/32 (%43.8) | 13/32 (%40.6) |
| **C5** | Derece Koruyan Karıştırılmış Kontrol (Shuffled Wiring) | 10/32 (%31.2) | 11/32 (%34.4) |
| **C6** | PFL2 Destekli Karar | 30/32 (%93.8) | 31/32 (%96.9) |
| **C7** | Uyum (Congruence) Çıktı Kuralı | 13/32 (%40.6) | 14/32 (%43.8) |

### Gürültü ve Kararlılık Analizi (10 Farklı Tohum)
| Gürültü Standart Sapması ($\sigma$) | Ortalama Kararlılık ($\bar{K}$) | $K = 100\%$ Olan Senaryo Oranı | Minimum $K$ |
|---|---|---|---|
| **0.01** | %100.0 | %100.0 (32/32) | %100.0 |
| **0.05** | %100.0 | %100.0 (32/32) | %100.0 |
| **0.10** | %98.8 | %93.8 (30/32) | %70.0 |
| **0.20** | %95.3 | %78.1 (25/32) | %50.0 |

---

## 7. Sonuç ve Dürüst Bilimsel Değerlendirme

1. **Elle Kurulan Soyutlama ($C_1 \approx B_5$ Eşdeğerliği):**
   - Elle kurulan sürekli açısal model ($C_1 / M_1\text{-v0}$), nöronsuz geometrik açı hatası kuralı ($B_5$) ile **29/32 (%90,6)** oranında örtüşmektedir.
   - Bu durum, devrenin elle tanımlanmış faz kayması ve sinüzoidal eşleşmesinin pratikte bir "yönelim hatası minimizasyon operatörü" gibi davrandığını gösterir.

2. **Konnektom ($C_4$) ve Karıştırma Kontrolü ($C_5$) Gerçeği:**
   - Janelia EM konnektomundan türetilen $C_4$ modeli, $B_5$ ile yalnızca **13/32 (%40,6)**, $C_1$ ile **14/32 (%43,8)** uyum göstermektedir.
   - 200 farklı tohumla yürütülen derece-koruyan karıştırma kontrolü ($C_5$) ortalama **15,08/32 (%47,1)** $B_5$ uyumu üretmiştir (95% GA: [9, 21]).
   - Analitik üniform rastgele seçim ($B_4$) beklentisi **14,00/32 (%43,8)**'dir.
   - Permütasyon p-değeri $p = 0,7900$ ($B_5$) ve $p = 0,6550$ ($C_1$) olarak hesaplanmıştır.
   - **Sonuç:** Gerçek konnektom ile karıştırılmış bağlantı arasında istatistiksel bir fark gösterilememiştir; her ikisi de şans düzeyindedir. Ham konnektom yapısının rota kararlarına bağımsız bir katkı sağladığı **kanıtlanmamıştır**.

3. **$C_4$'ün Başarısızlık Teşhisi:**
   - T2 nitel testlerinde $C_4$, simetrik tepe ve sıfırlama özelliklerinin 3'ünden kalmıştır (PFL3-L sağa dönüş hatası üretmekte, hedefe $0^\circ$ ve $180^\circ$'de direksiyon komutu sıfırlanmamaktadır).
   - **Temel Neden:** Veritabanındaki rastgele bodyId sıralaması PB glomerulus ve FB kolon fazlarını bozmuş, hedef-normalizasyonu ise dendritik kutuplaşmayı temsil edememiştir.

4. **Dinamik Yön ($C_2$) ve Sürüklenme Ayrışması:**
   - Halka atraktörlü dinamik model ($C_2$), $B_5$'ten 11 senaryoda ayrışmaktadır (hepsi $>\%1$ materyal fark).
   - Ancak nöronsuz "entegre yönlü kural" ($B_{5\text{-int}}$) ile karşılaştırıldığında uyum yalnızca **15/32 (%46,9)** düzeyinde kalmaktadır ve gürültü arttıkça tohum kararlılığı ($K$) %96,9'dan %62,2'ye gerilemektedir. Bu ayrışma üstün bir rota planlamasından değil, birikimli açısal sürüklenmeden kaynaklanmaktadır.
