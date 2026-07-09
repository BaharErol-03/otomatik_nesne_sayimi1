# Otomatik Nesne Sayım Sistemi - Gün 1

## Yapılan Çalışma
Projenin temel geliştirme ortamı (VS Code, Python, OpenCV) yapılandırılarak, nesne sayım sisteminin veri kaynağı olacak video akışını işleyecek temel yazılım iskeleti oluşturulmuştur.

## Teknik Özeti
- `cv2.VideoCapture` sınıfı ile video dosyası üzerinden bir veri akış yolu tanımlanmıştır.
- `while True` döngüsü kullanılarak video içeriği kare kare (frame-by-frame) belleğe alınmıştır.
- `cv2.imshow` fonksiyonu ile her kare ekranda anlık olarak görselleştirilmiştir.
- `cv2.waitKey` parametresi ile video oynatma hızı optimize edilmiş ve 'q' tuşu ile programın güvenli bir şekilde sonlandırılması sağlanmıştır.

## Öğrenilenler
- Bilgisayarlı görü (Computer Vision) projelerinde video verisinin aslında bir dizi görüntü karesinden (matris) oluştuğu prensibi kavranmıştır.
- Görüntü akışlarının kaynak yönetimi (release) süreçleri öğrenilmiştir.

## Karşılaşılan Zorluklar
- Geliştirme ortamındaki dosya yolları ve Windows betik çalıştırma politikaları (Execution Policy) ile ilgili erişim sorunları giderilmiştir.

---

# Otomatik Nesne Sayım Sistemi - Gün 2

## Yapılan Çalışma
Görüntü işleme hattına (pipeline) renk uzayı dönüşümleri eklenerek, verinin nesne tespiti için işlenmeye uygun hale getirilmesi sağlanmıştır.

## Teknik Özeti
- `cv2.cvtColor` fonksiyonu kullanılarak, video akışındaki her kare (frame) BGR formatından **Grayscale (Gri Tonlama)** ve **HSV (Renk Uzayı)** formatlarına dönüştürülmüştür.
- Çoklu görüntü katmanları elde edilerek, her bir renk uzayının görüntüleme üzerindeki etkisi gözlemlenmiştir.

## Neden Bu Dönüşümler?
- **Grayscale:** Renk bilgisini kaldırarak sadece parlaklık (luminance) verisine odaklanılmış, bu sayede işlem yükü azaltılmış ve ileride yapılacak kenar algılama/eşikleme (thresholding) işlemleri için hazırlık yapılmıştır.
- **HSV:** Nesne takibi ve renk tabanlı ayrıştırmalarda ışık yansımalarından daha az etkilendiği için, metalik yüzeylerin (somun, vida vb.) tespitinde BGR formatına göre daha kararlı sonuçlar vermesi amaçlanmıştır.

## Elde Edilen Çıktılar
- Uygulama çalıştırıldığında; orijinal renkli görüntü, gri tonlamalı görüntü ve HSV renk uzayı eş zamanlı olarak 3 ayrı pencerede görüntülenmektedir.

## AŞAMA 3: Nesne Tespiti ve Gürültü Filtreleme
**Çalışma:** İlgili alan (ROI) belirlenerek morfolojik işlemlerle nesne sınırları tespit edildi.
**Teknik:** Görüntü kırpma işleminin ardından Gaussian Blur ve Thresholding uygulandı. `cv2.erode` ve `cv2.dilate` (Aşındırma ve Genişletme) işlemleriyle gürültüler temizlenerek beyaz pikseller bütünleştirildi. `cv2.findContours` ile tespit edilen nesnelerin etrafına sınır kutusu (Bounding Box) ve ağırlık merkezi çizildi.

## AŞAMA 3.1: Geometrik Özellikler ve Boyuta Göre Sınıflandırma
**Çalışma:** Tespit edilen nesnelerin geometrik detayları çıkartılarak boyut tabanlı sınıflandırma altyapısı kuruldu.
**Teknik:** `cv2.arcLength` ile konturların çevre (perimeter) uzunluğu hesaplandı. Sınır kutusu (Bounding Box) genişlik ve yükseklik değerleri oranlanarak En-Boy Oranı (Aspect Ratio) elde edildi. Nesnelerin piksel alan büyüklüklerine göre bir eşik değer (5000 piksel) belirlenerek "Büyük Somun" ve "Küçük Somun" ayrımı yapıldı. Sınıflandırma sonuçlarına göre ekrandaki çerçeve renkleri dinamik olarak değiştirildi ve büyük/küçük ürünler için ayrı ayrı sayaçlar entegre edildi.

## AŞAMA 3.2: Endüstriyel İzleme ve Veri Raporlama (Data Logging)
**Çalışma:** Sistemin gerçek zamanlı performansını ölçmek ve elde edilen verileri kalıcı hale getirmek için endüstriyel standartlarda eklentiler yapıldı.
**Teknik:** - `time` kütüphanesi kullanılarak sistemin saniyedeki kare hızı (FPS) hesaplandı ve ekrana dinamik olarak yansıtıldı.
- `cv2.VideoWriter` sınıfı ile işlenen görüntülerin (ROI, maskeler, sayım çizgisi ve kutular) otomatik olarak `sayim_cikisi.mp4` adında bir video dosyasına kaydedilmesi sağlandı.
- `csv` ve `datetime` kütüphaneleri entegre edilerek, banttan geçen her ürünün tespit saati, boyuta göre sınıflandırma etiketi, piksel alanı ve en-boy oranı verilerinin anlık olarak `sayim_raporu.csv` dosyasına yazdırılması (loglanması) başarıyla gerçekleştirildi.
- Sistemin teorik hata analizi (yapışık nesnelerin tek nesne algılanması, ani ışık değişimlerinin maskeyi bozması) yapıldı.

**Sistem Gözlem ve Hata Analizi (Madde 4)**

Geliştirilen sistemin sınırlarını test etmek amacıyla yapılan incelemelerde iki temel hata kaynağı tespit edilmiştir. İlk olarak, sistem sabit bir eşikleme (threshold) değeriyle çalıştığı için ortam ışığına karşı son derece hassastır. Yapılan parametre testlerinde eşik değeri 30'a çekildiğinde maskenin tamamen beyazladığı, 200'e çıkarıldığında ise tamamen karardığı gözlemlenmiştir. Bu durum, gerçek senaryolarda ani ışık değişimlerinin nesne kaybına (eksik sayım), bant üzerine düşen sert gölgelerin ise fazladan alan olarak algılanıp nesne geometrisinin bozulmasına yol açacağını kanıtlamaktadır.