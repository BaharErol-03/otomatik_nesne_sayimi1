import cv2
import numpy as np
import time
import csv
import datetime

# 1. Videoyu Yükleme (Video dosyasının adını veriyoruz)
cap = cv2.VideoCapture("test_video_2.mp4")

# Döngü başlamadan önce tanımlanacak değişken
toplam_urun = 0
prev_cy = 0  # Ürünün bir önceki karedeki Y koordinatını tutacak
prev_time = 0
video_yazici = None
toplam_urun = 0
buyuk_urun = 0
kucuk_urun = 0
prev_cy = 0
prev_time = 0

# Raporlama dosyası için hazırlık (Döngü öncesi)
csv_dosya_adi = "sayim_raporu.csv"

# Dosyayı 'w' (write) modunda açıp başlıkları yazıyoruz
with open(csv_dosya_adi, mode='w', newline='') as dosya:
    yazici = csv.writer(dosya)
    yazici.writerow(["Tarih_Saat", "Urun_Tipi", "Alan_Piksel", "En_Boy_Orani"])

# 2. Döngü Başlıyor (Video bitene kadar kareleri tek tek çekeceğiz)
while True:
    # ret: Kare başarıyla okundu mu? (True/False)
    # frame: Okunan o anki fotoğraf karesi (bir matris/tablo)
    ret, frame = cap.read()

    # Eğer video bittiyse (veya dosya bozuksa) döngüden çık
    if not ret:
        print("Video akışı bitti veya okunamadı!")
        break
