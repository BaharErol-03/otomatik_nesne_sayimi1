import cv2

# İndirdiğin videonun tam adını buraya yaz (örnek: video.mp4)
video_yolu = "test_video_0.mp4" 
cap = cv2.VideoCapture(video_yolu)

# Videodan sadece ilk kareyi oku ve dur
ret, frame = cap.read()
if not ret:
    print("Video okunamadı! Dosya yolunu kontrol et.")
    exit()

# Ekrana sol tıklandığında koordinatları terminale yazdıran fonksiyon
def koordinat_bul(event, x, y, flags, param):
    if event == cv2.EVENT_LBUTTONDOWN:
        print(f"Koordinat: [{x}, {y}]")
        # Tıkladığın yeri görmek için ufak kırmızı bir nokta çizdiriyoruz
        cv2.circle(frame, (x, y), 5, (0, 0, 255), -1)
        cv2.imshow("Koordinat Bulucu", frame)

cv2.imshow("Koordinat Bulucu", frame)
cv2.setMouseCallback("Koordinat Bulucu", koordinat_bul)

print("Lütfen bandın sınırlarını belirlemek için 4 köşesine sırasıyla tıklayın:")
print("1. Sol Üst  |  2. Sağ Üst  |  3. Sol Alt  |  4. Sağ Alt")
print("İşiniz bitince pencere üzerindeyken herhangi bir tuşa basarak kapatın.")

cv2.waitKey(0)
cv2.destroyAllWindows()
cap.release()