# M2 sürüm geçmişi ve duyarlılık kontrolü

**Tarih:** 14 Kasım 2026  
**Veri:** S01–S32; keşif amaçlı, bağımsız test değildir.  
**Dondurulan sürüm:** M2-v2 (ara basamak / relay topolojisi).

**Temizlik notu:** Eski rota verileri, deney betikleri ve ham benchmark dosyaları 14 Kasım 2026'da aktif proje klasöründen çıkarıldı. Aşağıdaki sayılar daha önce üretilmiş keşif sonuçlarının raporlanmış özetleridir; ham CSV'ler bu klasörde artık yoktur. Geri alma arşivi proje klasörünün bir üst dizinindeki `M2_project_cleanup_backup_2026-11-14.tar.gz` dosyasındadır.

## Mimari değişikliğin kaydı

| Sürüm | DNa03 düzeni | Karar puanı | Durum |
|---|---|---|---|
| M2-v1 | DNa03, DNa02’den ayrı paralel çıkış; iki sağ-sol farkı ortalanıyor | DNa02 ve DNa03 | Önceki rapordaki davranıştan yeniden kurulmuş; özgün kaynak kodu bulunmuyor |
| M2-v2 | DNa03, DNa02’ye ara sinyal; PFL3 ayrıca doğrudan DNa02’ye gider | Yalnız DNa02 sağ-sol farkı | Donduruldu; sonuç sonrası revizyon olduğu açıkça kaydedildi |

M2-v1’in önceki kaynak dosyası Git’te izlenmediği ve mevcut olmadığı için v1 kodu birebir tarihsel kopya değildir; önceki raporda açıklanan paralel çıkış davranışından yeniden oluşturuldu. M2-v2 ise yayımlanmış dolaylı devre düzeni ve ardından `male-cns:v1.0` sorgusunda doğrulanan DNa03→DNa02 anatomik kenarıyla uyumlu olsun diye kuruldu. Ancak mimari değişikliği S01–S32 sonuçları görüldükten sonra yapıldı. Bu nedenle M2-v1 ile v2 arasında performans üstünlüğü kıyası yapılmıyor; topoloji satırı aşağıda yalnızca keşifsel duyarlılık kontrolü olarak yer alıyor.

Sürüm dosyaları ve SHA-256 değerleri [`m2_version_history.json`](../Source/Model/versions/m2_version_history.json) içinde kayıtlıdır. Çalıştırılabilir M2-v2 arşiv kodu SHA-256: `4976ae5ef2fa8399f02a32b845c61801cd8d38fcf508a0f917de2d60404bede0`. Parametre kaydı SHA-256: `25b08ebe301240656aa11f2875983d3a6f894c4035087f8fc0391c35e1997c12`. Ham koşu manifestleri yukarıdaki geri alma arşivindedir.

Aktif giriş dosyası [`m2_nine_class_snn.py`](../Source/Model/m2_nine_class_snn.py) aynı v2 karar dinamiğini kullanır; depo yolu çözümlemesi günceldir ve `select_route()` çağrılarını SQLite’a kaydeder. Aktif dosyanın SHA-256’sı `f184d9671269a0eced2f023cca2bf8010665307a77d353da9a6db3f8351c196c`; bu ilişki `m2_version_history.json` içinde de kayıtlıdır. Dondurulmuş dosya kopyası tarihsel sürüm kaydıdır; çalıştırmalarda aktif giriş dosyası kullanılır.

## male-cns kenar doğrulaması

14 Kasım 2026 tarihli `male-cns:v1.0` sorgusu bu üç kenarı da buldu:

| Kenar | Hücre-çifti kenarı | Sinaps | Sonuç |
|---|---:|---:|---|
| PFL3→DNa03 | 24 | 468 | Doğrulandı |
| PFL2→DNa03 | 24 | 1,571 | Doğrulandı |
| DNa03→DNa02 | 2 | 552 | Doğrulandı |