# 1. Gri Tonlama (Renk bilgisini atar, sadece parlaklık kalır)
    gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # 2. HSV Renk Uzayı (Nesne takibi/renk tespiti için daha iyidir)
    hsv_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    
    # 1. Görüntünün yükseklik ve genişlik değerlerini alalım
    height, width = gray_frame.shape[:2]

   # 2. ROI (Kırpma): Üstten %40 kes, ALTTAN da %15 kes (0.85'e kadar al). Sağdan/soldan 150 piksel kes.
    roi_gray = gray_frame[int(height * 0.4):int(height * 0.75), 200:(width-200)]
    roi_frame = frame[int(height * 0.4):int(height * 0.75), 200:(width-200)]

    # 3. Görüntüyü Yumuşatma (Blur)
    blurred = cv2.GaussianBlur(roi_gray, (7, 7), 0)

    # 4. Eşikleme (Threshold)
    ret, threshold_frame = cv2.threshold(blurred, 75, 255, cv2.THRESH_BINARY)

    # 5. Gürültü Temizleme ve Birleştirme (Morfolojik İşlemler)
    kernel = np.ones((10, 10), np.uint8)
    
    # YENİ: Önce Aşındırma (Erosion) - Minik beyazlıkları (tozları) ve ince çizgileri yok et
    eroded_frame = cv2.erode(threshold_frame, kernel, iterations=2)
    
    # Sonra Genişletme (Dilation) - Asıl nesneyi tekrar büyüt ve kopuklukları birleştir
    dilated_frame = cv2.dilate(eroded_frame, kernel, iterations=15)
    
    # 6. Konturları Bul (Artık tertemiz olan dilated_frame üzerinden buluyoruz)
    contours, _ = cv2.findContours(dilated_frame, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # 6. Bulunan her bir kontur için işlem yap
    for cnt in contours:
        area = cv2.contourArea(cnt)
        
        if area > 1000:  # Genel gürültü barajı
            x, y, w, h = cv2.boundingRect(cnt)
            
            # --- EKSİK OLAN KONTUR ÖZELLİKLERİ ---
            # 1. Çevre (Perimeter) Hesaplama
            perimeter = cv2.arcLength(cnt, True)
            
            # 2. En-Boy Oranı (Aspect Ratio) Hesaplama
            aspect_ratio = float(w) / h
            
            # Terminale yazdırıp kontrol edelim (Hoca kodda görmek isteyecektir)
            print(f"Alan: {area:.2f} | Cevre: {perimeter:.2f} | En-Boy Orani: {aspect_ratio:.2f}")
            
            # --- SINIFLANDIRMA MANTIĞI ---
            # Alana göre büyük mü küçük mü olduğuna karar verelim
            if area > 5000:
                tur_etiketi = "Buyuk Somun"
                renk = (0, 255, 0)  # Büyükler yeşil kutu
            else:
                tur_etiketi = "Kucuk Somun"
                renk = (0, 165, 255)  # Küçükler turuncu kutu
            
            # Nesnenin etrafını kendi rengiyle çiz ve üzerine ne olduğunu yaz
            cv2.rectangle(roi_frame, (x, y), (x + w, y + h), renk, 2)
            cv2.putText(roi_frame, tur_etiketi, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, renk, 2)
            
            # Merkez noktasını işaretle
            cx, cy = int(x + w / 2), int(y + h / 2)
            cv2.circle(roi_frame, (cx, cy), 5, (0, 0, 255), -1)
            
            # Çizgiyi ortala
            roi_h, roi_w = roi_frame.shape[:2]
            cizgi_y = int(roi_h / 2)
            cv2.line(roi_frame, (0, cizgi_y), (roi_w, cizgi_y), (255, 0, 0), 2)

            # --- GELİŞTİRİLMİŞ SAYIM VE RAPORLAMA MANTIĞI ---
            if prev_cy < cizgi_y <= cy and prev_cy != 0:
                toplam_urun += 1
                
                # Anlık zamanı al (Örn: 2026-07-08 14:30:15)
                anlik_zaman = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                if area > 5000:
                    buyuk_urun += 1
                    kaydedilecek_tip = "Buyuk Somun"
                else:
                    kucuk_urun += 1
                    kaydedilecek_tip = "Kucuk Somun"
                    
                print(f"[{anlik_zaman}] Urun Gecti! Toplam: {toplam_urun} (Tip: {kaydedilecek_tip})")
                
                # Veriyi anında CSV dosyasına 'a' (append/ekleme) modunda yaz
                with open(csv_dosya_adi, mode='a', newline='') as dosya:
                    yazici = csv.writer(dosya)
                    yazici.writerow([anlik_zaman, kaydedilecek_tip, round(area, 2), round(aspect_ratio, 2)])
            prev_cy = cy

    # Anlık zamanı al ve FPS hesapla
    curr_time = time.time()
    fps = int(1 / (curr_time - prev_time))
    prev_time = curr_time
    
    # Sayaçları ekrana yazdır (Alt alta çakışmayacak şekilde koordinatları ayarladık)
    cv2.putText(roi_frame, f"Toplam Urun: {toplam_urun}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
    cv2.putText(roi_frame, f"Buyuk Somun: {buyuk_urun}", (10, 55), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
    cv2.putText(roi_frame, f"Kucuk Somun: {kucuk_urun}", (10, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 165, 255), 2)
    cv2.putText(roi_frame, f"FPS: {fps}", (10, 105), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    # VİDEO KAYDETME ADIMI
    # İlk karede video yazıcıyı ROI boyutlarına göre otomatik başlatalım
    if video_yazici is None:
        roi_h, roi_w = roi_frame.shape[:2]
        # MP4 formatı için 'mp4v' codec bileşenini kullanıyoruz
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        # Çıktı dosya adı, codec, FPS değeri (30) ve boyutlar
        video_yazici = cv2.VideoWriter('sayim_cikisi.mp4', fourcc, 30.0, (roi_w, roi_h))
    
    # Her bir kareyi (frame) videoya yaz
    video_yazici.write(roi_frame)

    cv2.imshow("Tespit Edilen Nesneler", roi_frame)
    cv2.imshow("Birlestirilmis Maske (Dilation)", dilated_frame)
   
    """
    # Ekranda göster
    cv2.imshow("Somun ve Vida - Renkli", frame)
    cv2.imshow("Somun ve Vida - Gri", gray_frame)
    cv2.imshow("Somun ve Vida - HSV", hsv_frame)
    """

    # 4. Çıkış ve Hız Kontrolü
    # waitKey(30) -> Her bir fotoğraf karesini ekranda 30 milisaniye tutar.

    if cv2.waitKey(30) & 0xFF == ord('q'):
        break

# Döngü bittikten sonra kaynakları serbest bırakma kısmı
cap.release()
if video_yazici is not None:
    video_yazici.release()  # Video dosyasını başarıyla kapat ve kaydet
cv2.destroyAllWindows()