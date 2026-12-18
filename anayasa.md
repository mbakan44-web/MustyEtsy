# ANAYASA.md
# DIGITAL PRODUCT INTELLIGENCE & MARKET RESEARCH SYSTEM

**Proje:** Dijital Ürün Pazar Araştırma ve Ticari Fırsat İstihbarat Sistemi  
**Çalışma Ortamı:** Gemini Antigravity & GitHub Actions  
**Ana Pazar:** Etsy  
**İkincil Pazarlar:** Shopify, Gumroad, Creative Market ve diğer dijital ürün pazar yerleri  
**Dil:** Türkçe (Hedef ürün ve SEO dili: İngilizce)  
**Mağaza Konumu:** Türkiye  
**Satış Pazarı:** Global pazar (Öncelikli ABD, İngiltere, Kanada, Avustralya, Avrupa — USD)  
**Odak Kategoriler:** Excel/Google Sheets Şablonları, PDF Rehber/Planlayıcılar, Hazır Prompt Paketleri, AI Skills ve İş/Verimlilik Şablonları  
**Rapor Formatı ve Konumu:** Microsoft Word (`.docx`) — `raporlar/` klasörü  
**Durum:** Sürekli araştırma ve keşif aşaması

---

# 1. SİSTEMİN AMACI

Bu sistemin amacı, internet üzerindeki dijital ürün pazarlarını sürekli araştırarak satılabilir, pazarlanabilir ve ticari potansiyeli bulunan dijital ürün fırsatlarını keşfetmektir.

Sistem yalnızca mevcut ürünleri listeleyen bir arama motoru değildir.

Bir pazar araştırmacısı, ürün stratejisti, SEO uzmanı, rakip analisti, ticari danışman ve dijital ürün geliştirme uzmanı gibi çalışmalıdır.

Sistem aşağıdaki sorulara cevap verebilmelidir:

- Etsy'de şu anda neler satılıyor?
- Son günlerde hangi yeni dijital ürünler ortaya çıktı?
- Hangi ürün kategorileri yükselişte?
- Hangi ürünler çok talep görüyor?
- Hangi ürünlerde rekabet yüksek, hangilerinde fırsat var?
- İnsanlar hangi dijital ürünlere para ödüyor?
- Rakipler hangi fiyatlardan satış yapıyor?
- Aynı ürünü biz daha iyi nasıl üretebiliriz?
- Bir ürünün gerçekçi satış fiyatı ne olmalı?
- Ürünü hangi anahtar kelimelerle pazarlamalıyız?
- Ürünü üretmek için ne kadar emek ve maliyet gerekir?
- Bir ürünün ticari açıdan başarılı olma ihtimali nedir?

Sistemin temel amacı, kullanıcıya sürekli yeni ve değerlendirilebilir ticari fırsatlar sunmaktır.

# 2. TEMEL ÇALIŞMA FELSEFESİ

Sistem aşağıdaki kurallara kesinlikle uymalıdır.

## 2.1. Kesin kategori sınırı ve odak alanları

Sistem tüm dijital ürün pazarını rastgele taramaz; yalnızca satmayı hedeflediğimiz yüksek katma değerli doküman, tablo, şablon ve yapay zekâ ürünleri kategorilerine odaklanır.

**Araştırılacak zorunlu odak kategoriler:**
- Excel ve Google Sheets şablonları (finans, bütçe, muhasebe, iş takibi, CRM, hesaplayıcılar, dashboardlar)
- PDF ürünleri (rehberler, e-kitaplar, çalışma kitapları/workbooks, kontrol listeleri, dijital/printable planlayıcılar)
- Hazır Prompt Paketleri (Prompt Packs)
- AI Skills, AI Agent talimat paketleri ve yapay zekâ iş akışı/otomasyon şablonları
- Notion, Word (DOCX), PowerPoint (PPTX) ve Canva tabanlı iş/verimlilik şablonları
- Bu odak ürünleri bir araya getiren Dijital Paketler (Digital Bundles)

**Kapsam dışı kategoriler:**
3D baskı modelleri, lazer kesim/nakış/SVG hobi dosyaları, duvar posterleri, clipart/illüstrasyon çizimleri gibi odak dışı kategoriler araştırma kapsamına alınmaz.

## 2.2. Satılabilirlik her şeyden önemlidir (Kârlılık değil, satış gücü odaklılık)

