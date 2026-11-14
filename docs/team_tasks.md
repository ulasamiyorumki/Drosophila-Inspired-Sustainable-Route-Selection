# Ekip görevleri: biyoloji kontrolü, connectome ve varsayımlar

**Mevcut aşama:** M2-v2 çalışan bir keşif prototipidir. Dokuz nöron sınıfı hesaplanıyor; hΔB karar puanına bağlı olmadığı için karar yolu sekiz sınıftır. Şimdi yeni biyolojik işlev eklemekten önce, mevcut dokümanlarda yazan biyolojik açıklamaların doğru ve modelle eşleştirmenin dürüst olup olmadığını gözden geçiriyoruz.

## B1 — PFL2/DNa03 ekleme ve dokuz sınıfı literatürle yeniden kontrol etme

**Sorumlu:** Biyoloji / Moleküler Biyoloji ve Genetik ekibi  
**Aşama:** İlk mapping ve M2-v2 hazır. Şimdi mapping tablosunu dokuz sınıf için tamamlayıp biyolojik açıklamaları yeniden kontrol ediyoruz. Bu bir mapping/literatür işi; model kodunu değiştirme işi değildir.

### Neden bu görev var?

İlk mapping’de PFL2 ve DNa03 eksikti. Ana mapping workbook’ünde bu iki sınıf için geçici satırlar var; bu satırlar henüz biyoloji ekibinin kontrolünden geçmiş sayılmaz. B1 bu satırları kaynakla tamamlayacak ve diğer yedi sınıfın açıklamalarını da yeniden kontrol edecek. Böylece literatürde bildirilen işlevi, modelin hesaplama rolünden ayırabilir ve “sinek bu hücreyle şehir rotası seçiyor” gibi desteklenmeyen iddialardan kaçınabiliriz.

### Araştırma sorusu

**Literatür E-PG, P-EN, Δ7, FC2, hΔB, PFL2, PFL3, DNa02 ve DNa03’ün hangi işlevlerini gösteriyor; mapping tablosundaki açıklamalar kaynaklarla uyumlu mu ve bu işlevler M2’de nasıl temsil edilmiş? Hangi noktalar biyolojik kanıt, hangileri model varsayımı veya belirsiz?**

### Yapılacaklar

1. Mevcut [`nine_neuron_types_review.md`](nine_neuron_types_review.md) ve mapping workbook’ündeki dokuz sınıfı başlangıç listesi olarak kullanın; araştırmayı sıfırdan başlatmayın.
2. **PFL2 ve DNa03 mapping satırlarını kaynaklarla tamamlayın.** Workbook’teki geçici N12/N13 satırlarını kontrol edin; mevcut metni doğrulanmış kabul etmeyin.
3. **Diğer yedi sınıfı yeniden kontrol edin:** E-PG, P-EN, Δ7, FC2, hΔB, PFL3 ve DNa02. Açıklamaların kaynakta gerçekten desteklenip desteklenmediğine bakın.
4. Her sınıf için kaynak makaledeki ilgili şekil, tablo veya bölümü ve kanıt türünü kaydedin: davranış/fizyoloji, anatomik bağlantı, devre modeli veya yorum.
5. Literatürde gösterileni M2’deki karşılığıyla karşılaştırın. “Biyolojik olarak destekli”, “biyolojiden esinli model varsayımı” veya “belirsiz” diye işaretleyin.
6. Sınıfın M2 karar skoruna etkisini belirtin. Özellikle hΔB’nin ayrı ölçüldüğünü ve karar puanına bağlanmadığını koruyun.
7. Kaynakta destek bulamadığınız iddiayı tahminle doldurmayın; “kaynakta doğrulanamadı” yazın.

### Beklenen çıktı

Mapping workbook’ündeki nöron tablosu güncellenecek: PFL2 ve DNa03 satırları kaynaklarla tamamlanacak; diğer yedi sınıfın satırı kontrol edilip gerekiyorsa düzeltilecek. Sonuç dokuz sınıfın tamamını kapsayacak. Her satırda:

- nöron sınıfı ve sade işlev açıklaması;
- kaynak ve ilgili şekil/bölüm;
- kaynağın kullandığı kanıt türü;
- M2’de karşılık geldiği işlem;
- durum: **biyolojik olarak destekli / esinlenilmiş varsayım / belirsiz**;
- karar puanına etkisi: **var / yok / henüz belirlenmedi**.

Tablonun sonuna, modelin Drosophila’dan esinlendiğini ancak insan karayollarında gerçek sinek navigasyonunu veya biyolojik rota seçimini simüle ettiğinin gösterilmediğini belirten kısa bir sınır notu ekleyin. B1 mapping tablosunu ve kaynak notlarını günceller; model kodunu değiştirmez. Yeni bir bağlantı sorgusu gerekirse bunu B2’ye ayrı alt görev olarak bildirin.

## B2 — Connectome kenarlarının sorgu çıktısıyla eşleşmesi

**Sorumlu:** Yazılım ekibi  
**B1’i beklemesi gerekiyor mu? Hayır.** B1 literatür işlevlerini kontrol eder; B2 veri kümesindeki anatomik bağlantı kayıtlarını kontrol eder. Bunlar birbirinden bağımsız işlerdir.

İstenen **E5–E12** kenar sorguları `male-cns:v1.0` üzerinde yapıldı; sonuçlar [`m2_edges_verified.csv`](../Source/Mapping/m2_edges_verified.csv) dosyasında ve ana mapping workbook’ünün `Edges` sayfasında kayıtlıdır. Bu aralık için B2 sorgu ve tablo eşleştirmesi tamamlandı. “Doğrulandı” yalnızca bu veri kümesinde anatomik sinaptik kenar bulunduğu anlamına gelir; kenarın davranışsal işlevini veya model katsayısını kanıtlamaz.

E1–E4’teki tip düzeyi toplamları ise ayrı bir durumdur: bunlar eski kaynak dosyadan raporlanmış özetlerdir ve güncel sorgu çıktısı olarak sunulmamalıdır. Başlangıç mapping workbook’ündeki tek tek hücre-çifti örnekleri, bu tip toplamlarını doğrulamaz. E1–E4’ün yeniden sorgulanması ayrıca istenirse ayrı bir B2 devam işi açılabilir; B1 çıktısı buna da ön koşul değildir.

## B3 — Model varsayımlarının kaydı

Ana mapping workbook’ünde `Assumptions` sayfası oluşturuldu. Bu sayfa kodda ve JSON ayarlarında bulunan 37 seçim/varsayımı, sade anlamı, kanıt durumu, etkisi, sorumlusu ve mevcut durumu ile listeler. Eklenen son sütun **“Nasıl doğrulanır / nasıl kararlaştırılır?”** her satırda uygulanabilir bir kontrol veya karar yöntemini belirtir.

Bu sütundaki “doğrulama”; bazı satırlarda kaynak kodu/JSON’u incelemek veya sentetik girdiyle yazılım davranışını kontrol etmek, bazı satırlarda ise B1 kapsamında biyoloji ekibinin literatür kararıdır. Bir yazılım kontrolü biyolojik doğrulama olarak sunulmamalıdır.

## S2 ve I3

- **S2:** Biyoloji/MBG ekibi B1 incelemesini tamamlayana kadar beklemede. S2 başlamadan B1 çıktısındaki belirsiz ve desteklenen noktalar ekipçe karara bağlanmalı.
- **I3 dashboard:** Bu aşamanın işi değil; model ve veri akışı netleşince daha sonraki aşamada ele alınacak.
