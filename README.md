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

### Aşama 4: Dinamik Hareket Tespiti ve Sistem Gözlemleri (Frame Differencing)

Bu aşamada sabit kamera (webcam) üzerinden anlık görüntü alınarak "Kare Farkı" (Frame Differencing) yöntemi ile dinamik hareket tespiti sağlanmıştır. Nesnelerin etrafına gerçek zamanlı sınır kutuları (Bounding Box) çizilmiş ve sistemin sınırlarını anlamak amacıyla kontrollü sabotaj testleri uygulanmıştır.

**Kullanılan Temel OpenCV Fonksiyonları:**
* `cv2.absdiff`: Bir önceki kare ile mevcut kare arasındaki piksel farklarını matematiksel olarak hesaplayarak hareketi bulur.
* `cv2.threshold`: Bulunan piksel farklarını ikili (binary) maskeye dönüştürür.
* `cv2.flip`: Kameradaki ayna etkisini (mirroring) gidererek doğal bir kullanıcı deneyimi sunar.

#### Sistem Gözlemleri

Sistemin karar mekanizmasını analiz etmek için algoritmanın kritik parametreleri kasıtlı olarak bozulmuş ve şu sonuçlar gözlemlenmiştir:

1. **Deney 1: Kumlanma (Noise) Etkisi ve Ön İşlemenin Önemi**
   * **İşlem:** Görüntü ön işleme adımındaki `cv2.GaussianBlur` filtresi devre dışı bırakıldı `(1, 1)`.
   * **Gözlem:** Fiziksel bir hareket olmamasına rağmen, kamera sensöründeki donanımsal ışık dalgalanmaları (gürültü) sistem tarafından hareket olarak algılandı ve ekranda rastgele kutular oluştu.
   * **Sonuç:** Görüntü işlemede pürüzsüzleştirme (smoothing) adımının donanımsal hataları tolere etmek için zorunlu olduğu kanıtlandı.

2. **Deney 2: Karar Eşiği (Threshold) Hassasiyeti**
   * **İşlem:** Maskeleme eşik değeri `25` seviyesinden iki uç noktaya (`10` ve `150`) çekildi.
   * **Gözlem:** Değer `10` yapıldığında sistem aşırı hassaslaştı (paranoyak); mikroskobik gölge değişimlerini bile hareket saydı. Değer `150` yapıldığında ise sistem neredeyse körleşti ve sadece çok keskin kontrast değişimlerine tepki verebildi.
   * **Sonuç:** Eşik değerinin ortam ışığına ve nesne rengine göre sahada hassas bir şekilde kalibre edilmesi gerektiği doğrulandı.

3. **Deney 3: Hayalet İzi (Gecikmeli Hafıza) Zayıflığı**
   * **İşlem:** Döngü sonundaki `eski_kare = gri_kare` güncelleme satırı silinerek sistemin zaman/hafıza algısı kapatıldı.
   * **Gözlem:** Sistemin ilk açılış anındaki kareyi kalıcı arka plan olarak ezberlediği görüldü. Kameranın önünden çekilindiğinde, boş kalan eski konuma (pikseller değiştiği için) devasa bir "hayalet" hareket kutusu çizildi.
   * **Sonuç:** İlkel "Kare Farkı" algoritmasının en büyük zayıflığı tespit edildi. Arka plan referansının dinamik olarak güncellenmemesinin sahte tespitlere (False Positive) yol açtığı kanıtlandı.


## Aşama 5: Arka Plan Çıkarma ve Dinamik Boyut Analizi Çalışmaları

Bugünkü çalışmalarda, sisteme entegre edilen kamera üzerinden gerçek zamanlı arka plan çıkarma (Background Subtraction) ve nesne sınıflandırma işlemleri test edilmiş, karşılaşılan fiziksel kısıtlar doğrultusunda algoritmik güncellemeler yapılmıştır.

### Yapılan Geliştirmeler
* **MOG2 Algoritması Entegrasyonu:** `cv2.createBackgroundSubtractorMOG2` kullanılarak hareketli nesnelerin tespiti sağlandı. 
* **Çevresel Gürültü ve Gölge Optimizasyonu:** Işık yansımaları ve parlamaların nesne gibi algılanmasını önlemek amacıyla MOG2 algoritmasının `varThreshold` değeri 150'ye çıkarıldı ve gri gölge yanılsamalarını engellemek için `detectShadows=False` olarak ayarlandı.
* **Morfolojik İşlemler:** Maske üzerinde oluşan karıncalanmaları temizlemek için eliptik kernel fırçalarıyla (MORPH_ELLIPSE) aşındırma (erosion) ve genişletme (dilation) işlemleri uygulandı.

### Karşılaşılan Problemler ve Uygulanan Çözümler
1. **Hareket Bulanıklığı (Motion Blur) ve Sünme:** Banttan hızlı geçen hafif nesnelerin (örn: 0.25 TL) eksenlerde piksel uzamalarına neden olduğu tespit edildi.
2. **Perspektif ve Lens Distorsiyonu:** Görüntünün kenarlarında oluşan lens bükülmelerinin boyut hesaplamasını yanıltmasını önlemek amacıyla, sayım ve boyutlandırma işlemi yalnızca belirlenen `SAYIM_CIZGISI_Y` referans noktasından geçiş anında (odak noktasında) tetiklenecek şekilde sınırlandırıldı.