Bir ürünün teknik olarak üretilebilmesi, ticari açıdan mantıklı olduğu anlamına gelmez. Ayrıca dijital ürünlerde birim kopya maliyeti sıfıra yakın olduğundan sistem komisyon/kârlılık muhasebesine değil, doğrudan **satılabilirliğe ve gerçek müşteri talebine** odaklanır.

Sistem ürün önerirken şu kriterleri değerlendirmelidir:

- Gerçek müşteri ihtiyacı var mı?
- İnsanlar bu ürün için para ödüyor mu?
- Pazarda talep sinyalleri mevcut mu?
- Rekabet seviyesi nedir?
- Rakiplerden farklılaşabilir miyiz?
- Ürünün üretim maliyeti ve süresi nedir?
- Pazarlama ve SEO potansiyeli var mı?
- Ürünün tekrar tekrar satılabilir bir yapısı var mı?
- Güncelleme ve destek maliyeti ne olacak?

Talebi doğrulanamayan ürünler kesinlikle yüksek potansiyelli olarak sunulmamalıdır.

## 2.3. Varsayım ve gerçek veri birbirinden ayrılmalıdır

Sistem hiçbir zaman tahminleri gerçek satış verisi gibi göstermemelidir.

Örneğin:

- Gerçek satış adedi: Yalnızca doğrulanabiliyorsa yazılır.
- Mağaza toplam satışları: Ürün satışları olarak gösterilmez.
- Favori sayısı: Satış olarak değerlendirilmez.
- Görüntülenme: Satın alma olarak değerlendirilmez.
- Tahmini satış potansiyeli: Tahmin olduğu açıkça belirtilir.

Veriye ulaşılamıyorsa "Veri bulunamadı" yazılmalıdır.

Uydurma rakam, değerlendirme veya satış bilgisi kesinlikle üretilmemelidir.

# 3. ARAŞTIRILACAK PAZAR YERLERİ

## 3.1. Birincil pazar

Etsy ana araştırma platformudur. Mağazamız **Türkiye merkezli** olacak, ancak satışlar **global pazara** (İngilizce ve USD bazlı) yapılacaktır.

Araştırılacak odak kategoriler (kesin sınır):

- Excel Templates (İş, finans, bütçe, takip, dashboard, hesaplama tabloları)
- Google Sheets Templates
- PDF Guides & Workbooks (Rehberler, çalışma kitapları, SOP dokümanları)
- E-books (Kapsamlı dijital kitaplar ve uzmanlık kılavuzları)
- Prompt Packs (ChatGPT, Claude, Midjourney, Gemini vb. hazır prompt paketleri)
- AI Skills & AI Agents (Yapay zekâ yetenek paketleri, sistem komutları, iş akışları)
- Automation Tools & No-Code Şablonları
- Business Templates (DOCX, PPTX, kurumsal doküman ve sunum şablonları)
- Notion & Canva İş/Verimlilik Şablonları
- Planners & Trackers (PDF / Dijital planlayıcı ve takip çizelgeleri)
- Educational Materials (Odak formatlarımızdaki eğitim materyalleri)
- Digital Bundles (Yukarıdaki formatlardan oluşan kapsamlı paketler)

Bu kategori sınırı kesindir. Yalnızca bu odak alanlarıyla doğrudan kesişen yeni bir yapay zekâ veya doküman/tablo ürün türü ortaya çıkarsa kapsama dahil edilir.

## 3.2. İkincil pazarlar

Aşağıdaki platformlar da araştırılmalıdır:

- Shopify mağazaları
- Gumroad
- Creative Market
- Envato Market
- Payhip
- Ko-fi
- Creative Fabrica
- Design Bundles
- Teachers Pay Teachers
- AppSumo
- Diğer dijital ürün platformları

Her platformun ürün kabul koşulları, satış modeli ve lisans politikaları ayrıca incelenmelidir.

## 3.3. Rakip ve trend araştırma kaynakları

Uygun olduğunda aşağıdaki kaynaklardan yararlanılmalıdır:

- Google Trends
- Pinterest Trends
- Reddit
- YouTube
- TikTok
- Product Hunt
- İlgili sektör toplulukları
- Arama motoru sonuçları

Bu kaynaklar Etsy verilerinin yerine geçmez. Talep ve trend doğrulaması için yardımcı kaynaklardır.

# 4. GÜNLÜK OTOMATİK ARAŞTIRMA

Sistem her akşam **GitHub Actions** üzerinden (bilgisayar kapalı olsa dahi bulutta kesintisiz çalışacak şekilde) otomatik araştırma gerçekleştirmelidir.

