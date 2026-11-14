# M2 bağlantı yolu için biyoloji kontrolü

**Tarih:** 14 Kasım 2026  
**Kapsam:** DNa03, PFL2→DNa03 ve hΔB bağlantılarının kaynak düzeyini ayırmak.

## Doğrudan literatürün desteklediği

- Westeinde et al. (2024), PFL3’ün DNa02’ye doğrudan ve DNa03 üzerinden dolaylı steering yoluna bağlandığı devreyi inceler. PFL2, DNa03 yoluyla steering kazancını etkileyen yolun parçasıdır. Bu, devre motifinin literatür desteğidir; M2’de kullanılan sayısal ağırlıkların doğrulanması değildir.
- Lyu, Abbott & Maimon (2022), hΔB etkinliğinin dış dünyaya göre hareket yönünü temsil ettiğine dair fizyolojik ve anatomik bulgular sunar. Çalışma ayrıca PFN girdilerinin hΔB’de birleşmesini inceler.

## Projedeki male-cns:v1.0 doğrulamaları

`Source/Mapping/m2_edges_verified.csv` kayıtlarına göre:

| Bağlantı | Hücre çiftleri | Sinaps | Ne anlama geliyor? |
|---|---:|---:|---|
| PFN alt tipleri → hΔB | 568 | 24,522 | Bu veri kümesinde anatomik girdi kaydı var. |
| hΔB → PFL3 | 10 | 32 | Anatomik bağlantı var; bu tek başına işlevsel etkisini göstermez. |
| PFL3 → DNa03 | 24 | 468 | DNa03’e PFL3 anatomik girdisi var. |
| PFL2 → DNa03 | 24 | 1,571 | Bu sorguda projedeki önceki yerel kenar tablosunda bulunmayan bağlantı doğrulandı. |
| DNa03 → DNa02 | 2 | 552 | Ara bağlantı doğrudan bu veri kümesinde görüldü; az sayıda hücre çiftine dayanıyor. |

Bağlantı adları ve sayıları `male-cns:v1.0` için geçerlidir. Literatürde kullanılan hemibrain veri kümesiyle aynı veri değildir. PFL2→DNa03 ve DNa03→DNa02 kenarları 14 Kasım 2026 tarihli sorguyla ayrıca doğrulandı; sorgu çıktısı `Source/Mapping/m2_edges_verified.csv` dosyasındadır. “Verified” burada bu veri kümesinde sinaptik bağlantı bulunduğunu ifade eder; tek başına fizyolojik etkiyi veya M2’deki kazanç değerlerini doğrulamaz.

## Model varsayımları ve açık kalanlar

- M2-v2, PFL2 ve PFL3 sinyallerini DNa03’e; DNa03’ü DNa02’ye bağlayarak dolaylı yolu hesaplamalı biçimde temsil eder. Üç kenar da erkek CNS connectome’unda doğrulandı; M2’deki kazançlar ve LIF eşikleri ise mühendislik varsayımlarıdır.
- hΔB ayrı bir spike nüfusu olarak çalışır ama karar puanına katılmaz. Anatomik hΔB→PFL3 bağlantısının modeldeki etkisi bilinçli olarak çözümlenmemiştir.
- Δ7’nin ±7 sütun bağlantı şablonu gerçek ağırlık matrisi değil, soyutlamadır.
- Bu nedenle model etiketi **“sekiz sınıflı karar yolu + paralel hΔB kaydı”** olmalıdır.
- Sürüm geçmişi ve duyarlılık sonuçları: [`m2_version_history_and_sensitivity.md`](m2_version_history_and_sensitivity.md).
- DNa03 giriş kazançları ile anatomik sinaps sayılarının ihtiyatlı kıyası: [`m2_dna03_gain_comparison.md`](m2_dna03_gain_comparison.md).

## Kaynaklar

- Westeinde et al. (2024), *Transforming a head direction signal into a goal-oriented steering command*, Nature. [Makale](https://www.nature.com/articles/s41586-024-07039-2)
- Lyu, Abbott & Maimon (2022), *Building an allocentric travelling direction signal via vector computation*, Nature. DOI: `10.1038/s41586-021-04067-0`. [Makale](https://www.nature.com/articles/s41586-021-04067-0)
- Lu et al. (2022), *Transforming representations of movement from body- to world-centric space*, Nature. DOI: `10.1038/s41586-021-04191-x`. [Makale](https://www.nature.com/articles/s41586-021-04191-x)
- Proje connectome kenar tablosu: `Source/Mapping/m2_edges_verified.csv`.
