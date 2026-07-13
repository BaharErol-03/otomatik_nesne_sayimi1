import cv2
import numpy as np

video_yolu = "test_video_0.mp4" 
cap = cv2.VideoCapture(video_yolu)

PIXEL_PER_MM = 0.92

# Sıralama: Sol-Üst, Sağ-Üst, Sol-Alt, Sağ-Alt
pts1 = np.float32([[246, 622], [333, 623], [240, 673], [334, 678]])

# 2. Çekiştirip dönüştüreceğimiz yeni dümdüz alanın köşeleri (Hedef Noktalar - Dikdörtgen)
# Genişliği 200, yüksekliği 300 piksel olan sanal, dümdüz bir tuval oluşturuyoruz
pts2 = np.float32([[0, 0], [200, 0], [0, 300], [200, 300]])

# 3. Perspektif Dönüşüm Matrisini Hesapla (İşin matematiksel kalbi)
matrix = cv2.getPerspectiveTransform(pts1, pts2)

# Döngüden önce sanal bir ölçüm çizgisi belirle (Y ekseninde, örneğin tam ortada)
olcum_cizgisi_y = 150  # 300 piksellik alanımızın tam ortası

while True:
    ret, frame = cap.read()
    if not ret:
        # Video biterse başa sar (sürekli döngü için)
        cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        continue

    # 1. Görüntüyü Kuş Bakışına Çevir (Düzleştir)
    kus_bakisi = cv2.warpPerspective(frame, matrix, (200, 300))

    # 2. Görüntü İşleme Adımları (Sadece Kuş Bakışı Alan İçinde)
    gri = cv2.cvtColor(kus_bakisi, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gri, (5, 5), 0)
    
    # Bant siyah, kutu renkli/açık olduğu için eşikleme ile kutuyu beyaz yapıyoruz
    _, maske = cv2.threshold(blur, 100, 255, cv2.THRESH_BINARY)

    # 3. Konturları (Nesne Sınırlarını) Bulma
    konturlar, _ = cv2.findContours(maske, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    # Sanal ölçüm çizgisini ekrana kırmızı ile çizelim (Gözümüzle görmek için)
    cv2.line(kus_bakisi, (0, olcum_cizgisi_y), (200, olcum_cizgisi_y), (0, 0, 255), 2)

    for k in konturlar:
        # Çok küçük gürültüleri/lekeleri elemek için alan filtresi
        if cv2.contourArea(k) < 300: 
            continue
        
        # Nesnenin etrafına sınırlayıcı kutu çiz
        x, y, w, h = cv2.boundingRect(k)
        # Nesnenin tam orta noktasını (merkez Y) buluyoruz
        merkez_y = y + (h // 2)
        
        # Eğer nesne o kırmızı çizginin tam üzerindeyse (+- 10 piksel tolerans) ölçümü yap
        if olcum_cizgisi_y - 10 < merkez_y < olcum_cizgisi_y + 10:
            genislik_mm = w / PIXEL_PER_MM
            yukseklik_mm = h / PIXEL_PER_MM
            
            cv2.rectangle(kus_bakisi, (x, y), (x + w, y + h), (0, 255, 0), 2)
            
            # Ekrana artık piksel değil, milimetre (mm) yazdırıyoruz (virgülden sonra 1 basamak ile)
            yazi = f"W: {genislik_mm:.1f} mm | H: {yukseklik_mm:.1f} mm"
            cv2.putText(kus_bakisi, yazi, (x - 20, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
            
            print(f"Nesne Ölçüldü -> Genişlik: {genislik_mm:.1f} mm, Yükseklik: {yukseklik_mm:.1f} mm")
        else:
            # Şimdilik ekrana sadece piksel değerlerini yazdırıyoruz
            cv2.rectangle(kus_bakisi, (x, y), (x + w, y + h), (0, 255, 0), 1)
            cv2.putText(kus_bakisi, f"W:{w}px H:{h}px", (x, y - 5), 
            cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 0), 1)

    # Ekranda görelim
    cv2.imshow("Orijinal Video", frame)
    cv2.imshow("Maske (Siyah-Beyaz)", maske)
    cv2.imshow("Boyut Olcum Nesnesi", kus_bakisi)

    # ESC tuşuna basarak çıkabilirsin
    if cv2.waitKey(80) & 0xFF == 27: 
        break

cap.release()
cv2.destroyAllWindows()