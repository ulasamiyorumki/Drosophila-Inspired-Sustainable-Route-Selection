# Sekiz sınıflı karar yolu + hΔB kaydı: model ve ilk karşılaştırma

**Durum:** LIF spike’ları üreten keşif amaçlı birleşik prototip. Biyolojik olarak bütünüyle doğrulanmış sinek devresi değildir.

## Devre şeması

```mermaid
flowchart LR
  PEN[P-EN: dönüş girdisi] --> EPG[E-PG: baş yönü]
  D7[Δ7: baskılayıcı düzenleme] --> EPG
  EPG --> PFL3[PFL3: baş-amaç karşılaştırması]
  FC2[FC2: amaç yönü] --> PFL3
  EPG --> PFL2[PFL2: anti-amaç etkinliği]
  FC2 --> PFL2
  PFL3 --> DNA02[DNa02: doğrudan çıkış]
  PFL3 --> DNA03[DNa03: ara basamak]
  PFL2 --> DNA03
  DNA03 --> DNA02
  HDB[hΔB: ilerleme yönü] -. paralel kayıt .-> HDBOUT[Yön temsili ölçümü]
  DNA02 --> OUT
```

hΔB→PFL3 anatomik bağlantısı `male-cns:v1.0` denetim tablosunda kayıtlıdır (10 hücre çifti, 32 sinaps). Ancak bu etkinin karar hesabına nasıl katılacağı belirlenmediği için hΔB ayrı bir spike nüfusu olarak kaydedilir ve karar puanına bağlanmaz. Dolayısıyla dokuz sınıf çalıştırılsa da karar yolunda sekiz sınıf vardır.

DNa03, Westeinde et al. devre şemasına uygun olarak nihai bağımsız motor çıkışı değil, PFL2/PFL3 girdilerini alıp DNa02’ye giden dolaylı kol olarak temsil ediliyor. Yolun sayısal kazançları proje varsayımıdır; yayımlanmış anatomi M2’deki LIF ağırlıklarını doğrulamaz.

## Model nasıl çalışıyor?

- Dokuz sınıfın her biri spike üreten LIF hücre nüfusu olarak kuruldu. E-PG, FC2, PFL3 ve PFL2 nüfusları 16 yön sütununda; P-EN iki dönüş yönünde; DNa02 ve DNa03 sağ-sol çıktı nüfusları olarak temsil ediliyor.
- ORS rota adımlarındaki yön ve varış noktası yönü, modele sabit girdi olur. Her adım için 120 ms’lik bir sinirsel yanıt penceresi simüle edilir. Adım süresi yalnızca rota puanını ağırlıklandırır.
- Sağ-sol yönlendirme çıktılarının süreye göre ağırlıklı farkı hesaplanır. En düşük farkı üreten rota seçilir. Süre, adım çıktılarını ağırlıklandırır ama model süreyi en aza indirmeye çalışmaz; mesafe ve CO₂ seçim skoruna girmez ve seçim sonrasında değerlendirme ölçütü olarak raporlanabilir.
- Her yeni sınıf birer birer etkinleştirilir. Ek olarak, dokuzlu ağdan bir sınıf çıkarılarak o sınıfın katkısı kontrol edilir. Sürüm geçmişi ve duyarlılık kontrolü [`m2_version_history_and_sensitivity.md`](m2_version_history_and_sensitivity.md) içindedir.

## S01–S32’de görülen ilk sonuç

Bu 32 senaryo daha önce model geliştirme ve denetiminde kullanıldığı için bu sonuçlar **keşif amaçlıdır**, bağımsız doğrulama değildir.

| Eklenen sınıf | Karar hazır senaryo sayısı | Ham tercih değişimi | 2% kuralına göre kesin değişim |
|---|---:|---:|---:|
| E-PG, P-EN, Δ7, FC2, hΔB | 0 — karşılaştırıcı/çıktı devresi henüz tamamlanmadı | Uygulanamaz | Uygulanamaz |
| PFL3 | 32 | İlk karar üreten sürüm | Uygulanamaz |
| PFL2 | 32 | 0 | 0 |
| DNa02 | 32 | 4 | 3 |
| DNa03 | 32 | 5 | 1 |

En iyi ve ikinci en iyi rota puanı arasındaki fark %2 veya daha azsa tercih “beraberliğe yakın” sayıldı. DNa03 eklenince beş ham değişimin yalnızca biri, DNa02 eklenince dört ham değişimin üçü bu kurala göre kesin değişimdi. Bu değişimler ekleme sırasına bağlıdır; tek başına nöron sınıfının önemini ölçmez.

