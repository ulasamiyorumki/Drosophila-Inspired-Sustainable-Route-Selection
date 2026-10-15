# Drosophila İlhamlı Sürdürülebilir Rota Seçimi

Drosophila melanogaster (meyve sineği) navigasyon mekanizmalarından ilham alan hesaplamalı bir rota seçimi modeli geliştirmeyi amaçlayan disiplinlerarası tasarım projesi.

## 1. Proje Özeti

Rota seçimi, birden fazla kriterin dikkate alınmasını gerektiren bir karar problemidir. En kısa rota her zaman en hızlı rota değildir; en hızlı rota da her zaman en düşük tahmini CO₂ emisyonuna sahip olmayabilir.

Bu proje, **Drosophila ilhamlı bir hesaplamalı model geliştirerek önceden belirlenmiş alternatif karayolu rotaları arasından seçim yapmayı** amaçlamaktadır. Model, meyve sineğinin navigasyonunda rol oynayan biyolojik mekanizmalar ve seçilmiş sinir devreleri üzerine yapılan araştırmalardan yararlanacaktır.

Önerilen sistem, meyve sineğinin tüm beynini simüle etmek veya sıfırdan karayolu rotaları oluşturmak yerine mevcut alternatif rotaları değerlendirecek ve basitleştirilmiş bir hesaplamalı model kullanarak bunlardan birini seçecektir.

Seçilen rota, geleneksel rota seçimi yöntemleriyle, özellikle en kısa yol ve en hızlı yol yöntemleriyle karşılaştırılacaktır.

Rota seçimleri üç temel ölçüt üzerinden değerlendirilecektir:

- **Mesafe:** Rotanın kilometre cinsinden uzunluğu.
- **Seyahat Süresi:** Tahmini yolculuk süresi.
- **CO₂ Emisyonu:** Tahmini karbondioksit emisyonu.

Projenin amacı, biyolojik mekanizmalardan ilham alan modelin mutlaka daha iyi veya daha sürdürülebilir rotalar seçeceğini varsaymak değildir. Amaç, modelin karar verme davranışını incelemek ve seçimlerinin sonuçlarını değerlendirmektir.

## 2. Araştırma Sorusu

**Drosophila ilhamlı hesaplamalı bir model, geleneksel rota seçimi yöntemlerinden farklı kararlar verebilir mi ve bu farklılıklar mesafeyi, seyahat süresini ve tahmini CO₂ emisyonlarını nasıl etkiler?**

### Destekleyici Sorular

- Drosophila'nın navigasyonunda hangi biyolojik mekanizmalar ve sinir devreleri rol oynar?
- Seçilen sinir devrelerinin özellikleri hesaplamalı olarak nasıl temsil edilebilir?
- Modelin rota seçimleri en kısa yol ve en hızlı yol yöntemleriyle nasıl karşılaştırılabilir?
- Mesafe, seyahat süresi ve tahmini CO₂ emisyonları arasında hangi ödünleşimler ortaya çıkar?
- Model hangi test senaryolarında geleneksel yöntemlerden farklı kararlar verir?

## 3. Projenin Hedefleri

Projenin temel hedefleri şunlardır:

1. Drosophila navigasyonunda yer alan biyolojik mekanizmaları araştırmak.
2. Navigasyonla ilişkili nöronları ve sinir devrelerini belirlemek.
3. Seçilen nöronlar arasındaki bağlantıları incelemek için mevcut konnektom verilerini araştırmak.
4. Seçilen biyolojik ilkeleri basitleştirilmiş bir hesaplamalı modele dönüştürmek.
5. Alternatif karayolu rotalarını ve ilgili özelliklerini içeren standartlaştırılmış bir veri seti hazırlamak.
6. Drosophila ilhamlı rota seçimi modelini geliştirmek.
7. En kısa yol ve en hızlı yol yöntemlerini karşılaştırma amacıyla uygulamak.
8. Rota seçimlerini mesafe, seyahat süresi ve tahmini CO₂ emisyonları üzerinden değerlendirmek.
9. Sonuçları karşılaştırmak ve modelin varsayımlarını, sınırlamalarını ve performansını belgelemek.

## 4. Biyolojik Arka Plan

