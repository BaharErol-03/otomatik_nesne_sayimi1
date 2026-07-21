import cv2
import numpy as np

# 1. Siyah, boş bir "kuş bakışı" tuval oluştur (300x200 boyutlarında)
test_resmi = np.zeros((300, 200, 3), dtype="uint8")

# 2. Birbirine YAPIŞIK iki nesne (daire) çiziyoruz (Kardan adam gibi düşünebilirsin)
cv2.circle(test_resmi, (100, 100), 40, (255, 255, 255), -1)
cv2.circle(test_resmi, (100, 160), 40, (255, 255, 255), -1)

# Normalde sistem bunu tek bir büyük nesne (Bounding Rect) olarak algılardı.
# Şimdi projendeki Watershed algoritmasını birebir uygulayalım:

# Maske hazırlığı
gri = cv2.cvtColor(test_resmi, cv2.COLOR_BGR2GRAY)
_, fg_mask = cv2.threshold(gri, 200, 255, cv2.THRESH_BINARY)
cekirdek = np.ones((3, 3), np.uint8)
maske = cv2.morphologyEx(fg_mask, cv2.MORPH_OPEN, cekirdek, iterations=2)

# Watershed Adımları
sure_bg = cv2.dilate(maske, cekirdek, iterations=3)

dist_transform = cv2.distanceTransform(maske, cv2.DIST_L2, 5)
_, sure_fg = cv2.threshold(dist_transform, 0.7 * dist_transform.max(), 255, 0)
sure_fg = np.uint8(sure_fg)

unknown = cv2.subtract(sure_bg, sure_fg)

_, markers = cv2.connectedComponents(sure_fg)
markers = markers + 1
markers[unknown == 255] = 0

kus_bakisi_kopya = test_resmi.copy()
markers = cv2.watershed(kus_bakisi_kopya, markers)

# Sonuçları Çizdirme
bulunan_nesne_sayisi = 0
for etiket in range(2, markers.max() + 1):
    hedef_maske = np.zeros(markers.shape, dtype="uint8")
    hedef_maske[markers == etiket] = 255
    
    cnts, _ = cv2.findContours(hedef_maske, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if len(cnts) > 0:
        bulunan_nesne_sayisi += 1
        en_buyuk_cnt = max(cnts, key=cv2.contourArea)
        x, y, w, h = cv2.boundingRect(en_buyuk_cnt)
        
        # Ayrılmış her nesneyi farklı renkte bir dikdörtgen içine al
        renk = (0, 255, 0) if bulunan_nesne_sayisi == 1 else (0, 0, 255)
        cv2.rectangle(test_resmi, (x, y), (x + w, y + h), renk, 2)
        cv2.putText(test_resmi, f"Nesne {bulunan_nesne_sayisi}", (x, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, renk, 1)

print(f"Sistem yapışık kümede toplam {bulunan_nesne_sayisi} nesne buldu ve ayırdı.")

cv2.imshow("Watershed Testi (Yapisik Nesneler)", test_resmi)
cv2.waitKey(0)
cv2.destroyAllWindows()