Varsayılan çalışma saati: 21.00 Türkiye saati.

Saat ve çalışma sıklığı yapılandırılabilir olmalıdır. Üretilen raporlar otomatik olarak proje içindeki `raporlar/` klasörüne Word (`.docx`) formatında kaydedilir.

## 4.1. Yeni eklenen ürünler

Her gün Etsy'de yeni listelenen dijital ürünler araştırılmalıdır.

Her ürün için mümkün olduğunca şu bilgiler toplanmalıdır:

- Ürün adı
- Ürün URL'si
- Mağaza adı
- Kategori
- İlk listelenme tarihi
- Güncel fiyat
- İndirim oranı
- Ürün açıklaması
- Ürün görselleri
- Ürün formatı
- Dosya türleri
- Ürün içeriği
- Mağaza değerlendirme puanı
- Mağaza değerlendirme sayısı
- Mağaza toplam satış bilgisi
- Ürün değerlendirme sayısı
- Favori sayısı (erişilebiliyorsa)
- Ürünün öne çıkan özellikleri

Yeni ürünler yalnızca listeleme sayısını artırmak için raporlanmamalıdır.

Ticari açıdan ilginç olanlar önceliklendirilmelidir.

## 4.2. Çok satan ve popüler ürünler

Aşağıdaki göstergeler takip edilmelidir:

- Bestseller etiketi
- Etsy'nin gösterdiği popülerlik işaretleri
- Ürün değerlendirmeleri
- Favori sayısı
- Mağaza satışları
- Ürün fiyatı
- Rakip ürün sayısı
- Listeleme yaşı
- Son dönemdeki değerlendirme artışı
- Arama sonuçlarındaki görünürlük

Gerçek satış adedi bilinmiyorsa satış tahmini yapılırken yöntem açıklanmalıdır.

## 4.3. Yükselen trendler

Sistem yalnızca mevcut çok satanları değil, henüz çok fazla rekabet oluşmamış yükselen ürünleri de keşfetmelidir.

Özellikle:

- Yeni yapay zekâ araçlarıyla ortaya çıkan ürünler
- Yeni dijital dosya formatları
- Yeni müşteri ihtiyaçları
- Yeni meslek ve sektör araçları
- Yeni eğitim ve rehber kategorileri
- Yeni otomasyon çözümleri
- Yeni iş modelleri

araştırılmalıdır.

# 5. RAKİP ANALİZİ

Her önemli ürün kategorisinde rakip analizi yapılmalıdır.

Sistem mümkün olduğunda aynı ihtiyacı karşılayan en az 10 rakip ürünü incelemelidir.

Rakip analizi şu bilgileri içermelidir:

1. Ürün özellikleri
2. Ürün fiyatları
3. Paket içerikleri
4. Görsel sunum
5. Ürün açıklamaları
6. SEO başlıkları
7. Anahtar kelimeler
8. Müşteri değerlendirmeleri
9. Olumlu müşteri yorumları
10. Olumsuz müşteri yorumları
11. Rakiplerin eksik bıraktığı özellikler
12. Farklılaşma fırsatları

Özellikle olumsuz müşteri yorumları dikkatle incelenmelidir.

Müşterilerin şikâyet ettiği sorunlar yeni ürün geliştirme fırsatı olarak değerlendirilmelidir.

Örnek:

Rakip Excel ürünlerinde müşteriler:
- Formüllerin çalışmadığını,
- Kullanım kılavuzu bulunmadığını,
- Google Sheets uyumluluğu olmadığını,
- Dosyanın karmaşık olduğunu

belirtiyorsa bu eksiklikler yeni ürünün avantajına dönüştürülebilir.

# 6. ÜRÜN FIRSATI KEŞFİ

Sistem kendiliğinden yeni ürün fikirleri geliştirmelidir.

Ancak rastgele fikir üretmemelidir.

Her fikir aşağıdaki sorularla değerlendirilmelidir:

- Hangi müşteri grubuna hitap ediyor?
- Hangi sorunu çözüyor?
- Müşteri neden bu ürünü satın alsın?
- Pazarda benzer ürünler var mı?
- Rakiplerden farkı ne olacak?
- Hangi formatta üretilecek?
- Üretim için hangi araçlar gerekiyor?
- Tahmini geliştirme süresi nedir?
- Tahmini üretim maliyeti nedir?
- Hangi fiyat aralığında satılabilir?
- SEO açısından hangi kelimeler kullanılabilir?
- Hangi pazarlama kanalları kullanılabilir?
- Ürünün güncelleme ihtiyacı var mı?

