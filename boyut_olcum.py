import cv2
import numpy as np

video_yolu = "test_video_0.mp4"
cap = cv2.VideoCapture(video_yolu)

PIXEL_PER_MM = 0.92

pts1 = np.float32([[243, 627], [324, 624], [237, 684], [325, 686]])
pts2 = np.float32([[0, 0], [200, 0], [0, 300], [200, 300]])
matrix = cv2.getPerspectiveTransform(pts1, pts2)

olcum_cizgisi_y = 150
olcum_yapildi = False

# history: kaç kareyi arkaplan modeline dahil etsin
# varThreshold: hassasiyet (düşükse daha hassas, yüksekse daha az false positive)
bg_subtractor = cv2.createBackgroundSubtractorMOG2(
    history=300, varThreshold=40, detectShadows=False
)

# İlk birkaç kareyi sadece arkaplanı öğrenmek için "ısınma" turu olarak kullanabiliriz
isinma_kare_sayisi = 30
kare_sayaci = 0

while True:
    ret, frame = cap.read()
    if not ret:
        cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        continue

    kus_bakisi = cv2.warpPerspective(frame, matrix, (200, 300))
    gri = cv2.cvtColor(kus_bakisi, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gri, (5, 5), 0)

    kare_sayaci += 1
    # Isınma döneminde learning rate yüksek tutup arkaplanı hızlı öğrensin
    learning_rate = 0.01 if kare_sayaci > isinma_kare_sayisi else 0.3
    fg_mask = bg_subtractor.apply(blur, learningRate=learning_rate)

    # Gölge/gürültü temizliği
    _, fg_mask = cv2.threshold(fg_mask, 200, 255, cv2.THRESH_BINARY)
    cekirdek = np.ones((7, 7), np.uint8)
    fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_OPEN, cekirdek)
    fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_CLOSE, cekirdek)

    maske = fg_mask  # görüntüleme ve kontur bulma için isim uyumu

    konturlar, _ = cv2.findContours(maske, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.line(kus_bakisi, (0, olcum_cizgisi_y), (200, olcum_cizgisi_y), (0, 0, 255), 2)

    if kare_sayaci > isinma_kare_sayisi and konturlar:
        konturlar = sorted(konturlar, key=cv2.contourArea, reverse=True)
        en_buyuk_kutu = konturlar[0]
        alan = cv2.contourArea(en_buyuk_kutu)

        if 3000 < alan < 45000:
            x, y, w, h = cv2.boundingRect(en_buyuk_kutu)

            # Gürültü şeritleri genelde düzensiz/dişli şekiller olur
            hull = cv2.convexHull(en_buyuk_kutu)
            hull_alani = cv2.contourArea(hull)
            solidity = alan / hull_alani if hull_alani > 0 else 0

            if h > 50 and solidity > 0.75:
                merkez_y = y + (h // 2)

                if olcum_cizgisi_y - 10 < merkez_y < olcum_cizgisi_y + 10:
                    if not olcum_yapildi:
                        genislik_mm = w / PIXEL_PER_MM
                        yukseklik_mm = h / PIXEL_PER_MM

                        cv2.rectangle(kus_bakisi, (x, y), (x + w, y + h), (0, 255, 0), 2)
                        yazi = f"W: {genislik_mm:.1f} mm | H: {yukseklik_mm:.1f} mm"
                        cv2.putText(kus_bakisi, yazi, (x - 20, y - 10),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)

                        print(f"NET ÖLÇÜM -> Genişlik: {genislik_mm:.1f} mm, Yükseklik: {yukseklik_mm:.1f} mm")
                        olcum_yapildi = True

                elif merkez_y > olcum_cizgisi_y + 20:
                    olcum_yapildi = False

    cv2.imshow("Orijinal Video", frame)
    cv2.imshow("Maske (Siyah-Beyaz)", maske)
    cv2.imshow("Boyut Olcum Nesnesi", kus_bakisi)

    if cv2.waitKey(80) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()