Çıktı [`m2_edges_verified.csv`](../Source/Mapping/m2_edges_verified.csv) içinde. DNa03→DNa02’nin yalnız iki hücre çiftinde görünmesi, bu kenarın işlevini veya her koşuldaki etkisini tek başına kanıtlamaz. Sorgu anatomik bağlantı varlığını destekler; M2’nin kullandığı kazançlar, eşikler ve sağ-sol hesaplamasını doğrulamaz.

## Parametre ve yapı duyarlılığı

Her seferinde tek bir ayar değiştirildi; diğer ayarlar dondurulmuş M2-v2’de kaldı. “Kesin tercih değişimi”, hem nominal v2 hem de değiştirilen sürümün en iyi ve ikinci en iyi rota puanı arasında %2’den fazla marjı olan senaryoda farklı rota seçilmesidir.

| Değiştirilen ayar | Denenen değerler | Ham tercih değişimi | İki sürüm de kararlı olanlarda kesin değişim |
|---|---|---:|---:|
| LIF eşiği | 0.75 / 1.25 (nominal 1.0) | 10 / 20 | 5 / 14 |
| Zaman sabiti τ | 10 / 30 ms (nominal 20 ms) | 13 / 16 | 8 / 10 |
| PFL2 kazancı α | 0.75 / 2.25 (nominal 1.5) | 1 / 1 | 0 / 0 |
| PFL giriş kazancı çarpanı | 0.5 / 1.5 (nominal 1.0) | 11 / 4 | 9 / 1 |
| Yön hücresi sayısı | 8 / 32 (nominal 16) | 12 / 9 | 9 / 3 |
| Δ7 uzaklığı | ±3 / ±5 / ±7 sütun | 4 / 4 / 0 | 1 / 1 / 0 |
| Yanıt penceresi | 12 / 18 / 30 / 36 adım = 60 / 90 / 150 / 180 ms | 8 / 6 / 6 / 7 | 6 / 5 / 4 / 4 |
| DNa03 topolojisi | Paralel / ara basamak | 3 | 1 |

Her satırda tüm 32 senaryoda ölçüm yapıldı. Δ7 için ±3 ve ±5 aynı tercihleri verdi; mevcut 16 sütunlu kodda bu iki simetrik karşı-yan bağlantı eşdeğer hesaplandı. `parallel topology` satırı performans kıyası değil, yapısal duyarlılık denemesidir. Duyarlılık değerleri “en iyi ayarı bulmak” için kullanılmadı; ayarlar değiştirilmedi ve H01–H20 üzerinde koşu yapılmadı. Ham sonuçlar geri alma arşivindedir.

Her varyant için B5 ile ham uyum ve iki yöntemin de %2 marjin dışında olduğu senaryolardaki B5 uyumu aynı CSV’de ayrıca raporlanır. Bu ayar taramasında ham B5 uyumu yaklaşık **17–27/32**, kararlı karşılaştırma uyumu yaklaşık **52.2%–86.2%** aralığında değişti. Bu oranlar keşif setine ve tek-faktör değişimlerine aittir.

En çok tercih değişikliği eşik, zaman sabiti, genel PFL kazancı ve hücre sayısı değişimlerinde görüldü. Bu, spike nicemlemesi ve LIF uygulama seçimlerinin sonuçları etkilediğini gösterir. Duyarlılık tek faktörlü olduğundan ayarların birlikte etkisini ölçmez ve biyolojik doğruluk kanıtı değildir.

## Aşama-6 LIF ile analitik C1 karşılaştırması

Aşama-6, PFL3’ün spike tabanlı uygulamasıdır; C1 ise sürekli analitik PFL3 karşılaştırıcısıdır. S01–S32’de aynı rotayı **26/32** senaryoda seçtiler. %2 eşiğinde ikisi de kararlı olan 28 senaryoda uyum **25/28 (%89.3)** idi. Farklı seçimler S04, S07, S10, S24, S27 ve S29’daydı; S04, S24 ve S27’de modellerden en az biri %2 beraberlik bandındaydı. İki model de kararlı olduğu halde ayrışan senaryolar S07, S10 ve S29’du.

