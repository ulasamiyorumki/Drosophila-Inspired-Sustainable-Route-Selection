# Drosophila İlhamlı Sürdürülebilir Rota Seçimi

> **Güncel uygulama notu (14 Kasım 2026):** Bu README'nin 1–16. bölümleri başlangıç proje tasarımını anlatır; içindeki rota maliyetlerini kullanan MVP ve “önerilen mimari” bölümleri mevcut uygulamanın birebir tarifi değildir. Çalışan prototip M2-v2'dir: dokuz adlandırılmış nöron sınıfı hesaplanır, ancak hΔB rota kararına bağlanmadığı için karar yolu sekiz sınıftır. Model, rota adımlarının yön/varış yönü girdilerini LIF devresinden geçirip süreyle ağırlıklandırılmış sağ-sol DNa02 çıktı farkı en düşük olan rotayı seçer. Mesafe ve CO₂ karar skorunda kullanılmaz; süre yalnızca adım skorlarını ağırlıklandırır. M2 keşif amaçlı bir mühendislik soyutlamasıdır ve biyolojik olarak doğrulanmış değildir. Güncel ayrıntı: [`docs/nine_class_snn_review_2026-11-14.md`](docs/nine_class_snn_review_2026-11-14.md); M2 varsayımları: [`Mapping Tablosu/Drosophila_Mapping_ve_Minimum_SNN.xlsx`](Mapping%20Tablosu/Drosophila_Mapping_ve_Minimum_SNN.xlsx).

Meyve sineği (*Drosophila melanogaster*) navigasyon mekanizmalarından ilham alan hesaplamalı bir rota seçimi modeli geliştirmeyi amaçlayan disiplinlerarası bir mühendislik tasarım projesi.

## 1. Proje Özeti

Rota seçimi, birden fazla kriterin dikkate alınmasını gerektiren bir karar problemidir. En kısa rota her zaman en hızlı rota değildir. Benzer şekilde, en hızlı rota da her zaman en düşük tahmini CO₂ emisyonuna sahip olmayabilir.

Bu proje, **Drosophila ilhamlı bir Spiking Neural Network (SNN) geliştirerek önceden belirlenmiş alternatif karayolu rotaları arasından seçim yapmayı** amaçlamaktadır. Model, meyve sineğinin navigasyonunda rol oynayan biyolojik mekanizmalar ve sinir devreleri üzerine yapılan bilimsel araştırmalardan yararlanacaktır.

Önerilen sistem, meyve sineğinin tüm beynini simüle etmek veya sıfırdan karayolu rotaları oluşturmak yerine, mevcut alternatif rotalar arasından seçim yapacaktır. Bunun için seçilmiş biyolojik navigasyon mekanizmalarından ilham alan basitleştirilmiş bir SNN kullanılacaktır.

Modelin seçtiği rota, daha sonra geleneksel rota seçimi yöntemleriyle, özellikle en kısa rota ve en hızlı rota yöntemleriyle karşılaştırılacaktır.

Rota seçimleri üç temel ölçüt üzerinden değerlendirilecektir:

- **Mesafe:** Rotanın kilometre cinsinden uzunluğu.
- **Seyahat Süresi:** Tahmini yolculuk süresi.
- **CO₂ Emisyonu:** Rota için tahmin edilen karbondioksit emisyonu.

SNN'nin rota seçimi, daha kısa mesafeyi, daha kısa seyahat süresini veya daha düşük CO₂ emisyonunu zorunlu olarak tercih etmesini sağlayacak önceden belirlenmiş ağırlıklarla yönlendirilmeyecektir. Bunun yerine, modelin kendi seçim davranışı incelenecek ve seçimlerin sonuçları daha sonra belirlenen ölçütlerle değerlendirilecektir.

Proje, biyolojik mekanizmalardan ilham alan modelin mutlaka daha iyi veya daha sürdürülebilir rotalar seçeceğini varsaymamaktadır. Amaç, modelin karar verme davranışını incelemek ve seçimlerinin sonuçlarını değerlendirmektir.

## 2. Araştırma Sorusu

**Drosophila ilhamlı bir Spiking Neural Network, geleneksel yöntemlerden farklı rota seçim kararları verebilir mi ve bu farklılıklar mesafeyi, tahmini seyahat süresini ve tahmini CO₂ emisyonlarını nasıl etkiler?**

### Destekleyici Sorular

