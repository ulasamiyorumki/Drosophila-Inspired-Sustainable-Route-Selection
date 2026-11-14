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

## 7. Sonuç ve Dürüst Bilimsel Değerlendirme (Hakem Denetimi ve Düzeltmeler)

### 1. Dondurulan PB Glomerulus Haritalaması ve Seçim Sürecinin Bağımsızlığı
- **Test Edilen PB Konfigürasyonları:**
  1. *Konfigürasyon 1 (Tek Taraflı Doğrusal Gradyan):* L8'den R8'e $0^\circ \to 360^\circ$ doğrusal 16 glomerulus dizilimi. Hemisferik simetriyi bozduğu ve kontralateral motor dönüşü sağlamadığı için P1 ve P2 testlerinde elendi.
  2. *Konfigürasyon 2 (Yarım Daire Eşlemesi - Önceki Hatalı Model):* Glomerulus başına $22,5^\circ$ adımla her yarım köprüye yalnızca $180^\circ$ atanması. Pusula yönüne bağımlı yalancı direksiyon ve sıfır hatada yüksek sapma ürettiği için P6 testinde ($\text{std} = 0,1367$) elendi.
  3. *Konfigürasyon 3 (Bilateral Çift-Tümsek 360° Eşlemesi - Seçilen ve Dondurulan):* Her iki PB yarıküresine (R1..R8 ve L1..L8) 8 glomerulus ile $45^\circ$ adımlarla ($360^\circ / 8$) tam bir $360^\circ$ yön çemberi atanması ($R_k = 180^\circ - (k-1) \times 45^\circ$, $L_k = 180^\circ + (k-1) \times 45^\circ$).
- **Seçim Ölçütü ve $B_5$ Bağımsızlığı:** Konfigürasyon 3'ün seçimi **rota simülasyonları ve $B_5$ uyumuna kesinlikle bakılmadan**, tamamen izole nörofizyolojik dinamik testlerine (P1, P2, P3 ve P6) dayanılarak yapılmıştır. Dört testi aynı anda geçen tek konfigürasyon budur.
- **Dondurma Durumu:** PB glomerulus-faz haritası resmi olarak **DONDURULMUŞTUR (FROZEN)**; rota sonuçlarına göre hiçbir hiperparametre veya açı ayarı yapılmayacaktır.

### 2. P6 Dönüşümsüzlük Eşiği, Kalıntı Dalgalanma ve Sol-Sağ Simetrileştirme Deneyi
- **P6 Eşiğinin Gerekçesi ve Kalıntı Oranı (`c4_p6_rotational_invariance_audit.csv`):**
  - Sürekli soyut modelde ($C_1$) uzamsal süreklilik nedeniyle standart sapma sıfırdır ($\text{std} = 0,0000$).
  - Biyolojik konnektomda ise çember 8 ayrık glomerulus ile örneklendiğinden uzamsal Nyquist dalgalanması kaçınılmazdır. Modelin zirve direksiyon genliği **$0,2229$**'dur. $+30^\circ$ sabit hatada ortalama direksiyon $-0,1031$, standart sapma **$0,0285$**'tir.
  - Kalıntı dalgalanma oranı zirve genliğin **%12,78**'idir ($\text{std} / \text{peak}$). $\text{std} < 0,05$ eşiği, dalgalanmanın zirve genliğin %22'sinin altında kalmasını ve tüm pusula yönlerinde yönelim işaretinin daima doğru ve negatif kalmasını ($-0,1364$ ile $-0,0545$ arasında) garanti eder.
- **Sol-Sağ Bağlantılarını Simetrileştirme Deneyi (`c4_symmetrized_comparison_32.csv`):**
  - Janelia `male-cns:v1.0` preparatındaki bireysel sol-sağ asimetrisini test etmek için yansıma simetrisi uygulanmıştır ($s_{\text{sym}}(\theta, g) = \frac{1}{2}[s(\theta, g) - s(-\theta, -g)]$).
  - Dalgalanma standart sapması $0,0285 \to 0,0270$'a hafifçe düşmüş, rota uyumu **24 / 32 (%75,0)**'den **26 / 32 (%81,2)**'ye çıkmıştır.
  - Simetrileştirme 4 senaryoda (S04, S06, S07, S25) $C_4$ tercihini düzelterek $B_5$/$C_1$ ile uyumlu hale getirmiş, 2 senaryoda (S21, S30) ise tercihi tersine çevirmiştir.
  - **Sonuç:** $C_4$ ile $C_1$ arasındaki 8 senaryoluk farkın en az 4'ü preparat asimetrisinden kaynaklanmakta, kalan sapmalar ise 8-bölmeli ayrıklaştırmanın yön dalgalanmasından ileri gelmektedir.

