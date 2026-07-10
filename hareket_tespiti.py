import cv2

# Kamerayı başlat (0 genelde bilgisayarın varsayılan kamerasıdır)
cap = cv2.VideoCapture("test_video_4.1.mp4")

# "Bir önceki kareyi" hafızada tutacağımız değişken
eski_kare = None

while True:
    # Kameradan canlı görüntüyü oku
    ret, frame = cap.read()
    
    if not ret:
        print("Kameraya bağlanılamadı!")
        break
    frame = cv2.flip(frame, 1)
    # İşlem tasarrufu için görüntüyü griye çevir ve bulanıklaştır (kumlanmaları yoksay)
    gri_kare = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gri_kare = cv2.GaussianBlur(gri_kare, (21, 21), 0)
    
    # Döngünün ilk turunda 'eski_kare' boştur, o yüzden ilk okuduğumuz kareyi eski kare kabul edip döngüyü başa sarıyoruz
    if eski_kare is None:
        eski_kare = gri_kare
        continue
        
    # Mevcut kare ile bir önceki kare arasındaki piksel farklarını bul
    fark = cv2.absdiff(eski_kare, gri_kare)
    
    # Farkları netleştirmek için eşikleme (threshold) uygula
    # Fark değeri 25'ten büyük olan pikselleri bembeyaz (255) yap
    _, maske = cv2.threshold(fark, 25, 255, cv2.THRESH_BINARY)
    
    # Maske üzerindeki beyaz alanların sınırlarını (konturlarını) buluyoruz
    contours, _ = cv2.findContours(maske, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    for cnt in contours:
        # Gürültü filtresi: Alanı 500 pikselden küçük olan ufak ışık titreşimlerini yoksay
        if cv2.contourArea(cnt) < 5000:
            continue
            
        # Geçerli bir hareketse, etrafına dikdörtgen çizmek için koordinatları al
        x, y, w, h = cv2.boundingRect(cnt)
        
        # Orijinal renkli görüntünün üzerine yeşil kutuyu çiz
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        cv2.putText(frame, "Hareket Algilandi", (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
    
    # Pencereleri ekranda göster
    cv2.imshow("Kamera Canli Yayin", frame)
    cv2.imshow("Hareket Algilayici (Maske)", maske)
    
    # 'q' tuşuna basıldığında çık
    if cv2.waitKey(30) & 0xFF == ord('q'):
        break
        
    # EN ÖNEMLİ ADIM: Mevcut tur bitmeden önce, şimdiki kareyi "eski_kare" olarak güncelle
    eski_kare = gri_kare

# Kapatma işlemleri
cap.release()
cv2.destroyAllWindows()