Meyve sinekleri navigasyon sırasında birden fazla duyusal ve sinirsel mekanizmadan yararlanır.

**Merkezi Kompleks (Central Complex, CX)** ve ilişkili sinir devreleri; yönelim bilgisinin temsil edilmesi ve navigasyonla ilgili hesaplamaların desteklenmesi gibi süreçlerde önemli roller oynar.

Bu proje, ilgili biyolojik mekanizmaları araştırarak hesaplamalı modele temel oluşturabilecek uygun bir sinir devresi alt kümesini belirlemeyi amaçlamaktadır.

Biyolojik araştırmalar modelleme sürecine yön verecektir. Kullanılacak sinir devreleri, hesaplamalı temsil ve karar mekanizması bilimsel bulgulara ve veri erişilebilirliğine göre belirlenecektir.

Proje, biyolojik navigasyondan ilham almayı hedeflemekte; biyolojik sistemi bütünüyle yeniden üretmeyi amaçlamamaktadır.

## 5. Proje Kapsamı

### Kapsam Dahilinde

- Drosophila navigasyonunun ve ilgili sinir devrelerinin araştırılması.
- Yönetilebilir bir biyolojik mekanizma alt kümesine odaklanılması.
- Açık erişimli konnektom ve nöron açıklama verilerinin incelenmesi.
- Seçilen sinir devrelerinin hesaplamalı olarak temsil edilmesi.
- Önceden belirlenmiş alternatif karayolu rotalarının değerlendirilmesi.
- Biyolojik mekanizmalardan ilham alan bir rota seçim yönteminin geliştirilmesi.
- En kısa yol ve en hızlı yol yöntemlerinin uygulanması.
- Rota verilerinin hazırlanması ve kaynaklarının belgelenmesi.
- Mesafe, seyahat süresi ve tahmini CO₂ emisyonlarının değerlendirilmesi.
- Farklı rota seçim senaryolarının test edilmesi.
- Sonuçların karşılaştırılması ve ödünleşimlerin incelenmesi.

### Kapsam Dışında

Projenin uygulanabilirliğini korumak amacıyla aşağıdakiler hedeflenmemektedir:

- Drosophila beyninin veya sinir sisteminin tamamının simüle edilmesi.
- Tüm konnektomdaki her nöronun ve bağlantının işlenmesi.
- Biyolojik navigasyon sisteminin tam fizyolojik doğrulukla yeniden üretilmesi.
- Meyve sineklerinin insan karayolu ağlarında gezindiğinin iddia edilmesi.
- Google Maps gibi hizmetlerin tescilli rota seçimi algoritmalarının yeniden üretilmesi.
- Önerilen modelin geleneksel yöntemlerden daha iyi performans göstermesinin zorunlu tutulması.
- Seçilen rotaların daha düşük CO₂ emisyonuna sahip olacağının garanti edilmesi.
- Tamamen işlevsel ve gerçek zamanlı bir navigasyon uygulaması geliştirilmesi.
- Kapsamlı canlı trafik verilerinin zorunlu olarak sisteme entegre edilmesi.
- Araçların gerçek emisyonlarının doğrudan ölçülmesi.

Temel hedef, uygulanabilir, yorumlanabilir ve test edilebilir bir mühendislik modeli geliştirmektir.

## 6. Önerilen Sistem Mimarisi

Sistem; biyolojik araştırma, hesaplamalı modelleme, rota değerlendirmesi ve karşılaştırma aşamalarından oluşacaktır.

```text
       Drosophila Navigasyon Araştırması
                       |
                       v
             İlgili Sinir Devreleri
                       |
                       v
              Sinir Devresi Eşlemesi
                       |
                       v
          Basitleştirilmiş Hesaplamalı Model
                       |
                       |
                       v
        Önceden Belirlenmiş Alternatif Rotalar
                       |
                       v
                 Rota Özellikleri
                       |
                       v
           Drosophila İlhamlı Rota Seçimi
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
```

Biyolojik araştırma ve sinir devresi eşlemesi hesaplamalı modelin geliştirilmesine yön verecektir. Rota veri seti ise modelin değerlendireceği alternatifleri sağlayacaktır.