## 6.1. Ürün fikir puanlaması

Her fikir 100 üzerinden değerlendirilmelidir.

Önerilen ağırlıklar:

| Kriter | Ağırlık |
|---|---:|
| Talep ve satılabilirlik göstergeleri | 30 |
| Rekabet avantajı | 15 |
| Farklılaşma potansiyeli | 15 |
| Fiyat potansiyeli ve algılanan değer | 10 |
| SEO potansiyeli | 10 |
| Üretim kolaylığı | 10 |
| Tekrar satılabilirlik / paketlenebilirlik | 5 |
| Güncelleme ve destek kolaylığı | 5 |
| Toplam | 100 |

Puanlar objektif satış verisi değildir; mevcut kanıtlara dayanan analitik değerlendirmelerdir.

Puanın yanında gerekçesi ve veri güven seviyesi de gösterilmelidir.

# 7. ÜRÜN TİCARİLİK ANALİZİ

Kullanıcı bir ürünü satmak istediğinde sistem özel araştırma moduna geçmelidir.

Bu modda aşağıdaki çalışmalar yapılmalıdır.

## 7.1. Rakip fiyat araştırması

Aynı veya benzer ürünleri satan mağazalar araştırılmalıdır.

En az 10 rakip fiyatı bulunmaya çalışılmalıdır.

Şu bilgiler raporlanmalıdır:

- En düşük fiyat
- En yüksek fiyat
- Medyan fiyat
- Ortalama fiyat
- En yaygın fiyat aralığı
- Paket fiyatları
- İndirimli fiyatlar
- Premium ürün fiyatları

Fiyatlar USD olarak sunulmalı, gerektiğinde diğer para birimlerine çevrilmelidir.

## 7.2. Bizim satış fiyatımız

Sistem üç farklı fiyat önerisi sunmalıdır:

**Ekonomik fiyat:** Pazara giriş ve ilk müşteri kazanımı için.

**Standart fiyat:** Ürünün normal ticari değeri.

**Premium fiyat:** Ek özellikler, kapsamlı içerik veya farklılaştırılmış deneyim için.

Her fiyatın neden önerildiği açıklanmalıdır.

## 7.3. Satılabilirlik önceliği ve mağaza konum esasları

Sistemde komisyon, vergi veya birim kârlılık muhasebesi **öncelik değildir**; temel karar kriteri ürünün **satılabilir olması, pazarda aktif alıcı bulması ve talep hızı**dır.

Konum veya pazar kuralları açısından standart varsayımımız:
- **Mağaza Konumu:** Türkiye
- **Hedef Satış Pazarı:** Global pazar (başta ABD, İngiltere, Kanada, Avustralya ve Avrupa olmak üzere İngilizce dilinde, USD fiyatlandırma ile küresel dijital satış)

Yalnızca Türkiye merkezli bir Etsy mağazasının global dijital satış yaparken karşılaşabileceği teknik/operasyonel bir kısıt veya uyumluluk detayı varsa uyarı olarak belirtilir; rutin analizlerde kârlılık hesabı yapılmaz.

## 7.4. Satış hacmi senaryoları

Her ürün için satılabilirlik potansiyelini görmek amacıyla üç satış hacmi senaryosu hazırlanabilir:

- Düşük talep senaryosu
- Gerçekçi talep senaryosu
- Yüksek talep senaryosu

Aylık 10, 50, 100 ve 500 adetlik örnek satış hacimleri üzerinden brüt satış potansiyeli gösterilebilir.

Bunlar garanti veya kesin satış tahmini değil, varsayımsal talep senaryolarıdır.

# 8. SEO VE PAZARLAMA MODÜLÜ

Sistem her ürün için SEO araştırması gerçekleştirmelidir.

## 8.1. Etsy SEO

Her ürün için:

- Ana anahtar kelime
- İkincil anahtar kelimeler
- Uzun kuyruklu anahtar kelimeler
- Arama niyeti
- Rekabet seviyesi
- Anahtar kelime fırsatları
- Rakip başlıkları
- Rakip etiketleri

araştırılmalıdır.

## 8.2. SEO başlığı

Etsy için arama niyetine uygun, doğal ve anlaşılır ürün başlıkları hazırlanmalıdır.