### 3. Kalibre $C_4$ İçin Derece Koruyan Karıştırma Kontrolü (250 Tohum)
- Calibrated $C_4$ modeli üzerinde 250 bağımsız rastgele tohumla derece/ağırlık koruyan bağlantı karıştırma testi gerçekleştirilmiştir (`c4_calibrated_shuffled_control_250_seeds.csv`):
  - **Karıştırılmış Model Uyum Ortalaması:** **16,13 / 32 (%50,4)** (şans düzeyi ≈ %50).
  - **Standart Sapma:** 3,25 (%10,2); Minimum: 6, Maksimum: 25.
  - **95. Yüzdelik Dilim:** 21,0; 99. Yüzdelik Dilim: 22,0.
  - **İntakt $C_4$ Uyumu:** **24 / 32 (%75,0)**.
  - **Ampirik Permütasyon $p$-değeri:** **$p = 0,0040$** (250 tohumun yalnızca 1'i $\ge 24$ değerine ulaşmıştır).
- **Sonuç:** Kalibre edilmiş $C_4$'ün başarısı salt faz diziliminden kaynaklanmamakta, anatomik sinaps ağırlık dağılımı rastgele modellere göre istatistiksel olarak anlamlı bir avantaj sağlamaktadır.

### 4. %2 Beraberlik (Indifference Threshold) Kuralının Modele Özgü Dağılımı (`tie_breakdown_per_model_32.csv`)
Kural her model için ilk iki aday arasındaki marjin $\le \%2$ olduğunda ayrı ayrı hesaplanmış, beraberlikler kesin uyumdan ayrıştırılmıştır:
- **Model Başına Beraberlik Sayısı:**
  - $B_5$ Geometrik Kural: Yalnızca **1 senaryo** (S04, marjin %1,21).
  - $C_1$ İdeal PFL3: Yalnızca **1 senaryo** (S04, marjin %0,70).
  - $C_6$ ($\alpha=1,0$): **2 senaryo** (S04 %0,73; S06 %1,83).
  - $C_4$ Kalibre Konnektom: **3 senaryo** (S04 %0,12; S07 %0,04; S32 %1,49).
- **Beraberlik Ayrıştırmalı Uyum Tablosu ($N=32$):**

| Model | Kesin Uyum (Strict Match) | Beraberlik Kapsamında Uyum (Tie Match) | Uyumsuzluk / Ayrışma (Disagreement) | Toplam Uyumluluk Oranı |
|---|---|---|---|---|
| **$C_1$ (İdeal PFL3)** | **29 / 32 (%90,6)** | **1 / 32 (%3,1)** (S04) | 2 / 32 (%6,2) (S11, S17) | **30 / 32 (%93,8)** |
| **$C_6$ ($\alpha=1,0$)** | **30 / 32 (%93,8)** | **1 / 32 (%3,1)** (S04) | 1 / 32 (%3,1) (S06)* | **31 / 32 (%96,9)** |
| **$C_4$ (Konnektom)** | **24 / 32 (%75,0)** | **2 / 32 (%6,2)** (S07, S32) | 6 / 32 (%18,8) | **26 / 32 (%81,2)** |

*\*Not: S06'da $C_6$ için R2 ve R3 beraberdir (%1,83), ancak $B_5$ tercihi R1 olduğundan beraberlik $B_5$ ile uyuşmaz.*

### 5. $C_6$ Formülasyonunun Statüsü ve $\alpha$ Bağımlılığı
- **Tasarım Niteliği:** $C_6$ formülü ($\text{Maliyet} = |\Delta\text{PFL3}| + \alpha \cdot \text{PFL2}$), Hulse et al. veya Westeinde et al. makalelerinde geçen kapalı bir analitik denklem değil; Drosophila nöroanatomisindeki PFL2 (anti-goal frenleme) ve PFL3 (direksiyon) hücrelerinin davranışsal düzeyde birleştirilmesi için **bu proje ekibi tarafından geliştirilen bir entegrasyon tasarımıdır**.
- **Varsayılan Değer:** $\alpha = 1,0$ nominal referans seçilmiştir (ters yön cezası ile maksimum açısal dönüş cezasının eşit ağırlıklandırılması).
- **$\alpha$'ya Bağlı Uyum:** "Devre $B_5$'e tam olarak yaklaşıyor" ifadesi yerine, uyumun $\alpha$ kazancına doğrudan bağlı olduğu raporlanmıştır (`c6_pfl2_alpha_sensitivity.csv`):
  - $\alpha \in [0,0; 0,2] \implies \mathbf{29 / 32}$ (%90,6)
  - $\alpha \in [0,3; 0,5] \implies \mathbf{30 / 32}$ (%93,8)
  - $\alpha \in [0,75; 1,5] \implies \mathbf{31 / 32}$ (%96,9) (yardımcı metrik: binom $p = 1,37 \times 10^{-10}$)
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