- Drosophila'nın navigasyonunda hangi biyolojik mekanizmalar ve sinir devreleri rol oynar?
- Seçilen sinir devrelerinin özellikleri hesaplamalı olarak nasıl temsil edilebilir?
- İlk SNN prototipini geliştirmek için gerekli en küçük sinir devresi hangisidir?
- Seçilen sinir devresi ve bağlantıları mevcut konnektom verileriyle nasıl incelenebilir?
- Modelin rota seçimleri en kısa rota ve en hızlı rota yöntemleriyle nasıl karşılaştırılabilir?
- Mesafe, seyahat süresi ve tahmini CO₂ emisyonları arasında hangi ödünleşimler ortaya çıkar?
- Model hangi test senaryolarında geleneksel yöntemlerden farklı kararlar verir?

## 3. Projenin Hedefleri

Projenin temel hedefleri şunlardır:

1. Drosophila navigasyonunda yer alan biyolojik mekanizmaları araştırmak.
2. Navigasyonla ilişkili nöronları ve sinir devrelerini belirlemek.
3. İlk SNN prototipi için uygun en küçük sinir devresini belirlemek.
4. Seçilen nöronlar arasındaki bağlantıları incelemek için mevcut konnektom verilerini araştırmak.
5. Bilimsel literatürle desteklenen biyolojik ilişkiler ile konnektom verileri üzerinden doğrulanan bağlantıları birbirinden ayırmak.
6. Seçilen biyolojik ilkeleri basitleştirilmiş bir hesaplamalı modele dönüştürmek.
7. Alternatif karayolu rotalarını ve ilgili özelliklerini içeren standartlaştırılmış bir veri seti hazırlamak.
8. Drosophila ilhamlı bir rota seçimi SNN'si geliştirmek.
9. Karşılaştırma amacıyla en kısa rota ve en hızlı rota yöntemlerini uygulamak.
10. Rota seçimlerini mesafe, tahmini seyahat süresi ve tahmini CO₂ emisyonları üzerinden değerlendirmek.
11. Sonuçları karşılaştırmak ve modelin varsayımlarını, sınırlamalarını ve performansını belgelemek.

## 4. Biyolojik Arka Plan

Meyve sinekleri navigasyon sırasında birden fazla duyusal ve sinirsel mekanizmadan yararlanır.

**Merkezi Kompleks (Central Complex, CX)** ve ilişkili sinir devreleri, yönelim bilgisinin temsil edilmesi ve navigasyonla ilgili hesaplamaların desteklenmesi gibi süreçlerde önemli roller oynar.

Bu projede, ilgili biyolojik mekanizmalar araştırılarak hesaplamalı modele temel oluşturabilecek yönetilebilir bir sinir devresi alt kümesi belirlenecektir.

İncelenecek aday nöron türleri ve devre bileşenleri şunlardır:

- **E-PG nöronları:** Yön bilgisinin temsil edilmesiyle ilişkilidir.
- **P-EN nöronları:** Açısal entegrasyon sırasında yön temsilinin güncellenmesiyle ilişkilidir.
- **Δ7 nöronları:** Yön temsilinin kararlılığındaki olası rolleri açısından incelenecektir.
- **PFNd/PFNv nöronları:** Hareketle ilişkili bilgi işleme ve koordinat sistemleri arasındaki dönüşümler açısından incelenecektir.
- **hΔB nöronları:** Navigasyonla ilişkili bilgi işleme süreçlerindeki rolleri açısından incelenecektir.
- **PFL3 nöronları:** Hedefe yönelik yönlendirme davranışındaki rolleri açısından incelenecektir.

Bu roller ilgili bilimsel literatürle desteklenmelidir. Nihai devre, bu aday nöron türlerinin tamamını otomatik olarak içermeyecektir. Seçim; biyolojik kanıtlara, mevcut konnektom verilerine ve işlevsel bir hesaplamalı modelin gereksinimlerine göre yapılacaktır.

Proje iki kavramı birbirinden ayıracaktır:

1. **Biyolojik işlev:** Bir nöronun veya devrenin meyve sineğinde yaptığı bildirilen işlev.
2. **Hesaplamalı rol:** Bu işlevin önerilen SNN içinde nasıl basitleştirilerek temsil edildiği.

Örneğin, biyolojik sistemdeki yön temsili hesaplamalı modelde dairesel bir durum temsiliyle ifade edilebilir. Ancak bu, modelin biyolojik mekanizmayı bütünüyle yeniden ürettiği anlamına gelmez; bu, mühendislik kapsamında yapılan bir modelleme tercihidir.

Proje, biyolojik navigasyondan ilham almayı hedeflemekte; biyolojik sistemi bütünüyle yeniden üretmeyi amaçlamamaktadır.

## 5. Proje Kapsamı

### Kapsam Dahilinde