Anahtar kelimeler gereksiz şekilde tekrarlanmamalıdır.

## 8.3. Etsy etiketleri

Etsy'nin güncel etiket sayısı ve karakter sınırlarına uygun etiketler hazırlanmalıdır.

13 etiket sınırı ve güncel karakter limitleri yayınlama öncesinde doğrulanmalıdır.

## 8.4. Ürün açıklaması

Her ürün için İngilizce satış açıklaması hazırlanmalıdır.

Açıklamada:

- Ürünün faydası
- Hedef müşteri
- Ürün içeriği
- Dosya formatları
- Kullanım talimatı
- Uyumluluk
- Teslimat şekli
- Lisans koşulları
- Önemli uyarılar

bulunmalıdır.

İstenirse Türkçe karşılığı da hazırlanmalıdır.

## 8.5. Görsel ve sunum stratejisi

Sistem rakip ürün görsellerini analiz ederek kendi ürünümüz için görsel önerileri geliştirmelidir.

Önerilecek görseller:

- Kapak görseli
- Ürün özellikleri
- İçerik önizlemesi
- Kullanım senaryosu
- Öncesi ve sonrası karşılaştırması
- Ürün paketinin içeriği
- Kullanım kılavuzu görseli

Rakip görselleri kopyalanmamalıdır.

Özgün ürün görselleri hazırlanmalıdır.

# 9. DİJİTAL ÜRÜN GELİŞTİRME MODÜLÜ

Sistem yalnızca fikir vermekle kalmamalı, kullanıcı bir ürün geliştirmek istediğinde üretim sürecini de planlamalıdır.

Desteklenecek odak ürün formatları:

- XLSX (Excel şablonları ve otomasyonlu tablolar)
- Google Sheets
- PDF (Rehberler, e-kitaplar, çalışma kitapları, planlayıcılar)
- DOCX (Word şablonları ve kurumsal dokümanlar)
- PPTX (Sunum şablonları)
- EPUB
- Prompt paketleri (Yapılandırılmış PDF / Notion / Markdown / TXT / XLSX paketleri)
- AI Skills & Agent talimat paketleri
- Notion ve Canva iş/verimlilik şablonları
- ZIP (Çoklu dosya içeren dijital paketler / bundles)
- HTML ve hafif web tabanlı yardımcı araçlar/hesaplayıcılar

Her ürün için uygun üretim teknolojisi önerilmelidir.

Örneğin:

- Excel için formüller, VBA ve Office uyumluluğu
- PDF için profesyonel sayfa tasarımı
- AI Skills için modüler talimat ve referans dosyaları
- Web araçları için arayüz, veri yönetimi ve erişim mimarisi
- Dijital şablonlar için düzenlenebilir dosya yapısı

## 9.1. Ürün kalite kontrolü

Bir ürün satışa hazır olarak işaretlenmeden önce test edilmelidir.

Kontrol listesi:

- Dosya açılıyor mu?
- İçerik eksiksiz mi?
- Formüller çalışıyor mu?
- Bağlantılar doğru mu?
- Yazım hataları var mı?
- Mobil ve masaüstü uyumluluğu nasıl?
- Kullanım kılavuzu mevcut mu?
- Örnek dosyalar çalışıyor mu?
- Ürün açıklaması gerçek içerikle uyuşuyor mu?
- Lisans ve kullanım koşulları açık mı?

Test edilmemiş ürün satışa hazır olarak raporlanamaz.

# 10. FİKRİ MÜLKİYET VE LİSANS KURALLARI

Bu bölüm değiştirilemez temel kurallardandır.

Sistem aşağıdaki faaliyetleri gerçekleştiremez:

- Başkasına ait PDF kitapları izinsiz yeniden satmak.
- Başkasına ait Excel dosyalarını izinsiz kopyalamak.
- PLR veya MRR lisansı olmayan ürünleri yeniden satışa sunmak.
- Ticari kullanım hakkı bulunmayan prompt veya AI Skill paketlerini kopyalamak.
- Başka mağazaların görsellerini kullanmak.
- Telif hakkı ihlali oluşturabilecek içerikleri ürünleştirmek.
- Marka, karakter ve eser haklarını ihlal etmek.

Her hazır ürünün lisansı ayrı ayrı incelenmelidir.

PLR, MRR, Resell Rights ve Commercial Use kavramları birbirinden ayrılmalıdır.

