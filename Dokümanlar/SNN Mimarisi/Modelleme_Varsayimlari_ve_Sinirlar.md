# Modelleme Varsayımları ve Sınırlar (Modeling Assumptions and Limitations)

> **Proje Sahibi Kararı (Project Owner Decision):** Birincil model, Drosophila Merkezi Kompleks (CX) yönelim–hedef karşılaştırma devresinden esinlenen **M1 Steering SNN** modelidir (E-PG + FC2 → PFL3 L/R). Ağırlıklı maliyet modeli (**M0**), yalnızca yapay bir karşılaştırma baseline'ı olarak korunmaktadır. Biyolojik devrenin "opsiyonel" veya "daha sonra eklenecek" olduğunu belirten eski ifadeler bu belgeyle geçersiz kılınmıştır.

---

## 1. Temel Modelleme Sorusu (Research & Model Question)

Birincil modelimiz (M1) şu soruyu yanıtlar:
**Önceden belirlenmiş alternatif karayolu rotaları verildiğinde, Drosophila Merkezi Kompleks yönelim–hedef (heading–goal) steering devresinden ilham alan bir SNN hangi rotayı seçer; bu seçim geleneksel yöntemlerden (En Kısa B1, En Hızlı B2, Min-CO₂ B3, Geometrik B5) nasıl farklılaşır ve mesafe, süre, CO₂ üzerinde ne tür ödünleşimler (trade-offs) yaratır?**

---

## 2. Modeller ve Hiyerarşi (Model Hierarchy)

| Model Kodu | Model Adı | Rolü | Girdi Değişkenleri | Çıktı / Karar Kuralı |
|---|---|---|---|---|
| **M1 (Birincil)** | **CX Steering SNN (E-PG + FC2 → PFL3 L/R)** | **Asıl Biyolojik İlhamlı Model** | Segment heading açısı ($\theta_i$), hedefin anlık pusula açısı ($g_i$), segment süre bütçesi ($\Delta t_i$). **Mesafe, süre ve CO₂ maliyet ağırlığı ASLA girmez.** | Kümülatif dönüş eforu: $\text{Effort} = \frac{1}{T}\sum \|s(t)\|\Delta t$. Minimum eforlu rotayı seçer. |
| **M0 (Referans)** | **Weighted-Cost SNN (LIF + WTA)** | **Yapay Karşılaştırma Modeli** | Normalize edilmiş mesafe, süre ve CO₂ maliyetleri ($w_d, w_t, w_c$). | İlk ateşleyen / en düşük maliyetli LIF birimi (Winner-Take-All). |
| **B1 - B5** | **Geleneksel ve Geometrik Temel Yöntemler** | **Değerlendirme Referansları** | B1: Min mesafe, B2: Min süre, B3: Min CO₂, B4: Seed'li rastgele, B5: Geometrik açı hatası kuralı. | İlgili ölçütü doğrudan minimize eden rota. |

---

## 3. M1 Modeli İçin Biyolojik Devre ve Varsayımlar

1. **Heading Durumu (E-PG):**
   - E-PG nöronları sineğin anlık pusula/yönelim (heading) durumunu temsil eden aktivite tepesini (bump) taşır [Turner-Evans et al. 2020; Green et al. 2017].
   - M1'de her rota segmentinin pusula açısı $\theta_i$, $N=16$ kolonlu dairesel E-PG popülasyonuna doğrudan açısal tepe olarak enjekte edilir [Mühendislik modelleme varsayımı].
2. **Hedef Açısı (FC2):**
   - Fan-shaped body FC2 nöronları, PFL3 devresine hedef yönü (goal direction) sinyali sağlar [Mussells Pires et al. 2024].
   - M1'de segmentin başlangıç koordinatından nihai varış noktasına olan pusula açısı $g_i$, FC2 popülasyonu üzerinden veya eşdeğer açısal tepe olarak PFL3'e iletilir [Mühendislik modelleme varsayımı].
3. **Karşılaştırma ve Dönüş Sinyali (PFL3 L/R):**
   - PFL3-Sol ve PFL3-Sağ popülasyonları, E-PG heading sinyali ile FC2 hedef sinyalini zıt faz kaymalarıyla ($\pm 45^\circ / \pm \pi/4$) karşılaştırır [Westeinde et al. 2024].
   - Hedef sineğin sağındayken PFL3-R aktivitesi yükselir ($s > 0 \implies$ sağa yönelme); hedef soldayken PFL3-L yükselir ($s < 0 \implies$ sola yönelme).
   - Steering çıktısı: $s(t) = \text{PFL3}_R(t) - \text{PFL3}_L(t)$ [Rayshubskiy et al. 2024/2025; Westeinde et al. 2024].
