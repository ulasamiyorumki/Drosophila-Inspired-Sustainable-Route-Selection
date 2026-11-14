# Dokuz sınıflı model: ilk bütünleştirme ve etki karşılaştırması

> **Tarihsel rate-level prototip raporu — mevcut M2 LIF SNN değildir.** Bu dosyadaki sayılar, mimari açıklamalar ve sınıf çıkarma sonuçları eski prototipe aittir. Güncel uygulanmış model için [`nine_class_snn_review_2026-11-14.md`](nine_class_snn_review_2026-11-14.md) dosyasına bakın.

**Tarih:** 14 Kasım 2026  
**Durum:** Keşif amaçlı birleşik model; nihai biyolojik/SNN doğrulaması değildir.

> **Güncelleme:** Bu not, aşağıdaki rate-level ilk prototip ve onun ölçümlerini kaydeder. Spike üreten güncel LIF uygulaması ve en son karşılaştırma için [`nine_class_snn_review_2026-11-14.md`](nine_class_snn_review_2026-11-14.md) dosyasına bakın.

## Araştırma sorusu

İncelenen dokuz sinir hücresi sınıfı navigasyonla gerçekten ilişkili mi; bunları tek bir modelde birleştirdiğimizde her sınıf modelin rota tercihine veya ürettiği yönlendirme sinyaline ne ekliyor?

## Kaynak kontrolünün sonucu

Dokuz sınıfın tümü navigasyonla ilgili bir sinyal veya yönlendirme basamağında yer alıyor. Fakat hepsi rota alternatiflerini seçen “karar hücresi” değil:

- E-PG baş yönünü, FC2 ise amaç yönünü temsil eder.
- P-EN dönüş bilgisini baş yönü temsiline ekler; Δ7 yön etkinlik tepesini düzenlemeye katkı verir.
- hΔB dış dünyaya göre hareket yönünü temsil eder.
- PFL3 baş ve amaç yönünü karşılaştırıp yönlendirme sinyali üretir; PFL2 bu sinyalin kazancını ayarlar.
- DNa02 ve DNa03 sinyali aşağı akım yönlendirme/hareket yollarına aktarır.

Bu nedenle kaynaklar “navigasyon ve yönlendirmede rol” iddiasını destekliyor; “dokuz sınıf da tek başına alternatif rotalar arasında karar verir” iddiasını desteklemiyor. Kaynakların ayrıntısı [dokuz sınıf inceleme notunda](nine_neuron_types_review.md) verilmiştir.

## Ne oluşturuldu?

Mevcut dondurulmuş M1 dosyalarına dokunmadan `M2` adıyla yeni bir **işlevsel-rate prototipi** kuruldu. Dokuz sınıf aşağıdaki sırayla etkinleştiriliyor: E-PG → P-EN → Δ7 → FC2 → hΔB → PFL3 → PFL2 → DNa02 → DNa03.

Her eklemeden sonra aynı eski S01–S32 senaryoları kullanıldı. Bu veri daha önce model geliştirme ve denetiminde kullanıldığı için sonuçlar keşif amaçlıdır; yeni/bağımsız doğrulama sayılmaz. H01–H20 dosyaları okunmadı ve yeni held-out koşusu yapılmadı.

## Gözlenen etki

İlk beş sınıf tek başına henüz baş-yönü ile amaç-yönünü karşılaştıran tam bir seçim devresi oluşturmuyor; dolayısıyla bu aşamalarda 32 senaryoda rota seçimi raporlanmıyor. PFL3 eklendiğinde karar hesabı çalışır hale geliyor.

