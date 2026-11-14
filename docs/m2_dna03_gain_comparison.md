# M2 DNa03 giriş kazancı ve connectome sayılarının bilgi amaçlı kıyası

**Sorgu:** `male-cns:v1.0`, 14 Kasım 2026. Kaynak: [`m2_edges_verified.csv`](../Source/Mapping/m2_edges_verified.csv). Bu hesap sinaps sayılarını işlevsel ağırlık olarak kullanmaz.

| Girdi yolu | Hücre çifti | Toplam sinaps | Hücre çifti başına ortalama |
|---|---:|---:|---:|
| PFL2→DNa03 | 24 | 1,571 | 65.46 |
| PFL3→DNa03 | 24 | 468 | 19.50 |

Connectome’daki ortalama anatomik sinaps sayısı PFL2→DNa03 için PFL3→DNa03’ün yaklaşık **3.36 katı** (`1571 / 468`). Bu sayı işlevsel kazanç veya sinaptik güç değildir.

M2-v2’de her DNa03 tarafı yaklaşık olarak `3.2 × PFL3 taraf etkinliği + (2.0 × α) × PFL2 toplam etkinliği` alır. Nominal `α=1.5` ile katsayılar PFL3 için 3.2, PFL2 için 3.0’dır; yani eşit ölçekli birim etkinlik varsayımı altında katsayı oranı yaklaşık **0.94**. Bu, connectome sinaps sayılarından çıkan 3.36 oranından farklıdır.

Bu fark **model varsayımını yeniden incelemek için işaret** olarak kaydedilmiştir; ayar değiştirmek için gerekçe değildir. Sinaps adedi, nöron başına etkinlik, nörotransmitter/işaret, sinapsın yeri ve devre normalizasyonu hesaba katılmadan katsayıya çevrilemez. Dolayısıyla “çelişki” ya da “biyolojik yanlışlık” sonucu çıkarılamaz.