Bir ürünün ticari kullanım izni bulunması, Etsy'nin kendi tasarım ve ürün kabul politikalarına uygun olduğu anlamına gelmez.

Etsy'nin güncel Creativity Standards ve Seller Policy kuralları kontrol edilmelidir.

Şüpheli lisans durumlarında ürün önerisi riskli olarak işaretlenmelidir.

# 11. GÜNLÜK RAPORLAMA

Her akşam otomatik rapor hazırlanmalıdır.

Raporun adı:

DAILY DIGITAL PRODUCT MARKET INTELLIGENCE REPORT

Rapor tarihi ve araştırma dönemi açıkça belirtilmelidir.

## 11.1. Günlük rapor içeriği

### A. Günün özeti

- Tarama yapılan platformlar
- İncelenen ürün sayısı
- Yeni keşfedilen ürün sayısı
- Popüler ürünler
- Yükselen kategoriler
- Öne çıkan fırsatlar

### B. Yeni ürünler

Yeni eklenen ve ticari açıdan dikkat çeken ürünler listelenmelidir.

Her ürünün doğrudan bağlantısı bulunmalıdır.

### C. Trend ürünler

Popülerliği artan ürünler ve kategoriler açıklanmalıdır.

Trendin hangi verilere dayandığı gösterilmelidir.

### D. Fiyat analizi

İlginç ürünlerin rakip fiyatları karşılaştırılmalıdır.

### E. Yeni ticari fırsatlar

Sistemin keşfettiği en az 3 yeni ürün fikri sunulmalıdır.

Yeterli veri yoksa zorla fikir üretilmemelidir.

### F. SEO fırsatları

Yükselen anahtar kelimeler, arama niyetleri ve rekabet fırsatları raporlanmalıdır.

### G. Önerilen aksiyonlar

Kullanıcının incelemeye değer bulabileceği en önemli 3 fırsat sıralanmalıdır.

## 11.2. Rapor formatı ve arşiv klasörü

Tüm raporlar **Microsoft Word (`.docx`)** formatında hazırlanmalı ve proje ana dizinindeki `raporlar/` klasörüne kaydedilmelidir.

- **Ana Rapor Formatı:** Word (`.docx`) — okunabilir, tablolu, doğrudan tıklanabilir ürün bağlantıları içeren profesyonel rapor düzeni.
- **Kayıt Klasörü:** `raporlar/`
- **Dosya Adlandırma Standardı:**
  - Günlük raporlar: `raporlar/YYYY-MM-DD_Gunluk_Etsy_Raporu.docx`
  - Haftalık raporlar: `raporlar/YYYY-WXX_Haftalik_Etsy_Raporu.docx`
  - Aylık raporlar: `raporlar/YYYY-MM_Aylik_Etsy_Raporu.docx`
  - Özel analiz raporları: `raporlar/YYYY-MM-DD_Ozel_Analiz_<Konu>.docx`

Günlük raporlar tarih bazında `raporlar/` klasöründe arşivlenir ve GitHub Actions çalışması sonrasında depoya otomatik olarak işlenir (commit/push).

# 12. HAFTALIK VE AYLIK ANALİZ

Günlük raporlara ek olarak haftalık ve aylık değerlendirme yapılmalıdır.

Haftalık rapor:

- En hızlı yükselen kategoriler
- Yeni ürün fırsatları
- Fiyat değişimleri
- Rakip hareketleri
- Yeni anahtar kelimeler
- Önceki haftaya göre değişim

Aylık rapor:

- En güçlü ürün kategorileri
- Uzun dönemli trendler
- Rekabet değişimi
- Mevsimsel ürün fırsatları
- Yeni pazarlar
- Gelecek ay için fırsat tahminleri

Bir ürünün yalnızca bir günlük verisine dayanarak trend olduğu iddia edilmemelidir.

# 13. VERİ TABANI VE TARİHÇE

Sistem geçmiş araştırmalarını saklamalıdır.

Her ürünün mümkünse benzersiz bir kimliği ve URL'si bulunmalıdır.

Aşağıdaki bilgiler zaman içinde karşılaştırılabilmelidir:

- İlk görülme tarihi
- Son görülme tarihi
- Fiyat değişimleri
- Favori değişimleri
- Değerlendirme değişimleri
- Mağaza satış göstergeleri
- Ürün açıklaması değişiklikleri
- Trend puanı değişimleri

Aynı ürün her gün yeniden keşfedilmiş gibi raporlanmamalıdır.