| Eklenen sınıf / karşılaştırma | Gözlenen sonuç |
|---|---|
| PFL3 eklendiğinde ilk karar üreten sürüm | 32/32 senaryoda seçim yaptı; B1 ile 27/32, B2 ile 20/32, B3 ile 26/32, B5 ile 27/32 aynı rotayı seçti. |
| PFL2 eklendi | 0/32 rota tercihi değişti; rota puanları ortalama mutlak 0.000689 değişti. |
| DNa02 eklendi | 0/32 tercih değişti; rota puanları ortalama mutlak 0.015266 değişti. |
| DNa03 eklendi | 0/32 tercih değişti; rota puanları ortalama mutlak 0.076053 değişti. |
| Tam dokuzlu modelden bir sınıfı tek tek çıkarma | P-EN çıkarılınca bu soyutlamada puan ve seçim değişmedi. Δ7 çıkarılınca puan değişti (ortalama mutlak fark 0.012285), ama seçim değişmedi. PFL2, DNa02 ve DNa03 çıkarılınca puanlar değişti; 32 senaryonun hiçbirinde seçilen rota değişmedi. hΔB çıkarılınca puan/tercih değişmedi; çünkü doğrulanmış bağlantısı olmayan bu sinyal karar hesabına bağlanmadı. E-PG, FC2 veya PFL3 çıkarılınca model seçim yapamaz hale geldi. |

Bu, mevcut eşit rota seti ve prototip varsayımları altındaki sonuçtur; biyolojik olarak katkı yok demek değildir. Puan değişikliği de tek başına model iyileşti anlamına gelmez.

## Önemli sınır

Bu tarihsel dosya tam bir dokuz katmanlı **spiking** sinir ağı değildir; işlevsel sınıf temsillerini kullanan rate-level prototiptir. Mevcut M1’in 45° faz parametresi, sütun sayısı, Δ7 inhibition kuvveti ve bazı aşağı-akım dönüşüm ayrıntıları basitleştirilmiş varsayımlardır. hΔB→PFL3 anatomisi sonradan `male-cns:v1.0`'da doğrulandı; bu rate prototipinde yine de karar puanına bağlanmamıştır. PFL2/DNa03 etkileşimi literatürdeki kazanç fikrini kullanan mühendislik soyutlamasıdır. Güncel SNN sürüm geçmişi ve bu kenarların doğrulaması için [M2 sürüm/duyarlılık notuna](m2_version_history_and_sensitivity.md) bakın.

Bu nedenle doğru adlandırma şimdilik **“dokuz hücre sınıfından esinlenen birleşik navigasyon modeli”**dir. “Sinek karar devresinin eksiksiz simülasyonu” ya da “nihai doğrulanmış SNN” değildir. Bir sonraki bilimsel geliştirme, varsayım olarak eklenen Δ7 ve PFL2/DNa03 etkilerini biyolojik ekipçe onaylamak ve hΔB’nin hangi doğrulanmış devre bağlantısı üzerinden karar çıktısına etki edeceğini belirlemektir. Daha sonra yeni bir öğrenilmemiş senaryo setinde tek seferlik değerlendirme yapılmalıdır.

## Bu tarihsel prototipin durumu

Rate-level model dosyası, çalıştırma betiği ve ham sonuç tabloları 14 Kasım 2026 tarihli temizlikte aktif klasörden çıkarıldı; geri alma arşivi proje klasörünün bir üst dizinindedir. Buradaki sayılar eski prototipe ait keşif notlarıdır, güncel M2 LIF SNN sonuçları değildir. Güncel model için [`nine_class_snn_review_2026-11-14.md`](nine_class_snn_review_2026-11-14.md) dosyasına bakın.

## Kaynaklar

- E-PG/P-EN/Δ7 heading ağı: Turner-Evans et al. (2020), https://pmc.ncbi.nlm.nih.gov/articles/PMC8356802/
- FC2 amaç yönü ve PFL3 karşılaştırması: Mussells Pires et al. (2024), https://pmc.ncbi.nlm.nih.gov/articles/PMC10881393/
- hΔB allocentric hareket yönü: Lyu, Abbott & Maimon (2022), https://pmc.ncbi.nlm.nih.gov/articles/PMC11104186/ (DOI: 10.1038/s41586-021-04067-0)
- PFL2/PFL3, DNa02/DNa03 steering yolları: Westeinde et al. (2024), https://www.nature.com/articles/s41586-024-07039-2
- CX connectome ağ motifleri: Hulse et al. (2021), https://pmc.ncbi.nlm.nih.gov/articles/PMC9477501/