Sinir devresi bilgilerinin rota özellikleriyle nasıl bütünleştirileceği, biyolojik mekanizmalar ve kullanılabilir veriler incelendikten sonra kesinleştirilecektir.

## 7. Önerilen İş Akışı

### Aşama 1 — Biyolojik Araştırma

Drosophila'nın navigasyon davranışı, yönelim temsili, duyusal bilgi, yol entegrasyonu ve ilgili sinir devreleri araştırılacaktır.

**Beklenen çıktı:** İlgili biyolojik mekanizmaları, sinir devrelerini ve bunların navigasyondaki rollerini açıklayan kısa bir doküman.

### Aşama 2 — Sinir Devresi Eşlemesi

Seçilen nöronlar ve devreler arasındaki bağlantılar, mevcut konnektom verileri kullanılarak incelenecektir.

Veri erişilebilirliğine bağlı olarak nöron açıklamaları, bağlantı yönleri ve sinaps sayıları gibi ölçütler değerlendirilecektir.

**Beklenen çıktı:** Yapılandırılmış bir nöron-bağlantı tablosu ve önerilen hesaplamalı temsil.

### Aşama 3 — Rota Verilerinin Hazırlanması

Önceden belirlenmiş alternatif rotaları içeren standartlaştırılmış bir veri seti hazırlanacaktır.

Veri seti şu bilgileri içerebilir:

- Başlangıç ve varış noktaları.
- Rota kimliği.
- Kilometre cinsinden mesafe.
- Dakika cinsinden tahmini seyahat süresi.
- Kilogram cinsinden tahmini CO₂ emisyonu.
- Rota kaynağı ve veri kökeni.
- CO₂ tahmin yöntemi ve varsayımları.

Adil bir karşılaştırma yapılabilmesi için tüm rota seçim yöntemleri aynı aday rotaları kullanacaktır.

**Beklenen çıktı:** Temiz, standartlaştırılmış ve belgelenmiş bir rota veri seti.

### Aşama 4 — Hesaplamalı Modelin Geliştirilmesi

Seçilen biyolojik ilkeler basitleştirilmiş bir hesaplamalı modele dönüştürülecektir.

Araştırma sonuçlarına bağlı olarak seçilen nöronlar veya işlevsel birimler düğümler, aralarındaki ilişkiler ise yönlü kenarlar şeklinde temsil edilebilir.

Model, önceden belirlenmiş alternatif rotaları değerlendirecek ve bir rota seçimi kararı üretecektir.

**Beklenen çıktı:** Çalışan bir Drosophila ilhamlı rota seçimi modeli.

### Aşama 5 — Temel Yöntemlerin Uygulanması

Karşılaştırma amacıyla iki temel yöntem uygulanacaktır:

- **En Kısa Yol:** Mesafesi en düşük olan rotayı seçer.
- **En Hızlı Yol:** Tahmini seyahat süresi en düşük olan rotayı seçer.

Veriler uygun olduğunda en düşük tahmini CO₂ emisyonuna sahip rota da ek bir referans olarak kullanılabilir.

### Aşama 6 — Test ve Değerlendirme

Model farklı rota seçim senaryolarında test edilecektir.

Seçilen rotalar tanımlanan metriklerle değerlendirilecek ve temel yöntemlerle karşılaştırılacaktır.

**Beklenen çıktı:** Deneysel sonuçlar, karşılaştırmalar ve gözlemlenen ödünleşimlerin analizi.

## 8. Veri Kaynakları

### 8.1. Drosophila Konnektomu

İlgili sinir devrelerinin bağlantılarını araştırmak için açık erişimli konnektom verilerinden yararlanılması planlanmaktadır.

**Janelia Male CNS Connectome**