Aşama-6’nın B5 geometrik kuralıyla uyumu 23/30 (%76.7), analitik C1’in uyumu 26/29 (%89.7). LIF ağındaki 24 zaman adımı boyunca sayılan ayrık spike’lar, eşik ve zaman sabiti skoru değiştirebilir. Ancak gözlenen farkın tamamını spike nicemlemesine bağlayamayız: iki modelin transfer fonksiyonu, nüfus güncellemesi ve rota adımlarını birleştirme biçimi de aynı değildir. Senaryo bazlı ham kayıtlar geri alma arşivindedir.

## Ortak ayar değişimi: 200 çekim

M2-v2’nin tüm sayısal ayarları aynı anda, bağımsız olarak ±25% aralıklarında değiştirildi; seed `20261114`, çekim sayısı 200. Nüfus sayısı tam sayıya yuvarlanarak 12–20 arasında, Δ7 mesafesi 5/6/7 sütun olarak örneklendi; sıfır reset sabit kaldı. DNa03 relay topolojisi sabit tutuldu. Her S01–S32 senaryosunda en sık seçilen rotanın payı ve ≥90% sağlamlık kuralı uygulandı; ham kayıtlar geri alma arşivindedir.

**8/32 senaryo (%25)** aynı rotayı en az 180/200 çekimde seçti. Diğer **24/32** senaryoda en sık seçilen rotanın payı %90’a ulaşmadı. Bu parametre belirsizliği altında kararların çoğu kararlı değil; sonuçlar yine de önceden kullanılmış S01–S32’de hesaplandığı için genelleme testi değildir. Örnekleme aralıkları, hash’ler ve sabit seed geri alma arşivindeki manifestlerde kayıtlıdır.

## Rota dışı sentetik kalibrasyon

Önceden kaydedilmiş C1 eğrisi ve dönme/ayna simetrisi ölçütleriyle 27 aday ayar denendi; **hiçbiri** tüm eşikleri geçmedi. En yakın eğri uyumu NRMSE `0.179` idi; koşu öncesi sınır `0.15` idi. Bu yüzden parametre seçilmedi, M2-v2 dondurulmuş kaldı. Kalibrasyon hiçbir rota kaydı kullanmadı. Ölçütler [`m2_lif_calibration_protocol_v2.md`](m2_lif_calibration_protocol_v2.md); adayların ham sonuçları geri alma arşivindedir.

## DNa03 kazanç oranı

male-cns’te PFL2→DNa03 başına ortalama 65.46, PFL3→DNa03 başına 19.50 sinaps bulundu (oran 3.36). M2-v2’de aynı aktivite ölçeği varsayılırsa PFL2/PFL3 katsayı oranı `2×α / 3.2 = 0.94`. Bu, ağırlıkların biyolojik ölçümü değil; inceleme işaretidir. Açıklama [`m2_dna03_gain_comparison.md`](m2_dna03_gain_comparison.md) içinde.

## Beraberlik bandı

Nominal M2-v2’de S04, S06, S16, S18 ve S24’ün en iyi iki rota puanı arasındaki fark %2 veya daha azdır (**5/32 = %15.6**). Kod bu durumlarda daha küçük ham puanı seçer; yalnız puanlar tam eşitse rota kimliğine göre sıralar. %2 içindeki marjin proje kuralına göre güvenilir fark değildir. Dolayısıyla bu senaryolarda model bir rota döndürür, ancak bu rotanın diğerine anlamlı üstünlüğü gösterilmemiştir.

## Dondurma ve sınırlar

- M2-v2 dosya kopyası ve ayarları hash’leriyle arşivlendi; parametre duyarlılığı sonuç-sonrası ayar seçimi için kullanılmadı.
- M2-v1 kodu yeniden kurulmuş karşılaştırma davranışıdır, tarihsel kaynak dosyanın byte-for-byte kopyası değildir.
- S01–S32 daha önce incelendi; hiçbir sonuç doğrulama/held-out performansı olarak sunulmaz.
- Parametre hassasiyeti nominal v2’nin sağlam olmadığını gösteriyor; yeni değerlendirmede yeni senaryo kümesi ve önceden sabitlenmiş duyarlılık protokolü gerekir.