- Drosophila navigasyonunun ve ilgili sinir devrelerinin araştırılması.
- Yönetilebilir bir biyolojik mekanizma alt kümesinin seçilmesi.
- İlk SNN prototipi için gerekli en küçük devrenin belirlenmesi.
- Açık erişimli konnektom verilerinin ve nöron açıklamalarının incelenmesi.
- Aday sinir bağlantılarının mümkün olduğunda doğrulanması.
- Literatürle desteklenen bilgiler ile doğrulanmış verilerin ayrılması.
- Seçilen sinir devrelerinin hesaplamalı olarak temsil edilmesi.
- Basitleştirilmiş bir Spiking Neural Network geliştirilmesi.
- Önceden belirlenmiş alternatif karayolu rotalarının değerlendirilmesi.
- Biyolojik mekanizmalardan ilham alan bir rota seçimi yönteminin geliştirilmesi.
- En kısa rota ve en hızlı rota yöntemlerinin uygulanması.
- Rota verilerinin hazırlanması ve kaynaklarının belgelenmesi.
- Mesafe, tahmini seyahat süresi ve tahmini CO₂ emisyonlarının değerlendirilmesi.
- Farklı rota seçim senaryolarının test edilmesi.
- Sonuçların karşılaştırılması ve ödünleşimlerin incelenmesi.

### Kapsam Dışında

Projenin uygulanabilirliğini korumak amacıyla aşağıdakiler temel hedefler arasında değildir:

- Drosophila beyninin veya sinir sisteminin tamamının simüle edilmesi.
- Tüm konnektomdaki her nöronun ve bağlantının işlenmesi.
- Biyolojik navigasyon sisteminin tam fizyolojik doğrulukla yeniden üretilmesi.
- Meyve sineklerinin insan karayolu ağlarında gezindiğinin iddia edilmesi.
- Google Maps gibi hizmetlerin tescilli rota seçimi algoritmalarının yeniden üretilmesi.
- Önerilen modelin geleneksel yöntemlerden daha iyi performans göstermesinin zorunlu tutulması.
- Seçilen rotaların daha düşük CO₂ emisyonuna sahip olacağının garanti edilmesi.
- Tamamen işlevsel ve gerçek zamanlı bir navigasyon uygulaması geliştirilmesi.
- Kapsamlı canlı trafik verilerinin sisteme entegre edilmesinin zorunlu tutulması.
- Araçların gerçek emisyonlarının doğrudan ölçülmesi.

Temel hedef, uygulanabilir, yorumlanabilir ve test edilebilir bir mühendislik modeli geliştirmektir.

## 6. Önerilen Sistem Mimarisi

Sistem; biyolojik araştırma, sinir devresi eşlemesi, hesaplamalı modelleme, rota seçimi ve performans değerlendirmesi aşamalarından oluşacaktır.

         Drosophila Navigasyon Araştırması
                       |
                       v
              Aday Sinir Devreleri
                       |
                       v
             Minimum Devrenin Belirlenmesi
                       |
                       v
               Konnektom Doğrulaması
                       |
                       v
        Biyolojik-Hesaplamalı Eşleştirme
                       |
                       v
          Basitleştirilmiş SNN Modeli
                       |
                       v
       Önceden Belirlenmiş Alternatif Rotalar
                       |
                       v
                  Rota Seçimi
                       |
                       v
                 Seçilen Rota
                       |
                       v
              Performans Değerlendirmesi
                       |
                       v
          Mesafe | Süre | Tahmini CO₂
                       |
                       v
             Temel Yöntemlerle Karşılaştırma
                       |
                       v
                Deneysel Analiz