- [Proje Hakkında](https://www.janelia.org/project-team/flyem/male-cns-connectome)
- [Veri İndirme Sayfası](https://janelia-flyem.github.io/male-cns/download/)
- [NeuPrint Arayüzü](https://neuprint.janelia.org/?dataset=male-cns%3Av1.0&qt=findneurons)
- [3D Konnektom Görüntüleyicisi](https://male-cns.janelia.org/explore/)

Konnektom seçici olarak kullanılacaktır. Tüm veri setini işlemek yerine biyolojik araştırmayla ilişkili nöronlara ve devrelere odaklanılacaktır.

Sinaps sayıları gibi bağlantı ölçütleri dikkatli yorumlanacak ve otomatik olarak kesin biyolojik bağlantı gücü kabul edilmeyecektir.

### 8.2. Biyolojik Literatür

İlgili navigasyon mekanizmalarını belirlemek ve sinir devresi bilgilerini yorumlamak için bilimsel yayınlardan ve sinirbilim kaynaklarından yararlanılacaktır.

Başlangıç kaynaklarından biri:

- [Central Complex Connectome Research](https://pmc.ncbi.nlm.nih.gov/articles/PMC9477501/)

Ek bilimsel kaynaklar biyolojik araştırma ve sinir devresi eşlemesi dokümanlarında belirtilecektir.

### 8.3. Karayolu Rota Verileri

Alternatif rotalar uygun harita veya yönlendirme kaynaklarından toplanacaktır.

Olası kaynaklar:

- [OpenStreetMap](https://www.openstreetmap.org/)
- OpenStreetMap verilerini kullanan açık kaynaklı rota araçları.
- Veri erişilebilirliği ve kullanım koşulları uygun olan diğer yönlendirme hizmetleri.

Kullanılan veri kaynağı ve veri toplama yöntemi belgelenecektir.

Gerçek veriler, API üzerinden elde edilen veriler ve sentetik veriler birbirinden açıkça ayrılacaktır.

### 8.4. CO₂ Emisyon Tahmini

CO₂ emisyonları belgelenmiş bir yöntem ve açık varsayımlar kullanılarak tahmin edilecektir.

Veri erişilebilirliğine bağlı olarak araç türü, mesafe, hız, yakıt tüketimi ve emisyon faktörleri hesaba katılabilir.

Emisyon değerleri doğrudan ölçüm değil, tahmin olarak raporlanacaktır.

## 9. Performans Metrikleri

Temel değerlendirme ölçütleri aşağıdaki gibidir:

| Metrik | Birim | Amaç |
|---|---|---|
| Mesafe | km | Seçilen rotanın uzunluğunu ölçmek. |
| Tahmini Seyahat Süresi | dakika | Beklenen yolculuk süresini ölçmek. |
| Tahmini CO₂ Emisyonu | kg CO₂ | Rotanın tahmini çevresel etkisini değerlendirmek. |
| Mesafe Farkı | % | Seçilen rotayı en kısa yol referansıyla karşılaştırmak. |
| Seyahat Süresi Farkı | % | Seçilen rotayı en hızlı yol referansıyla karşılaştırmak. |
| CO₂ Farkı | % | Tahmini emisyonları belirlenmiş bir referansla karşılaştırmak. |
| En Kısa Yolla Uyum | Evet/Hayır | Seçimin en kısa yol yöntemiyle eşleşip eşleşmediğini belirlemek. |
| En Hızlı Yolla Uyum | Evet/Hayır | Seçimin en hızlı yol yöntemiyle eşleşip eşleşmediğini belirlemek. |
| En Düşük CO₂ Rotasıyla Uyum | Evet/Hayır | Seçimin en düşük emisyonlu adayla eşleşip eşleşmediğini belirlemek. |

### Yüzdelik Fark Formülleri

**Mesafe Farkı**

```text
((Seçilen Mesafe - En Kısa Mesafe) / En Kısa Mesafe) × 100
```

**Seyahat Süresi Farkı**

```text
((Seçilen Süre - En Hızlı Süre) / En Hızlı Süre) × 100
```

**CO₂ Farkı**

```text
((Seçilen CO₂ - Referans CO₂) / Referans CO₂) × 100
```

CO₂ karşılaştırmasında kullanılacak referans açıkça belirtilmelidir.

Pozitif bir yüzdelik fark, ilgili değerin referanstan yüksek olduğunu; negatif bir fark ise düşük olduğunu gösterir.

## 10. Test Senaryoları

Model, farklı rota seçim koşullarını incelemek amacıyla çeşitli senaryolarda değerlendirilecektir.

Örnek senaryolar:

1. **En Kısa ve En Hızlı Rotanın Farklı Olması:** Mesafesi en düşük rota ile süresi en düşük rota birbirinden farklıdır.
2. **Daha Uzun Ancak Daha Düşük CO₂ Emisyonlu Rota:** Daha uzun bir alternatifin tahmini emisyonu daha düşüktür.
3. **En İyi Alternatiflerin Birbirinden Farklı Olması:** En kısa, en hızlı ve en düşük CO₂ emisyonlu rotalar birbirinden farklıdır.
4. **Yönelim Bilgisinin Değişmesi:** Model tarafından destekleniyorsa yön veya heading ile ilgili girdiler değiştirilir.
5. **Alternatif Rota Sayısının Artması:** Değerlendirilen aday rota sayısı artırılır.

Nihai test verileri ve değerlendirme yöntemi ayrıca belgelenecektir.

Bu senaryolar belirli bir sonucu garanti etmek için değil, modelin davranışını incelemek için kullanılacaktır.

## 11. Disiplinler Arası Ekip Sorumlulukları

### Moleküler Biyoloji ve Genetik

- Drosophila navigasyon davranışını araştırmak.
- İlgili biyolojik mekanizmaları ve sinir devrelerini belirlemek.
- Seçilen devrelerin biyolojik işlevlerini açıklamak.
- Bilimsel kaynaklarla desteklenen kısa bir biyolojik araştırma dokümanı hazırlamak.

### Biyomedikal Mühendisliği

- Seçilen nöronlar ve devreler arasındaki bağlantıları araştırmak.
- Mevcut konnektom verilerini incelemek.
- Nöronlar arası bağlantı tablosunu hazırlamak.
- Hesaplamalı temsil önerileri geliştirmek.
- Veri sınırlamalarını ve modelleme varsayımlarını belgelemek.

### Yazılım Geliştirme

- Geliştirme ortamını ve bağımlılıkları belirlemek.
- Rota veri işleme altyapısını ve veri yapılarını hazırlamak.
- Veri doğrulama ve ön işleme süreçlerini geliştirmek.
- En kısa yol ve en hızlı yol yöntemlerini uygulamak.
- Drosophila ilhamlı hesaplamalı modeli geliştirmek.
- Modeli rota veri setiyle bütünleştirmek.
- Tekrarlanabilir değerlendirme çıktıları üretmek.
- GitHub deposunu ve teknik dokümantasyonu yönetmek.

### Endüstri Mühendisliği

- Performans metriklerini ve karşılaştırma yöntemlerini belirlemek.
- Rota seçim test senaryolarını tasarlamak.
- Rota test verilerini hazırlamak ve belgelemek.
- CO₂ tahmin yöntemini ve varsayımlarını belirlemek.
- Performans farklılıklarını ve ödünleşimleri analiz etmek.
- Deneysel bulguları özetlemek.

## 12. Beklenen Çıktılar

Proje kapsamında aşağıdaki çıktıların oluşturulması beklenmektedir:

1. Biyolojik Navigasyon Araştırması.
2. Sinir Devresi Eşlemesi.
3. Standartlaştırılmış Rota Veri Seti.
4. Hesaplamalı Rota Seçim Modeli.
5. En Kısa Yol ve En Hızlı Yol Temel Yöntemleri.
6. Değerlendirme Çerçevesi.
7. Deneysel Sonuçlar ve Karşılaştırmalar.
8. Nihai Teknik Rapor.

Bu çıktılar birlikte projenin mühendislik tasarımını ve değerlendirme sürecini oluşturacaktır.

## 13. Varsayımlar ve Sınırlamalar

Projenin önemli sınırlamaları şunlardır:

- Hesaplamalı model biyolojik navigasyon mekanizmalarını basitleştirecektir.
- Seçilen sinir devreleri Drosophila navigasyonundaki tüm mekanizmaları temsil etmeyebilir.
- Konnektom bağlantıları tek başına bir sinir devresinin dinamiklerini veya işlevini tam olarak açıklamaz.
- Biyolojik devre özelliklerinin rota seçimi özellikleriyle eşleştirilmesi açık modelleme varsayımları gerektirir.
- Mevcut rota ve seyahat süresi verileri gerçek trafik koşullarının tamamını temsil etmeyebilir.
- CO₂ tahminleri kullanılan yönteme ve varsayımlara bağlıdır.
- Sonuçlar alternatif rota sayısına ve rotaların özelliklerine bağlı olabilir.
- Geleneksel yöntemlerden farklı kararlar vermek otomatik olarak daha iyi performans anlamına gelmez.
- Daha düşük tahmini CO₂ emisyonu, bir rotanın tüm ölçütlerde daha iyi olduğu anlamına gelmez.

Deneysel sonuçlar yorumlanırken bu sınırlamalar dikkate alınacaktır.

## 14. Tekrarlanabilirlik ve Proje Yönetimi

Tekrarlanabilir deneyleri desteklemek için:

- Kaynak kodu ve veri hazırlama betikleri sürüm kontrolü altında tutulmalıdır.
- Veri kaynakları ve erişim tarihleri belgelenmelidir.
- Rota özellikleri için tutarlı ölçü birimleri kullanılmalıdır.
- Gerçek, API üzerinden elde edilen ve sentetik veriler birbirinden ayrılmalıdır.
- Eksik değerler ve ön işleme kararları belgelenmelidir.
- CO₂ tahmin varsayımları kaydedilmelidir.
- Karşılaştırılan yöntemler aynı aday rotaları kullanmalıdır.
- Model yapılandırmaları ve parametreleri kaydedilmelidir.
- Değerlendirme sonuçları yapılandırılmış bir formatta saklanmalıdır.
- API anahtarları, kimlik bilgileri ve diğer gizli bilgiler depoya yüklenmemelidir.

Büyük veri setleri, depo boyutu veya lisans koşulları nedeniyle GitHub dışında tutulabilir. Bu durumda gerekli verilere nasıl erişileceği dokümante edilmelidir.

## 15. Gelecekteki Çalışmalar

İleride aşağıdaki geliştirmeler değerlendirilebilir:

- Doğrulanmış ek navigasyon devrelerinin modele dahil edilmesi.
- Sinir bağlantılarının alternatif hesaplamalı temsillerinin test edilmesi.
- Zaman ve sonuçlar elverirse daha ayrıntılı sinir dinamiklerinin incelenmesi.
- Ek rota seçim kriterlerinin değerlendirilmesi.
- Farklı coğrafi bölgelerde testler yapılması.
- Daha ayrıntılı trafik ve araç emisyon modellerinin araştırılması.
- Rota seçim kararlarını görselleştiren bir kullanıcı arayüzü geliştirilmesi.

Bu geliştirmeler isteğe bağlıdır. Öncelik, temel modelin ve değerlendirme çerçevesinin tamamlanmasıdır.

## 16. Projenin Beklenen Katkısı

Bu proje, biyolojik navigasyon araştırmalarını hesaplamalı karar verme ve sürdürülebilirlik değerlendirmesiyle birleştiren küçük, test edilebilir bir mühendislik sistemi geliştirmeyi amaçlamaktadır.

Drosophila navigasyonundan seçilen ilkelerin basitleştirilmiş bir hesaplamalı modele dönüştürülmesiyle, biyolojik ilhamlı karar vermenin geleneksel rota seçim yöntemleriyle nasıl karşılaştırılabileceği araştırılacaktır.

Projenin temel katkısı şu soruların deneysel olarak değerlendirilmesidir:

- Önerilen model hangi rotayı seçiyor?
- Kararları geleneksel yöntemlerden nasıl farklılaşıyor?
- Bu kararlar mesafeyi, seyahat süresini ve tahmini CO₂ emisyonlarını nasıl etkiliyor?
- Farklı test senaryolarında hangi ödünleşimler ortaya çıkıyor?

Proje, tüm biyolojik beyni simüle etmek yerine uygulanabilir ve yorumlanabilir bir mühendislik tasarımına öncelik vermektedir.

---

**Proje Adı:** Drosophila İlhamlı Sürdürülebilir Rota Seçimi  
**Yaklaşım:** Biyolojik mekanizmalardan ilham alan hesaplamalı rota seçimi  
**Temel Değerlendirme Ölçütleri:** Mesafe, tahmini seyahat süresi ve tahmini CO₂ emisyonu  
**Proje Türü:** Disiplinlerarası Tasarım Projesi