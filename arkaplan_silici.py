import cv2
import numpy as np

arka_plan = cv2.createBackgroundSubtractorMOG2(history=300, varThreshold=25, detectShadows=True)
# detectShadows=True önemli: parlak metal yüzeylerdeki yansımalar/gölgeler

kernel_kucuk = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
kernel_orta  = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))

KUCUK_MIN_ALAN = 200     # bundan küçükse = gürültü, yok say
KUCUK_MAX_ALAN = 400    # bu aralık = "küçük" parça (örn: somun)
BUYUK_MIN_ALAN = 2000    # bundan büyük = "büyük" parça (örn: vida/cıvata)

SAYIM_CIZGISI_Y = 150   # bandın aktığı yöne göre X de olabilir

# Geçmiş karelerde takip edilen nesne merkezleri (basit takip için)
takip_edilenler = []   # [(x, y, sayildi_mi)]
TAKIP_MESAFESI = 150     # aynı nesne kabul etme mesafesi (piksel)

kucuk_sayac = 0
buyuk_sayac = 0

kamera = cv2.VideoCapture("test_video_4.1.mp4")

while True:
    ret, frame = kamera.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    frame = frame[85:455, 300:800]
    frame_blur = cv2.GaussianBlur(frame, (5, 5), 0)
    ham_maske = arka_plan.apply(frame_blur)

    _, maske = cv2.threshold(ham_maske, 200, 255, cv2.THRESH_BINARY)

    # --- Morfolojik temizlik ---
    maske = cv2.morphologyEx(maske, cv2.MORPH_OPEN, kernel_kucuk)   # ufak tozları eritme
    maske = cv2.morphologyEx(maske, cv2.MORPH_CLOSE, kernel_orta)   # delikleri kapatma

    # --- Tüm nesnelerin konturlarını bul ---
    konturlar, _ = cv2.findContours(maske, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    yeni_takip = []

    for k in konturlar:
        alan = cv2.contourArea(k)
        if alan < KUCUK_MIN_ALAN:
            continue  # gürültü, atla

        x, y, w, h = cv2.boundingRect(k)
        merkez_x, merkez_y = x + w // 2, y + h // 2

        # Boyut sınıfı belirle
        if h <= KUCUK_MAX_ALAN:
            etiket = "KUCUK"
            renk = (0, 255, 255)  # sari
        else:
            etiket = "BUYUK"
            renk = (0, 0, 255)  # kirmizi

        eslesti = False
        for i, (eski_x, eski_y, sayildi) in enumerate(takip_edilenler):
            mesafe = np.hypot(merkez_x - eski_x, merkez_y - eski_y)
            if mesafe < TAKIP_MESAFESI:
                eslesti = True
                # Nesne çizgiyi henüz geçmediyse ve şimdi geçtiyse SAY
                if not sayildi and merkez_y > SAYIM_CIZGISI_Y:

                    print(f"!!! TAKİPLİ GEÇİŞ !!! Mavi çizgideki NET YÜKSEKLİK (h): {h}")

                    if etiket == "KUCUK":
                        kucuk_sayac += 1
                    else:
                        buyuk_sayac += 1
                    sayildi = True
                yeni_takip.append((merkez_x, merkez_y, sayildi))
                break

        if not eslesti:
            # İlk defa görülüyor
            sayildi_ilk = merkez_y > SAYIM_CIZGISI_Y
            if sayildi_ilk:

                print(f"!!! ANİ GEÇİŞ !!! Mavi çizgideki NET YÜKSEKLİK (h): {h}")
                if etiket == "KUCUK":
                    kucuk_sayac += 1
                else:
                    buyuk_sayac += 1
            yeni_takip.append((merkez_x, merkez_y, sayildi_ilk))

        cv2.rectangle(frame, (x, y), (x + w, y + h), renk, 2)
        cv2.putText(frame, f"{etiket} ({int(alan)})", (x, y - 8),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, renk, 2)

    takip_edilenler = yeni_takip

    # Sayım çizgisini çiz
    cv2.line(frame, (0, SAYIM_CIZGISI_Y), (frame.shape[1], SAYIM_CIZGISI_Y), (255, 0, 0), 2)

    # Sayaçları ekrana yaz
    cv2.putText(frame, f"Kucuk: {kucuk_sayac}", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
    cv2.putText(frame, f"Buyuk: {buyuk_sayac}", (10, 60),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

    cv2.imshow("Bant Sayim Sistemi", frame)
    cv2.imshow("Maske", maske)

    if cv2.waitKey(30) & 0xFF == ord('q'):
        break

kamera.release()
cv2.destroyAllWindows()