Biyolojik araştırma ve sinir devresi eşlemesi hesaplamalı modelin geliştirilmesine yön verecektir. Rota veri seti ise modelin değerlendireceği alternatifleri sağlayacaktır.
Rota bilgilerinin SNN'ye nasıl aktarılacağı, biyolojik mekanizmalar ve kullanılabilir veriler incelendikten sonra kesinleştirilecektir.
Modelin çıktısının seçilmiş bir rotaya nasıl dönüştürüleceği açık bir mühendislik eşlemesiyle tanımlanmalıdır. Bu eşleme, biyolojik kanıtlardan ayrı olarak belgelenmelidir.
Mesafe ve tahmini CO₂ emisyonu rota seçildikten sonra değerlendirme ölçütüdür. Güncel M2’de adım süresi, rota boyunca hesaplanan sinirsel çıktıları ağırlıklandırır; model süreyi en aza indirmeye çalışmaz. M2 karar puanında mesafe ve CO₂ hedefi yoktur.
7. Önerilen İş Akışı
Aşama 1 — Biyolojik Araştırma
Drosophila'nın navigasyon davranışı, yön temsil mekanizmaları, duyusal bilgi, yol entegrasyonu ve ilgili sinir devreleri araştırılacaktır.
Beklenen çıktı: İlgili biyolojik mekanizmaları, aday sinir devrelerini, bildirilen işlevlerini ve bilimsel kaynaklarını açıklayan kısa bir doküman.
Aşama 2 — Sinir Devresi Eşlemesi ve Doğrulaması
Seçilen nöronlar ve devreler arasındaki bağlantılar mevcut konnektom verileri kullanılarak incelenecektir.
Veri erişilebilirliğine bağlı olarak nöron açıklamaları, bağlantı yönleri ve sinaps sayıları değerlendirilecektir.
İlk devre şu ölçütler dikkate alınarak belirlenecektir:
- Modellenen biyolojik navigasyon mekanizmasıyla ilişkisi.
- Bilimsel literatürdeki kanıtların durumu.
- Konnektom verilerinde bulunan bağlantı bilgileri.
- Basitleştirilmiş bir SNN olarak uygulanabilirliği.
- Prototipin işlevsel olması için gerekli asgari özellikler.
Mevcut veri setinde doğrulanamayan bir bağlantı, biyolojik olarak kesinlikle mevcut değilmiş gibi sınıflandırılmayacak; doğrulanamadı olarak işaretlenecektir.
Sinaps sayıları doğrudan sinaptik güç ölçüsü olarak kabul edilmeyecektir.
Beklenen çıktılar:
- Yapılandırılmış nöron ve bağlantı eşleştirme tablosu.
- Konnektom doğrulama tablosu.
- Önerilen minimum sinir devresi.
- Minimum devre diyagramı.
- Varsayımlar, belirsizlikler ve veri sınırlamaları listesi.
Aşama 3 — Rota Verilerinin Hazırlanması
Önceden belirlenmiş alternatif karayolu rotalarını içeren standartlaştırılmış bir veri seti hazırlanacaktır.
Veri seti şu bilgileri içerebilir:
- Başlangıç ve varış noktaları.
- Rota kimliği.
- Kilometre cinsinden mesafe.
- Dakika cinsinden tahmini seyahat süresi.
- Kilogram cinsinden tahmini CO₂ emisyonu.
- Rota veri kaynağı.
- Veri toplama tarihi.
- CO₂ tahmin yöntemi ve varsayımları.
Adil bir karşılaştırma yapılabilmesi için tüm rota seçimi yöntemleri aynı aday rotaları kullanacaktır.
Gerçek veriler, API üzerinden elde edilen veriler ve sentetik veriler birbirinden açıkça ayrılacaktır.
Beklenen çıktı: Temiz, standartlaştırılmış ve belgelenmiş bir rota veri seti.
Aşama 4 — SNN Modelinin Geliştirilmesi
Seçilen biyolojik ilkeler basitleştirilmiş bir hesaplamalı modele dönüştürülecektir.
Seçilen devreye bağlı olarak nöronlar, zamana bağlı membran potansiyelleri ve spike üretimi olan hesaplamalı birimler şeklinde temsil edilebilir. İlk uygulama için Leaky Integrate-and-Fire (LIF) modeli değerlendirilebilir.
Nöronlar veya işlevsel birimler düğümler, aralarındaki bağlantılar ise yönlü kenarlar şeklinde temsil edilebilir.
Uygulamada aşağıdaki unsurlar birbirinden ayrılacaktır:
- Biyolojik literatürle desteklenen bağlantılar.
- Mevcut konnektom verileriyle doğrulanan bağlantılar.
- Hesaplamayı uygulanabilir kılmak için yapılan basitleştirme varsayımları.
SNN, seçilen navigasyon mekanizmasının gerektirdiği girdileri alacak ve önceden belirlenmiş alternatif rotalar arasından bir seçim üretecektir.
Girdi temsili, devre dinamikleri ve nöral aktivitenin seçilen rotaya nasıl dönüştürüldüğü açıkça belgelenecektir.
SNN'nin belirli bir rotayı seçmesini zorlamak amacıyla mesafe, seyahat süresi veya CO₂ emisyonu ağırlıkları kullanılmayacaktır.
Beklenen çıktı: Çalışan bir Drosophila ilhamlı SNN rota seçimi modeli; devre temsili, parametreleri ve belgelenmiş varsayımlarıyla birlikte.
Aşama 5 — Temel Yöntemlerin Uygulanması
Karşılaştırma amacıyla iki temel yöntem uygulanacaktır:
- En Kısa Rota: Mesafesi en düşük olan aday rotayı seçer.
- En Hızlı Rota: Tahmini seyahat süresi en düşük olan aday rotayı seçer.
Veriler uygunsa tahmini CO₂ emisyonu en düşük olan rota da ek bir referans olarak kullanılabilir.
Bu yöntemler değerlendirme için referans olacaktır; SNN'nin kararını belirlemeyecektir.
Beklenen çıktı: SNN ile aynı aday rotaları kullanan, çalışan temel karşılaştırma yöntemleri.
Aşama 6 — Test ve Değerlendirme
Model farklı rota seçim senaryolarında test edilecektir.
Her senaryoda SNN'nin seçtiği rota, önceden belirlenmiş ölçütler kullanılarak en kısa rota ve en hızlı rota yöntemleriyle karşılaştırılacaktır.
Değerlendirmede aşağıdaki sorular incelenecektir:
- SNN, temel yöntemlerden biriyle aynı rotayı seçiyor mu?
- Seçilen rotanın mesafesi referans rotalardan nasıl farklılaşıyor?
- Tahmini seyahat süresi nasıl farklılaşıyor?
- Tahmini CO₂ emisyonları referans rotalarla karşılaştırıldığında nasıl değişiyor?
- Modelin kararları farklı test koşullarında değişiyor mu?
- Gerekli durumlarda tekrarlanan çalıştırmalarda sonuçlar ne kadar tutarlı?
SNN tarafından seçilen bir rotanın kendiliğinden daha iyi veya daha kötü olduğu varsayılmayacaktır. Sonuçlar gözlemlenen çıktılar ve belgelenmiş sınırlamalar doğrultusunda yorumlanacaktır.
Beklenen çıktı: Deneysel sonuçlar, temel yöntemlerle karşılaştırmalar ve gözlemlenen ödünleşimlerin analizi.
8. Veri Kaynakları
8.1. Drosophila Konnektomu
İlgili sinir devrelerinin bağlantılarını incelemek için açık erişimli konnektom verilerinden yararlanılacaktır.
Janelia Male CNS Connectome
- Proje Bilgileri
- Konnektom Veri İndirme Sayfası
- neuPrint Arayüzü
- 3B Konnektom Görüntüleyicisi
Konnektom seçici olarak kullanılacaktır. Tüm veri setini işlemek yerine biyolojik araştırmayla ilişkili nöronlara ve devrelere odaklanılacaktır.
Her aday bağlantı için mevcut kanıtlar, kaynak nöron, hedef nöron, bağlantı yönü ve erişilebildiği durumlarda sinaps sayısı kaydedilecektir.
Aşağıdaki kategoriler birbirinden ayrılacaktır:
- Bilimsel literatürde açıklanan bağlantılar.
- Seçilen konnektom veri setinde gözlemlenen bağlantılar.
- Doğrulanamayan bağlantılar.
- Hesaplamalı model için yapılan varsayımlar.
Bir bağlantının Male CNS veri setinde bulunup bulunmaması; nöron tanımlamasına, açıklamalara, veri setinin kapsamına ve sorgulama sınırlamalarına bağlı olabilir. Bir bağlantının doğrulanamaması, tek başına biyolojik olarak mevcut olmadığını kanıtlamaz.
Sinaps sayıları dikkatli yorumlanacak ve doğrudan işlevsel bağlantı gücü ölçüsü olarak kabul edilmeyecektir.
8.2. Biyolojik Literatür
Navigasyon mekanizmalarını belirlemek ve sinir devresi bilgilerini yorumlamak için bilimsel yayınlardan ve sinirbilim kaynaklarından yararlanılacaktır.
Başlangıç kaynakları:
- Green ve Maimon (2018), Current Opinion in Neurobiology. DOI: 10.1016/j.conb.2018.06.010
- Lu ve arkadaşları (2022), Nature. DOI: 10.1038/s41586-021-04191-x
- Westeinde ve arkadaşları (2024), Nature. https://www.nature.com/articles/s41586-024-07039-2
- Central Complex Connectome Research
Ek kaynaklar biyolojik araştırma ve sinir devresi eşlemesi dokümanlarında belirtilecektir.
Belirli biyolojik işlevler ve bağlantılar, yalnızca nöron isimlerinden hareketle varsayılmayacak; ilgili bilimsel kaynaklarla desteklenecektir.
8.3. Karayolu Rota Verileri
Alternatif rotalar uygun harita veya yönlendirme kaynaklarından toplanacaktır.
Olası kaynaklar:
- OpenStreetMap
- OpenStreetMap verilerini kullanan açık kaynaklı rota araçları.
- Veri erişimi ve kullanım koşulları uygun olan diğer yönlendirme hizmetleri.
Kullanılan veri kaynağı ve veri toplama yöntemi belgelenecektir.
Gerçek veriler, API üzerinden elde edilen veriler ve sentetik veriler birbirinden açıkça ayrılacaktır.
Tüm yöntemler her test durumu için aynı aday rota kümesini kullanacaktır.
8.4. CO₂ Emisyon Tahmini
CO₂ emisyonları belgelenmiş bir yöntem ve açık varsayımlar kullanılarak tahmin edilecektir.
Veri erişilebilirliğine bağlı olarak araç türü, rota mesafesi, hız, yakıt tüketimi ve emisyon faktörleri hesaba katılabilir.
Seçilen yöntem tüm aday rotalara tutarlı biçimde uygulanmalıdır.
CO₂ değerleri, araçların gerçek emisyonlarının doğrudan ölçümü değil, tahmin olarak raporlanacaktır.
Tahmin yönteminin sınırlamaları belgelenecektir.
9. Performans Metrikleri
Rota seçim sonuçlarını değerlendirmek için aşağıdaki ölçütler kullanılacaktır.
Metrik	Birim	Amaç
Mesafe	km	Seçilen rotanın uzunluğunu ölçmek.
Tahmini Seyahat Süresi	dakika	Tahmini yolculuk süresini ölçmek.
Tahmini CO₂ Emisyonu	kg CO₂	Seçilen rotanın tahmini çevresel etkisini değerlendirmek.
Mesafe Farkı	%	Seçilen rotayı en kısa rota referansıyla karşılaştırmak.
Seyahat Süresi Farkı	%	Seçilen rotayı en hızlı rota referansıyla karşılaştırmak.
CO₂ Farkı	%	Tahmini emisyonları belirtilen bir referansla karşılaştırmak.
En Kısa Rota ile Aynı Seçim	Evet/Hayır	SNN'nin en kısa rota yöntemiyle aynı rotayı seçip seçmediğini belirlemek.
En Hızlı Rota ile Aynı Seçim	Evet/Hayır	SNN'nin en hızlı rota yöntemiyle aynı rotayı seçip seçmediğini belirlemek.
En Düşük CO₂ Rotası ile Aynı Seçim	Evet/Hayır	SNN'nin tahmini emisyonu en düşük olan adayı seçip seçmediğini belirlemek.