### Aşama 6: Perspektif Dönüşümü ve Boyut Ölçümü Modülleri (Proof of Concept)

Açılı kameradan gelen konveyör bant görüntülerindeki nesnelerin fiziksel boyutlarını (mm cinsinden) ölçmek için modüler bir yapı kurulmuş ve birbirine entegre çalışan iki farklı Python dosyası geliştirilmiştir.

**1. Dinamik Kalibrasyon Aracı (`koordinat_secici.py`):**
* **İşlevi:** Projeye farklı kamera açılarından veya farklı fabrikalardan yeni videolar eklendiğinde, perspektif dönüşümü için gereken referans noktalarını hızlıca belirlemek amacıyla tasarlanmıştır.
* **Mekanizma:** OpenCV fare olayları (Mouse Callbacks) kullanılarak, kullanıcının videonun donmuş ilk karesi üzerinden bandın 4 köşesine tıklaması sağlanmış; seçilen X ve Y koordinatları dinamik olarak terminale yazdırılmıştır. Bu sayede manuel piksel sayma işlemi tamamen ortadan kaldırılmıştır.

**2. Ana Boyut Ölçüm Modülü (`boyut_olcum.py`):**
* **Kuş Bakışı Dönüşümü:** Kalibrasyon aracından alınan 4 köşe referans noktası kullanılarak `cv2.getPerspectiveTransform` ve `cv2.warpPerspective` fonksiyonları ile görüntüdeki perspektif distorsiyonu giderilmiş ve bant düzleştirilmiştir.
* **Sanal Ölçüm Çizgisi:** Üç boyutlu nesnelerde oluşan görüş açısı yanılmalarını önlemek için Y ekseninde sabit bir sanal sensör çizgisi tanımlanmıştır. Sınırlandırıcı kutu (Bounding Box) ölçümleri sadece nesne bu sanal hattan geçerken yapılmıştır.
* **Piksel - Milimetre Kalibrasyonu:** Sistemdeki nesnelerin piksel genişlikleri, varsayılan bir referans ölçüye oranlanarak bir `PIXEL_PER_MM` sabiti oluşturulmuş ve sonuçlar dinamik olarak milimetre cinsinden ekrana yazdırılmıştır.

### Aşama 7: Dinamik Arka Plan Çıkarma, Nesne Takibi ve Sayım
Bu aşamada sistem statik ölçümden dinamik takip ve sayım yapısına geçirilmiştir:
* **MOG2 Entegrasyonu:** Ortam ışığı değişimleri ve bant üzerindeki yansımaları tolere etmek için statik eşikleme yerine `cv2.createBackgroundSubtractorMOG2` kullanıldı. Gölgelerin ayrı bir cisim gibi algılanıp sayımı bozmasını engellemek amacıyla gölge algılama kapatılarak (`detectShadows=False`) sadece hareketli nesneler izole edildi.
* **Merkez Takibi:** Aynı cismin bantta ilerlerken birden fazla kez sayılmasını önlemek için, cisim merkezleri (X, Y) Öklid mesafesi baz alınarak kareler arası takip edildi.
* **Referans Çizgisi ile Sayım:** Bant üzerine sanal bir referans çizgisi (`SAYIM_CIZGISI_Y`) çekilerek, cisimlerin bu çizgiyi kestiği an alanlarına göre "Küçük" ve "Büyük" olarak sınıflandırılıp tek seferlik sayılması sağlandı.
* **İnteraktif Kalibrasyon Aracı:** `koordinat_secici.py`, video akışı esnasında durdur/başlat özelliği eklenerek dinamik hale getirildi. Böylece cisim kameranın tam altındayken milimetrik ilgi alan seçimi yapılabiliyor.

## Aşama 8: Sayım Sistemi v1 ve Otomatik CSV Raporlama 

Bu aşamada, geliştirilen statik boyut ölçüm algoritmasına dinamik bir sayım sistemi ve veri loglama özelliği entegre edilmiştir. Sistem, bant üzerinden geçen ürünlerin sadece boyutunu hesaplamakla kalmayıp, endüstriyel standartlarda otomatik veri üretir hale getirilmiştir.

**Eklenen Özellikler:**
* **Sanal Sayım Çizgisi:** Y=155 piksel koordinatına yerleştirilen referans çizgisi ile nesnelerin geçiş anı tespit edilmektedir.
* **Hatasız Sayım Mantığı:** Sistem, durum bayrakları (flag) ve merkez takibi mantığı ile çift sayma (double-counting) hatalarını kod seviyesinde engellemektedir.
* **Otomatik Veri Kaydı (CSV):** Tespit edilen her nesnenin W (Genişlik) ve H (Yükseklik) değerleri, geçiş anında otomatik olarak `olcum_raporu.csv` dosyasına kaydedilerek 50 nesnelik test raporu oluşturulmuştur.
* **Performans Optimizasyonu:** Şekil algılama (`approxPolyDP`) test edilmiş, ancak bant üzerindeki anlık hareketlerde köşelerin stabil tespit edilememesi nedeniyle ana sistemin hızını ve kararlılığını korumak adına bu özellik devreden çıkarılmıştır. Doğrudan alan ve boyut odaklı ölçüme devam edilmiştir.

