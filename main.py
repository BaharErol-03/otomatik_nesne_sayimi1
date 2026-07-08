import cv2
import numpy as np

# 1. Videoyu Yükleme (Video dosyasının adını veriyoruz)
cap = cv2.VideoCapture("test_video_2.mp4")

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

    # 7. Bulunan her bir kontur için işlem yap
    for cnt in contours:
        area = cv2.contourArea(cnt)
        
        # Alanı biraz daha büyütelim ki ufak tefek parazitleri kesinlikle almasın
        if area > 1000:
            x, y, w, h = cv2.boundingRect(cnt)
            cv2.rectangle(roi_frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            
            cx, cy = int(x + w / 2), int(y + h / 2)
            cv2.circle(roi_frame, (cx, cy), 5, (0, 0, 255), -1)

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

# 5. Temizlik
cap.release()
cv2.destroyAllWindows()