Yüzdelik Fark Formülleri
Mesafe Farkı
((Seçilen Rota Mesafesi - En Kısa Rota Mesafesi)
 / En Kısa Rota Mesafesi) × 100

Seyahat Süresi Farkı
((Seçilen Rota Süresi - En Hızlı Rota Süresi)
 / En Hızlı Rota Süresi) × 100

CO₂ Farkı
((Seçilen Rota CO₂ - Referans Rota CO₂)
 / Referans Rota CO₂) × 100

CO₂ karşılaştırmasında kullanılan referans rota açıkça belirtilmelidir.
Pozitif bir yüzdelik fark, seçilen rotanın ilgili ölçütte referanstan daha yüksek bir değere sahip olduğunu gösterir. Negatif fark ise daha düşük bir değeri ifade eder.
Referans değer sıfırsa veya mevcut değilse yukarıdaki formül kullanılmamalıdır. Bunun yerine sınırlama belirtilmeli ve uygun bir alternatif karşılaştırma raporlanmalıdır.
Bu ölçütler rota seçimi tamamlandıktan sonra değerlendirme amacıyla kullanılacaktır. SNN'nin kararını belirleyen ağırlıklı bir puana dönüştürülmeyecektir.
10. Test Senaryoları
Modelin rota seçimi davranışını incelemek amacıyla farklı senaryolar kullanılacaktır.
Örnek senaryolar:
1. En Kısa ve En Hızlı Rotaların Farklı Olması: Mesafesi en düşük rota ile tahmini seyahat süresi en düşük rota birbirinden farklıdır.
2. Daha Uzun Ancak Daha Düşük Tahmini CO₂ Emisyonlu Rota: Daha uzun bir alternatifin tahmini emisyonu daha düşüktür.
3. Ölçütlere Göre En İyi Rotaların Farklı Olması: En kısa, en hızlı ve en düşük CO₂ emisyonlu rotalar birbirinden farklıdır.
4. Yön Bilgisinin Değişmesi: Model destekliyorsa yön veya heading ile ilgili girdiler değiştirilir.
5. Aday Rota Sayısının Artması: Modelin seçebileceği alternatif rota sayısı artırılır.
6. Tekrarlanan Çalıştırmalar: Uygun olduğunda aynı senaryo birden fazla kez çalıştırılarak SNN kararlarının tutarlılığı incelenir.
7. Eşit Rota Özellikleri: İki veya daha fazla aday rota bir veya daha fazla ölçütte eşit ya da birbirine çok yakın değerlere sahiptir.
Nihai test veri seti ve değerlendirme yöntemi ayrıca belgelenecektir.
Bu senaryolar belirli bir sonucu garanti etmek için değil, modelin davranışını incelemek için kullanılacaktır.
11. Disiplinler Arası Ekip Sorumlulukları
Moleküler Biyoloji ve Genetik
- Drosophila navigasyon davranışını araştırmak.
- İlgili biyolojik mekanizmaları ve sinir devrelerini belirlemek.
- Seçilen nöronların ve devrelerin bildirilen biyolojik işlevlerini açıklamak.
- Bilimsel kaynaklarla desteklenen kısa bir biyolojik araştırma dokümanı hazırlamak.
- Hesaplamalı soyutlamaların bilimsel kanıtlarla tutarlı olup olmadığını incelemek.
Biyomedikal Mühendisliği
- Seçilen nöronlar ve devreler arasındaki bağlantıları araştırmak.
- Mevcut konnektom verilerini incelemek.
- Nöron ve bağlantı eşleştirme tablosunu hazırlamak.
- Erişilebildiği durumlarda kaynak nöron, hedef nöron, bağlantı yönü ve sinaps sayılarını kaydetmek.
- İlk SNN prototipi için uygulanabilir minimum devrenin belirlenmesine yardımcı olmak.
- Doğrulanmış verileri varsayımlardan ve doğrulanamayan bağlantılardan ayırmak.
- Veri sınırlamalarını ve modelleme varsayımlarını belgelemek.
- Minimum devre diyagramını hazırlamak.
Yazılım Geliştirme
- Geliştirme ortamını ve bağımlılıkları belirlemek.
- Rota veri yapılarını ve veri işleme altyapısını hazırlamak.
- Veri doğrulama ve ön işleme süreçlerini geliştirmek.
- En kısa rota ve en hızlı rota yöntemlerini uygulamak.
- Drosophila ilhamlı SNN modelini geliştirmek.
- Model çıktısını seçilen aday rotaya dönüştüren eşlemeyi uygulamak.
- Modeli rota veri setiyle bütünleştirmek.
- Tekrarlanabilir değerlendirme çıktıları üretmek.
- GitHub deposunu ve teknik dokümantasyonu yönetmek.
Endüstri Mühendisliği
- Performans metriklerini ve karşılaştırma yöntemlerini belirlemek.
- Rota seçim test senaryolarını tasarlamak.
- Rota test verilerini hazırlamak ve belgelemek.
- CO₂ tahmin yöntemini ve varsayımlarını belirlemek.
- SNN'nin seçimlerini temel rotalarla karşılaştırmak.
- Mesafe, seyahat süresi ve tahmini CO₂ emisyonlarındaki farkları analiz etmek.
- Ölçütlerden birinin diğerlerine üstün gelmesini varsaymadan ödünleşimleri incelemek.
- Deneysel bulguları özetlemek.
12. Beklenen Çıktılar
Proje kapsamında aşağıdaki çıktıların oluşturulması beklenmektedir:
1. Biyolojik Navigasyon Araştırması Dokümanı.
2. Sinir Devresi Eşleştirme Tablosu.
3. Konnektom Doğrulama Tablosu.
4. Minimum SNN Devre Diyagramı.
5. Belgelenmiş Modelleme Varsayımları ve Sınırlamalar.
6. Standartlaştırılmış Rota Veri Seti.
7. Drosophila İlhamlı SNN Rota Seçimi Modeli.
8. En Kısa Rota ve En Hızlı Rota Temel Yöntemleri.
9. Rota Seçimi Değerlendirme Çerçevesi.
10. Deneysel Sonuçlar ve Temel Yöntemlerle Karşılaştırmalar.
11. Mesafe, Seyahat Süresi ve Tahmini CO₂ Ödünleşimlerinin Analizi.
12. Nihai Teknik Rapor.
Bu çıktılar birlikte önerilen sistemin mühendislik tasarımını, uygulamasını ve değerlendirmesini belgeleyecektir.
13. Varsayımlar ve Sınırlamalar
Projenin önemli sınırlamaları şunlardır:
- Hesaplamalı model biyolojik navigasyon mekanizmalarını basitleştirecektir.
- Seçilen sinir devreleri Drosophila navigasyonundaki tüm mekanizmaları temsil etmeyebilir.
- Konnektom bağlantıları tek başına sinir dinamiklerini veya biyolojik işlevi tam olarak açıklamaz.
- Mevcut konnektom, literatürde bildirilen her bağlantıyı doğrulamayabilir.
- Biyolojik devre özelliklerinin hesaplamalı işlevlere dönüştürülmesi açık modelleme varsayımları gerektirir.
- Nöral aktivitenin insan karayolu rotası seçimine dönüştürülmesi bir mühendislik soyutlamasıdır.
- Drosophila biyolojik olarak insan karayolu ağlarında gezinmez; proje seçilmiş navigasyon ilkelerini farklı bir problem alanına uygular.
- SNN'nin çıktısı mimarisine, parametrelerine, girdi temsiline ve rota seçimi eşlemesine bağlı olabilir.
- Mevcut rota ve seyahat süresi verileri gerçek trafik koşullarının tamamını temsil etmeyebilir.
- CO₂ tahminleri kullanılan yönteme ve varsayımlara bağlıdır.
- Sonuçlar aday rota sayısına ve rotaların özelliklerine bağlı olabilir.
- Geleneksel yöntemlerden farklı karar vermek otomatik olarak daha iyi performans anlamına gelmez.
- Daha düşük tahmini CO₂ emisyonu, bir rotanın tüm ölçütlerde daha iyi olduğu anlamına gelmez.
- En kısa ve en hızlı rota yöntemleri SNN için zorunlu hedefler değil, karşılaştırma referanslarıdır.
Deneysel sonuçlar yorumlanırken bu sınırlamalar dikkate alınacaktır.
14. Tekrarlanabilirlik ve Proje Yönetimi
Tekrarlanabilir deneyleri desteklemek için:
- Kaynak kodu ve veri hazırlama betikleri sürüm kontrolü altında tutulacaktır.
- Veri kaynakları ve erişim tarihleri belgelenecektir.
- Rota özellikleri için tutarlı ölçü birimleri kullanılacaktır.
- Gerçek, API üzerinden elde edilen ve sentetik veriler birbirinden ayrılacaktır.
- Eksik değerler ve ön işleme kararları belgelenecektir.
- CO₂ tahmin varsayımları kaydedilecektir.
- Karşılaştırılan tüm yöntemler aynı aday rotaları kullanacaktır.
- Model yapılandırmaları ve parametreleri kaydedilecektir.
- Sinir devrelerine ilişkin kaynaklar ve doğrulama durumları belgelenecektir.
- Deneysel sonuçlar yapılandırılmış bir formatta saklanacaktır.
- API anahtarları, kimlik bilgileri ve diğer gizli bilgiler depoya yüklenmeyecektir.
Büyük veri setleri, depo boyutu veya lisans koşulları nedeniyle GitHub dışında tutulabilir. Bu durumda gerekli verilere nasıl erişileceği dokümante edilecektir.
15. Gelecekteki Çalışmalar
Zaman ve kaynaklar elverirse aşağıdaki geliştirmeler değerlendirilebilir:
- İlgisi ve bağlantıları doğrulanan ek sinir devrelerinin modele dahil edilmesi.
- Sinir bağlantılarının alternatif hesaplamalı temsillerinin test edilmesi.
- Daha ayrıntılı sinir dinamiklerinin incelenmesi.
- Nöral aktivite ile aday rota seçimi arasındaki farklı eşleme yöntemlerinin denenmesi.
- Ek rota özelliklerinin değerlendirilmesi.
- Farklı coğrafi bölgelerde testler yapılması.
- Daha ayrıntılı trafik ve araç emisyon modellerinin araştırılması.
- Rota seçim kararlarını görselleştiren bir kullanıcı arayüzü geliştirilmesi.
Bu geliştirmeler isteğe bağlıdır. Öncelik, temel modelin tamamlanması ve değerlendirilmesidir.
16. Projenin Beklenen Katkısı
Bu proje, biyolojik navigasyon araştırmalarını hesaplamalı karar verme ve sürdürülebilirlik değerlendirmesiyle birleştiren küçük, test edilebilir bir mühendislik sistemi geliştirmeyi amaçlamaktadır.
Drosophila navigasyonundan seçilen ilkelerin basitleştirilmiş bir Spiking Neural Network'e dönüştürülmesiyle, biyolojik ilhamlı rota seçim kararlarının geleneksel yöntemlerle nasıl karşılaştırılabileceği araştırılacaktır.
Projenin temel katkısı aşağıdaki soruların deneysel olarak incelenmesidir:
- Önerilen SNN hangi rotayı seçiyor?
- Kararları geleneksel rota seçimi yöntemlerinden nasıl farklılaşıyor?
- Bu kararlar mesafeyi, tahmini seyahat süresini ve tahmini CO₂ emisyonlarını nasıl etkiliyor?
- Farklı test senaryolarında hangi ödünleşimler ortaya çıkıyor?
- Modelin davranışının hangi yönleri seçilen sinir devresi ve mühendislik varsayımlarıyla açıklanabiliyor?
Proje, biyolojik beynin tamamını simüle etmek yerine uygulanabilir ve yorumlanabilir bir mühendislik tasarımına öncelik vermektedir.