4. **Zaman ve Hız Temsili:**
   - M1 modelinde hız ve süre, açık bir maliyet faktörü olarak değil; her segmentin ORS tarafından bildirilen süre bütçesi kadar simüle edilmesiyle devrede zaman olarak yer alır.

---

## 4. Konnektom Doğrulama Durumu (Janelia Male CNS v1.0)

`Source/Mapping/connectome_verify_edges.py` betiği ile Janelia neuPrint `male-cns:v1.0` veri tabanı üzerinde **2026-11-04** tarihinde canlı sorgulama yapılmış ve aşağıdaki bağlantılar bağımsız olarak doğrulanmıştır:

| Kenar ID | Kaynak Nöron Tipleri | Hedef Nöron Tipleri | Doğrulanan Hücre-Çifti Sayısı | Doğrulanan Toplam Sinaps Sayısı | Durum | Literatür Notu |
|---|---|---|---|---|---|---|
| **E5** | PFNa, PFNd, PFNm, PFNp, PFNv | hDeltaB | 568 | 24,522 | **Doğrulandı** | Koordinat dönüşümü (Lu et al. 2022) |
| **E6** | EPG | PFL3 | 113 | 1,182 | **Doğrulandı** | Heading -> Steering girdisi (Westeinde et al. 2024) |
| **E7** | FC2A, FC2B, FC2C | PFL3 | 576 | 7,690 | **Doğrulandı** | Goal -> Steering girdisi (Mussells Pires et al. 2024) |
| **E8** | hDeltaB | PFL3 | 10 | 32 | **Doğrulandı** | Fan-shaped body vektör-direksiyon sinapsı (Hulse et al. 2021 eLife; Westeinde et al. 2024 Nature) |
| **E9** | PFL3 | DNa02 | 24 | 736 | **Doğrulandı** | Motor iniş komutu (Rayshubskiy et al. 2024/2025) |

*Not:* Elektron mikroskobu (EM) konnektomundaki sinaps sayıları anatomik temas kayıtlarıdır; doğrudan sinaptik ağırlık veya fizyolojik işaret (+/-) olarak kullanılamaz.

---

## 5. Kapsam ve Bilimsel Sınırlar

- **Meyve sinekleri insan karayolu ağlarında gezinmez.** Bu model, yönelim ve hedef doğrultusunda kalma mekanizmasının karayolu rota alternatiflerine uygulanmış bir mühendislik soyutlamasıdır.
- **Modelin daha "iyi" rotalar seçtiği iddia edilmez.** Amaç, yönelim odaklı biyolojik karar mekanizmasının ne seçtiğini ve bunun geleneksel mesafe/süre optimizasyonuna göre hangi ödünleşimleri doğurduğunu tarafsızca belgelemektir.
- **CO₂ bir optimizasyon girdisi değildir.** CO₂ değerleri, araç hızı ve mesafesi üzerinden EMEP/EEA COPERT modeliyle tahmin edilen bağımsız değerlendirme çıktılarıdır.

---

## 6. Düzeltilmiş Kaynakça (Corrected Citations)

1. **Mussells Pires, Zhang, Parache, Abbott, Maimon (2024).** Converting an allocentric goal into an egocentric steering signal. *Nature* 626, 808–818. [doi:10.1038/s41586-023-07006-3](https://doi.org/10.1038/s41586-023-07006-3)
2. **Westeinde et al. (2024).** Transforming a head direction signal into a goal-oriented steering command. *Nature* 626, 819–826. [doi:10.1038/s41586-024-07039-2](https://doi.org/10.1038/s41586-024-07039-2)
3. **Turner-Evans et al. (2020).** The neuroanatomical ultrastructure and function of a biological ring attractor. *Neuron* 108(1), 145–163. [doi:10.1016/j.neuron.2020.08.006](https://doi.org/10.1016/j.neuron.2020.08.006)
4. **Green et al. (2017).** A neural circuit architecture for angular integration in Drosophila. *Nature* 546, 101–106. [doi:10.1038/nature22343](https://doi.org/10.1038/nature22343)
5. **Rayshubskiy et al. (2024/2025).** Neural circuit mechanisms for steering control in walking Drosophila. *eLife* 13:RP102230. [doi:10.7554/eLife.102230.1](https://doi.org/10.7554/eLife.102230.1)
6. **Lu et al. (2022).** Transforming representations of movement from body- to world-centric space. *Nature* 601, 98–104. [doi:10.1038/s41586-021-04191-x](https://doi.org/10.1038/s41586-021-04191-x)
7. **Lyu, Abbott, Maimon (2022/2024).** Building an allocentric travelling direction signal via vector computation. *Nature* 601, 92–97.
