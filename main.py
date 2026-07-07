import cv2

# 1. Videoyu Yükleme (Video dosyasının adını veriyoruz)
cap = cv2.VideoCapture("test_video.mp4")

# 2. Döngü Başlıyor (Video bitene kadar kareleri tek tek çekeceğiz)
while True:
    # ret: Kare başarıyla okundu mu? (True/False)
    # frame: Okunan o anki fotoğraf karesi (bir matris/tablo)
    ret, frame = cap.read()

    # Eğer video bittiyse (veya dosya bozuksa) döngüden çık
    if not ret:
        print("Video akışı bitti veya okunamadı!")
        break

    # 3. Okunan kareyi ekranda göster
    cv2.imshow("Somun ve Vida Akisi", frame)

    # 4. Çıkış ve Hız Kontrolü
    # waitKey(30) -> Her bir fotoğraf karesini ekranda 30 milisaniye tutar.

    if cv2.waitKey(30) & 0xFF == ord('q'):
        break

# 5. Temizlik
cap.release()
cv2.destroyAllWindows()