## Aşama 9: Kod Düzenlemesi ve Test Ortamı Hata Ayıklaması

Boyut ölçüm ve sayım sisteminin kod yapısı daha okunaklı hale getirilmiş ve test senaryosundaki döngü hataları giderilmiştir.

## Aşama 10: Id atama, çift sayım problemi (boyut_olcum.py) 
* **Kod İyileştirmesi:** Dosya içerisindeki dağınık yapılar toparlanarak kodun genel okunabilirliği ve düzeni artırıldı.
* **Test Ortamı Optimizasyonu:** Kesintisiz test akışı için videonun başa sardığı durumlarda (loop), önceki turdan kilitli kalan durum bayraklarının (`olcum_yapildi` ve `sayim_yapildi`) otomatik sıfırlanması sağlandı. Böylece sonsuz döngüde atlama yapmadan, kayıpsız ölçüm ve sayım akışı elde edildi.

**Merkez Noktası Takibi:** Görüntü üzerindeki nesnelerin merkez koordinatları matematiksel olarak hesaplanmış, kareler arası eşleştirme algoritması kurularak her nesneye benzersiz bir kimlik (ID) atanmıştır.

**Çift Sayma Probleminin Çözümü:** "Bir nesne yalnızca bir kez sayılır" mantığı kurularak, her ID için bağımsız durum bellekleri (sayildi_mi, olculdu_mu) sisteme entegre edilmiştir. Maske yırtılmaları veya hattaki yavaşlamalardan kaynaklanan mükerrer sayım hataları tamamen giderilmiştir.

**Geçici Kayıp Toleransı:** Nesnelerin kamera açısında veya maskeleme işleminde anlık olarak algılanamaması durumunda ID atamalarının değişmesini engellemek amacıyla, sisteme kare bazlı bir izleme hafızası (tolerans süresi) eklenmiştir.

**Dinamik Raporlama ve Doğruluk Testi:** 100 nesnelik test senaryosu baz alınarak sistemin kesintisiz çalışması sağlanmış; başarılı sayım verileri ve milimetrik boyut (Genişlik/Yükseklik) ölçümleri, atlamalar filtrelenerek sıralı bir şekilde olcum_raporu.csv dosyasına aktarılmıştır.

## Aşama 11: Yapışık cisim problemi ve ışık farklılıkları problemleri çözülmüştür.
Bu aşamada sistemin zorlu endüstriyel koşullarda (düşük ışık, birbirine temas eden ürünler, düşük çözünürlük) kararlı ve hatasız çalışmasını sağlamak amacıyla algoritmik iyileştirmeler yapılmış ve sistemin dayanıklılığı (robustness) artırılmıştır.

**Yapışık Nesnelerin Ayrılması (Watershed Algoritması):** Üretim bandında birbirine çok yakın veya temas ederek ilerleyen nesnelerin tek bir devasa kutu olarak algılanması problemi çözülmüştür. Mesafe dönüşümü (Distance Transform) algoritması uygulanarak nesnelerin merkez zirve noktaları tespit edilmiş, tepe noktası eşiği (threshold) optimum seviyede (0.95) ayarlanarak yapışık nesneler ortadan ikiye bölünmüş ve sisteme ayrı ID'ler ile kaydedilmiştir.

**Işık ve Kontrast Dayanıklılığı (CLAHE):** Düşük çözünürlüklü ve kötü ışıklandırılmış fabrika ortamlarında nesnelerin siyah banttan net bir şekilde ayrışabilmesi için görüntü işleme hattına ön filtre olarak CLAHE (Contrast Limited Adaptive Histogram Equalization) entegre edilmiştir.

**Gelişmiş Maske Onarımı (Hole Filling & Morphology):** Arka plan çıkarıcı (MOG2) algoritmalarının pürüzsüz nesnelerde yarattığı "içi boş nesne" (hollow object) zafiyeti, kontur dolgusu (drawContours) yöntemiyle giderilmiştir. Ayrıca maske üzerindeki kopukluklar cv2.MORPH_CLOSE ve cv2.MORPH_OPEN çekirdek işlemleri ile dinamik olarak onarılmıştır.

**Sentetik Test Verisi Üretimi (Simülasyon):** Algoritmanın sınırlarını güvenli bir ortamda test edebilmek amacıyla, istenilen boyut ve hızda yapışık nesneler barındıran simülasyon videoları üreten bağımsız bir test modülü (video_uret.py) geliştirilmiştir. Sistemin başarı oranları bu kusursuz sentetik verilerle doğrulanmıştır.