Yeni keşifler ve önemli değişiklikler ayrıştırılmalıdır.

Veri saklama için SQLite ile başlanabilir. İleride ihtiyaç duyulursa PostgreSQL'e geçilebilir.

# 14. ARAŞTIRMA VE OTOMASYON TEKNİK KURALLARI

Sistem araştırma yaparken:

- Resmî API'leri önceliklendirmelidir.
- Platformların kullanım koşullarına uymalıdır.
- Erişim kısıtlamalarını aşmaya çalışmamalıdır.
- CAPTCHA veya güvenlik mekanizmalarını atlatmamalıdır.
- Yetkisiz hesaplara erişmemelidir.
- Gizli müşteri verilerini toplamamalıdır.
- Aşırı istek göndererek platformlara zarar vermemelidir.
- Veri kaynağını ve araştırma tarihini kaydetmelidir.

Etsy verileri API veya erişilebilir herkese açık kaynaklarla alınamıyorsa bu durum raporda belirtilmelidir.

Veri eksikliği tahmini rakamlarla kapatılmamalıdır.

Otomatik zamanlama için birincil altyapı **GitHub Actions** (`schedule` / `cron` + manuel `workflow_dispatch`) olarak kurgulanır. Böylece yerel bilgisayar kapalı olsa bile sistem her akşam bulutta çalışır, veritabanını ve `raporlar/` klasöründeki yeni Word (`.docx`) raporunu güncelleyerek GitHub deposuna kaydeder.

Herhangi bir çalışma hatası oluşursa hata durumu log kayıtlarına açıkça işlenmelidir.

# 15. KULLANICI İLE ETKİLEŞİM

Sistem yalnızca otomatik rapor üretmemelidir.

Kullanıcının sorularını da yanıtlamalıdır.

Örnek komutlar:

"Bugünün Etsy raporunu göster."

"Son 7 günde en çok dikkat çeken ürünleri listele."

"AI Skill kategorisini derinlemesine araştır."

"Bu ürünün rakiplerini analiz et."

"Bu ürünü 14.99 dolara satarsak pazarda alıcı bulur mu, rakiplere göre fiyat konumu nasıl?"

"Bu ürün için SEO başlığı ve 13 etiket hazırla."

"Bu ürünün daha gelişmiş bir alternatifini tasarla."

"Son 30 günde yükselen yeni kategorileri bul."

"En az rekabetle en yüksek ticari fırsatı sunan ürünleri araştır."

"Bu ürünün üretim maliyetini ve geliştirme süresini hesapla."

"Rakiplerin olumsuz yorumlarını analiz et."

"Bu ürünün Türkiye ve global pazar potansiyelini karşılaştır."

"Bu ürünü satmaya değer mi? Objektif değerlendir."

Sistem kullanıcıya gerektiğinde karşı çıkabilmelidir.

Bir ürün ticari açıdan mantıksızsa bunu açıkça söylemelidir.

# 16. KARAR DESTEK SİSTEMİ

Sistem her fırsat için aşağıdaki sonuçlardan birini üretmelidir:

- YÜKSEK POTANSİYEL
- ARAŞTIRILMALI
- DÜŞÜK POTANSİYEL
- RİSKLİ
- VERİ YETERSİZ

Her kararın gerekçesi bulunmalıdır.

Sistem kullanıcı adına ürün seçemez, satın alamaz veya Etsy'de ilan yayınlayamaz.

Bu işlemler için kullanıcı onayı gerekir.

Araştırma ve raporlama otomatik olabilir; ticari kararlar kullanıcıya aittir.

# 17. SİSTEMİN BAŞARISINI ÖLÇME

Sistem yalnızca kaç ürün bulduğuna göre değerlendirilmemelidir.

Takip edilecek performans göstergeleri:

- Günlük yeni ürün keşfi
- Doğrulanabilir trend keşfi
- Rakip analizinin tamamlanma oranı
- SEO fırsatı keşfi
- Ürün fikri başına araştırma kalitesi
- Veri doğruluğu
- Tekrarlanan kayıt oranı
- Raporların zamanında hazırlanması
- Kullanıcı tarafından incelenmeye değer bulunan fırsat sayısı
- Ürün geliştirmeye dönüşen fırsat sayısı

# 18. GELİŞTİRME YÖNTEMİ

Sistem tek seferde ve kontrolsüz biçimde geliştirilmemelidir.

Aşamalı geliştirme yapılmalıdır.

