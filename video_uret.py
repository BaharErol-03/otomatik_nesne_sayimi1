import cv2
import numpy as np

# Video ayarları
genislik, yukseklik = 640, 480
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter('yapisik_test_video.mp4', fourcc, 30.0, (genislik, yukseklik))

y_pos = -100
print("Test videosu üretiliyor, lütfen bekleyin...")

while y_pos < yukseklik + 100:
    # Arka plan (Zemin)
    frame = np.ones((yukseklik, genislik, 3), dtype="uint8") * 100 
    
    # Üretim Bandı (Koyu Gri)
    cv2.rectangle(frame, (200, 0), (440, yukseklik), (50, 50, 50), -1)
    
    # YAPIŞIK NESNELER (Beyaz renkte, birbirine geçmiş iki ürün)
    cv2.circle(frame, (320, int(y_pos)), 45, (230, 230, 230), -1)       # 1. Ürün
    cv2.circle(frame, (320, int(y_pos) - 70), 45, (230, 230, 230), -1)  # 2. Ürün (Yapışık)
    
    # Gerçekçilik için hafif gölge/gürültü
    noise = np.random.randint(0, 15, (yukseklik, genislik, 3), dtype='uint8')
    frame = cv2.add(frame, noise)

    out.write(frame)
    y_pos += 4 # Bandın akış hızı
    
out.release()
print("Başarılı! 'yapisik_test_video.mp4' dosyası proje klasörüne kaydedildi.")