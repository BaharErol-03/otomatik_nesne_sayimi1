import cv2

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

    # Ekranda göster
    cv2.imshow("Somun ve Vida - Renkli", frame)
    cv2.imshow("Somun ve Vida - Gri", gray_frame)
    cv2.imshow("Somun ve Vida - HSV", hsv_frame)

    # 3. Okunan kareyi ekranda göster
    cv2.imshow("Somun ve Vida Akisi", frame)

    # 4. Çıkış ve Hız Kontrolü
    # waitKey(30) -> Her bir fotoğraf karesini ekranda 30 milisaniye tutar.

    if cv2.waitKey(30) & 0xFF == ord('q'):
        break

# 5. Temizlik
cap.release()
cv2.destroyAllWindows()