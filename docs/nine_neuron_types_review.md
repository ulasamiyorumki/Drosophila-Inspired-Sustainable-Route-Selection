# Dokuz sinir hücresi sınıfı: kaynak kontrolü ve model kapsamı

## Kısa cevap

Projede incelenen dokuz sınıfın tamamı *Drosophila* navigasyonu, yön temsili veya yönlendirilmiş hareket devreleriyle ilişkilidir. Ancak dokuzunun da “rota seçtiği” söylenemez. E-PG, P-EN, Δ7 ve FC2 daha çok yön/amaç bilgisinin temsil ve işlenmesine; hΔB hareket yönü temsil edilmesine; PFL2/PFL3 ile DNa02/DNa03 ise yönlendirme komutunun ayarlanıp hareket sistemine aktarılmasına katkı verir.

## Dokuz sınıf ve kanıtın anlamı

| Sınıf | Kaynakların desteklediği iş | Rota seçimiyle ilişkisi | Kanıt notu |
|---|---|---|---|
| E-PG | EB/PB'de sineğin baş yönü için pusula benzeri etkinlik tepesi | Yön bilgisini sağlar; tek başına rota seçmez | Fizyoloji ve devre çalışmalarıyla destekli |
| P-EN | Dönüş hızına bağlı etkinlikle yön tepesini günceller | Hareket sırasında yön tahminini güncel tutar | Fizyoloji ve anatomiyle destekli |
| Δ7 | PB'de E-PG yön tepesini biçimlendirip kararlılaştırmaya katkı veren inhibitör devre | Yön temsilinin düzenlenmesine katkı verir | Devre modeli/anatomi ve sonraki işlevsel çalışmalar destekler; basit bir “seçim hücresi” değildir |
| FC2 | Fan-shaped body'de amaç/yön sinyalini temsil eder | Hedef yön bilgisini karşılaştırıcı devreye taşır | Aktivite kaydı ve optogenetik deneylerle güçlü biçimde destekli |
| hΔB | Dış işaretlere göre tanımlı, allocentric (dış dünyaya göre) hareket yönünü temsil eder | Sineğin hangi yöne ilerlediğini temsil eder; tek başına hedef seçtiği gösterilmemiştir | Görüntüleme ve vektör hesaplama çalışmalarıyla destekli |
| PFL2 | Hedeften uzak yönlerde etkinleşir ve yönlendirme komutunun kazancını artırır | Kararın uygulanmasını/gücünü ayarlar; dönüş yönünü tek başına belirlemez | Fizyolojik müdahale ve devre modeliyle destekli |
| PFL3 | Baş yönü ve amaç yönü sinyallerini birleştirip sağ/sol yönlendirme sinyaline dönüştürür | Bu dokuzlu içindeki en doğrudan yön karşılaştırma/steering sınıfıdır | Fizyoloji, optogenetik ve model çalışmalarıyla destekli |
| DNa02 | CX çıkışından gelen sinyali aşağı akım hareket devresine taşır; sağ-sol etkinlik farkı dönüşle ilişkilidir | Seçilen yönü motor komuta taşır | Connectome ve davranış/fizyoloji çalışmalarıyla destekli |
| DNa03 | PFL2/PFL3 girdileri alan dolaylı yönlendirme yolunda yer alır; aşağı akım devreleri etkiler | Yönlendirme yolunun dolaylı kolu; yüksek seviyeli rota seçimi değildir | Anatomi ve son dönem steering çalışmalarıyla destekli; DNa02 ile aynı işlev olduğu iddia edilmemeli |

## M2’de mevcut durum

M2’de dokuz sınıfın tümü hesaplamalı nüfus olarak temsil edilmiştir; ancak tümü rota kararına katılmaz:

- E-PG, FC2 ve PFL3 karar çekirdeğinde yön ve hedefle ilişkili sinyalleri birleştirir.
- P-EN ve Δ7 basitleştirilmiş LIF bağlantılarıyla temsil edilir; modeldeki bağlantı düzenleri ve katsayılar gerçek connectome ağırlıklarının birebir kopyası değildir.
- PFL2, DNa03 üzerinden giden yola katılır; DNa03’ün DNa02’ye aktarımı anatomik olarak yalnız iki hücre çiftiyle doğrulanmıştır.
- hΔB ayrı bir paralel sinyal olarak ölçülür, fakat rota puanına bağlı değildir. Bu nedenle karar yolu sekiz sınıftır; dokuzuncu sınıfın karara katkısı henüz modellenmemiştir.
- DNa02, M2’nin son sağ-sol çıkışıdır. Her rota ayrı çalıştırılır; en düşük süre ağırlıklı sağ-sol çıktı farkını veren rota seçilir. Bu seçim kuralı proje varsayımıdır, biyolojik rota-seçim mekanizması olarak doğrulanmış değildir.

Model, her sınıfın tüm gerçek hücrelerini veya biyofiziğini simüle etmez; sınıf işlevlerinden esinlenen nüfus düzeyinde bir soyutlamadır.

## Önerilen aşamalı sıra

Tek bir karar devresinin anlaşılır biçimde kurulması için eklemeler şu sırayla yapılmalıdır:

1. E-PG: baş yönü temsili
2. P-EN: dönüş sırasında yönü güncelleme
3. Δ7: yön tepesini düzenleme
4. FC2: amaç yönü temsili
5. hΔB: dış dünyaya göre ilerleme yönü temsili
6. PFL3: baş yönü ile amaç yönünü karşılaştırıp steering sinyali üretme
7. PFL2: anti-goal çevresindeki steering kazancını ayarlama
8. DNa02: doğrudan motor çıkış kolu
9. DNa03: dolaylı motor çıkış kolu

Buradaki sıralama yazılım deneyinin sırasıdır; biyolojik devrenin tam zaman sırası olduğu iddia edilmez. hΔB→PFL3 anatomik bağlantısı bulunsa da bu bağlantının yön seçimine ne katkı verdiği ve modelde hangi ağırlıkla temsil edilmesi gerektiği net değildir. Anatomik bağlantı tek başına işlev kanıtı sayılmaz; etkisi test edilirse açık varsayım olarak ele alınmalıdır.

Güncel SNN yapısı ve sonuçları için [`nine_class_snn_review_2026-11-14.md`](nine_class_snn_review_2026-11-14.md) dosyasına bakın.

## Kaynaklar

- Turner-Evans et al. (2017), *A neuronal circuit architecture for angular integration in Drosophila*, Nature. https://www.nature.com/articles/nature22343
- Green et al. (2018), *Building a heading signal from anatomically defined neuron types in the Drosophila central complex*, Current Opinion in Neurobiology. https://pmc.ncbi.nlm.nih.gov/articles/PMC6320682/
- Turner-Evans et al. (2020), *The neuroanatomical ultrastructure and function of a biological ring attractor*, Neuron. https://pmc.ncbi.nlm.nih.gov/articles/PMC8356802/
- Lyu, Abbott & Maimon (2022), *Building an allocentric travelling direction signal via vector computation*, Nature. DOI: `10.1038/s41586-021-04067-0`. https://pmc.ncbi.nlm.nih.gov/articles/PMC11104186/
- Mussells Pires et al. (2024), *Converting an allocentric goal into an egocentric steering signal*, Nature. https://pmc.ncbi.nlm.nih.gov/articles/PMC10881393/
- Westeinde et al. (2024), *Transforming a head direction signal into a goal-oriented steering command*, Nature. https://www.nature.com/articles/s41586-024-07039-2
- Hulse et al. (2021), *A connectome of the Drosophila central complex reveals network motifs suitable for flexible navigation and context-dependent action selection*, eLife. https://pmc.ncbi.nlm.nih.gov/articles/PMC9477501/
- *A central steering circuit in Drosophila* (2024 preprint), bioRxiv. https://www.biorxiv.org/content/10.1101/2024.06.27.601106v1