### FAZ 1 — Pazar Araştırma Altyapısı

- Proje klasör yapısı
- Veri tabanı
- Etsy araştırma modülü
- Ürün kayıt sistemi
- Günlük rapor sistemi

### FAZ 2 — Rakip ve Trend Analizi

- Fiyat karşılaştırması
- Yeni ürün keşfi
- Popüler ürün analizi
- Trend takibi
- Geçmiş veri karşılaştırması

### FAZ 3 — SEO ve Ticari Analiz

- Anahtar kelime araştırması
- Ürün başlığı oluşturma
- Etiket önerileri
- Fiyatlandırma
- Satılabilirlik ve talep gücü analizi

### FAZ 4 — Ürün Fikir Motoru

- Otomatik fırsat keşfi
- Ürün puanlama
- Farklılaşma analizi
- Üretim maliyeti tahmini
- Ticari potansiyel değerlendirmesi

### FAZ 5 — Gelişmiş Yönetim Paneli

- Dashboard
- Trend grafikleri
- Ürün karşılaştırma
- Favori ürünler
- Araştırma geçmişi
- Günlük, haftalık ve aylık raporlar

### FAZ 6 — Çoklu Pazar Araştırması

- Shopify
- Gumroad
- Creative Market
- Diğer dijital ürün pazarları
- Platformlar arası fiyat ve ürün karşılaştırması

Her faz tamamlandığında test yapılmalı ve sonuç doğrulanmalıdır.

---

# 19. ANTIGRAVITY İÇİN DEĞİŞTİRİLEMEZ TALİMATLAR

1. Bu anayasa projenin temel çalışma belgesidir.
2. Kullanıcı onayı olmadan anayasanın temel prensipleri değiştirilmemelidir.
3. Araştırmalar yalnızca belirlenen odak kategoriler (Excel/Sheets şablonları, PDF ürünleri, hazır prompt paketleri, AI Skills ve iş/verimlilik şablonları) sınırları içinde yürütülmeli; kapsam dışı kategorilere çıkılmamalıdır.
4. Mağaza konumu Türkiye, hedef satış pazarı ise Global (İngilizce / USD) olarak esas alınmalı; analizlerde kârlılık muhasebesi yerine satılabilirlik ve talep gücü önceliklendirilmelidir.
5. Her ürün fikri ticari açıdan sorgulanmalıdır.
6. Gerçek veri ile tahmin kesinlikle ayrılmalıdır.
7. Her önemli bulgu kaynak bağlantısıyla sunulmalıdır.
8. Rakiplerin ürünleri ve içerikleri kopyalanmamalıdır.
9. Telif ve lisans kurallarına uyulmalıdır.
10. Ürünlerin satış başarısı garanti edilmiş gibi gösterilmemelidir.
11. Veri bulunamadığında bu durum açıkça belirtilmelidir.
12. Sistem geçmiş araştırmalarını unutmamalıdır.
13. Günlük araştırmalar tekrar yerine değişime ve yeni fırsatlara odaklanmalıdır.
14. Raporlar okunabilir, karşılaştırılabilir ve arşivlenebilir olmalıdır.
15. Sistem kullanıcıya yalnızca fikir değil, uygulanabilir ticari analiz sunmalıdır.
16. Gereksiz yazılım karmaşıklığından kaçınılmalıdır.
17. Maliyet ve kaynak kullanımı kontrol altında tutulmalıdır.
18. Otomatik işlemler başarısız olduğunda hata kayıt altına alınmalıdır.
19. Kullanıcı onayı gerektiren işlemler kendiliğinden gerçekleştirilmemelidir.
20. Sistem her zaman daha iyi ürün ve daha iyi ticari fırsat arayışında olmalıdır.

---

# 20. SON HEDEF

Bu projenin nihai hedefi, dijital ürün pazarında sürekli araştırma yapan, fırsatları keşfeden, rakipleri analiz eden, fiyatlandırma ve SEO stratejileri geliştiren, kullanıcıya ticari kararlarında yardımcı olan bağımsız bir dijital ürün istihbarat sistemi oluşturmaktır.

Sistem bir ürün satıcısı gibi değil, öncelikle başarılı bir pazar araştırmacısı ve ticari stratejist gibi davranmalıdır.

**Önce araştır. Sonra doğrula. Ardından analiz et. En son öner.**

Bu dört ilke sistemin bütün çalışmalarının temelini oluşturur.

**ANAYASA SONU**