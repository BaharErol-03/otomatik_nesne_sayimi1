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