Tam sürüm 32 senaryonun 22’sinde en kısa rotayla, 19’unda en hızlı rotayla, 21’inde en düşük CO₂ rotasıyla ve 24’ünde B5 geometrik seçimle aynı rotayı seçti. Beş senaryoda (S04, S06, S16, S18, S24) en iyi iki rota puanı arasındaki fark %2 veya daha azdır (%15.6). Kod bu durumlarda yine küçük puanlı rotayı seçer, fakat %2’den küçük farkı güvenilir üstünlük sayamayız; yalnızca puanlar tam eşitse rota kimliği eşitliği bozar. B5 karşılaştırmasında berabere kalan senaryolar çıkarılınca uyum 21/27 (%77.8) oldu. S01–S32 daha önce kullanıldığı için bunlar keşif sonuçlarıdır; bağımsız doğrulama değildir.

Tam ağdan sınıf çıkarma kontrolünde P-EN çıkarılınca 4, Δ7 çıkarılınca 4, PFL2 çıkarılınca 3, DNa03 çıkarılınca 5 ham senaryo tercihi değişti. %2 kuralıyla bunların sırasıyla 3, 1, 0 ve 1’i kesin değişimdi. hΔB çıkarılınca tercih değişmedi; karar yoluna bağlı değildir. E-PG, FC2, PFL3 veya son motor çıkışı DNa02 çıkarılınca model karar üretemez. Ekleme ve çıkarma sonuçları farklıdır; etkileşim ve ekleme sırası nedeniyle bir sınıfın bağımsız “önem puanı” gibi okunmamalıdır.

Simülasyon deterministiktir: rastgele sayı üreten bir süreç yoktur ve yeniden oynatma aynı sonucu verdi (`deterministic_replay_identical=true`). Bu nedenle bu sürüm için 20 rastgele tohum/K raporu uygulanabilir değildir. Farklı parametre ve biyolojik varsayımlara duyarlılık ise ayrı konudur.

## Varsayım ve sınırlar

- LIF eşik, voltaj sıfırlama, sinaptik süre ve nüfus büyüklükleri basit hesaplama seçimleridir; tek tek gerçek hücreleri taklit ettikleri iddia edilmez.
- Δ7, PB’de ±7 sütunluk baskılayıcı bağlantı varsayımıyla temsil edildi. Bu, gerçek connectome ağırlıklarının birebir kopyası değildir.
- PFL2 anti-amaç etkinliği DNa03’e ortak kazanç girdisi verir. Yolun varlığı literatürden esinlenmiştir; bu modeldeki kazanç, male-cns sinaptik ağırlığı değildir.
- DNa03, DNa02’ye ara sinyal olarak bağlanır; son puan DNa02 sağ-sol farkından hesaplanır. Puan gerçek sinek dönüş hızıyla kalibre edilmemiştir.
- M2 ayarları ayrı dosyada tutulur: [`m2_nine_class_snn_assumptions.json`](../Source/Model/config/m2_nine_class_snn_assumptions.json).
- H01–H20 daha önceki proje çalışmalarında kullanıldığı ve sonuçları görüldüğü için M2 için bağımsız test sayılmaz. Bağımsız değerlendirme için yeni senaryolar gerekir.

## Üretilen dosyalar

- SNN: [`m2_nine_class_snn.py`](../Source/Model/m2_nine_class_snn.py)
- Ayarlar: [`m2_nine_class_snn_assumptions.json`](../Source/Model/config/m2_nine_class_snn_assumptions.json)
- Dokuz sınıfın kaynak kontrolü: [`nine_neuron_types_review.md`](nine_neuron_types_review.md)

Eski senaryo dosyaları, deney betikleri ve ham benchmark çıktıları 14 Kasım 2026 tarihli M2 temizlik çalışmasında aktif proje klasöründen çıkarıldı. Önceki sonuçların özetleri bu notta ve [M2 sürüm/duyarlılık notunda](m2_version_history_and_sensitivity.md) tutuluyor. Geri alma arşivi proje klasörünün bir üst dizinindedir.

## Temel biyoloji kaynakları

- Turner-Evans et al. (2020), E-PG/P-EN/Δ7 heading devresi: https://pmc.ncbi.nlm.nih.gov/articles/PMC8356802/
- Mussells Pires et al. (2024), FC2 amaç yönü ve PFL3 karşılaştırması: https://pmc.ncbi.nlm.nih.gov/articles/PMC10881393/
- Lyu, Abbott & Maimon (2022), *Building an allocentric travelling direction signal via vector computation*, Nature. DOI: `10.1038/s41586-021-04067-0`: https://pmc.ncbi.nlm.nih.gov/articles/PMC11104186/
- Westeinde et al. (2024), PFL2/PFL3 ve DNa02/DNa03 steering yolları: https://www.nature.com/articles/s41586-024-07039-2
