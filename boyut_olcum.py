import cv2
import numpy as np
import csv
import math

 
video_yolu = "test_video_0.mp4"
cap = cv2.VideoCapture(video_yolu)
 
PIXEL_PER_MM = 0.92
 
pts1 = np.float32([[243, 627], [324, 624], [237, 684], [325, 686]])
pts2 = np.float32([[0, 0], [200, 0], [0, 300], [200, 300]])
matrix = cv2.getPerspectiveTransform(pts1, pts2)
 
olcum_cizgisi_y = 150
olcum_yapildi = False
 
SAYIM_CIZGISI_Y = 155
sayim_yapildi = False
 
bg_subtractor = cv2.createBackgroundSubtractorMOG2(
    history=300, varThreshold=40, detectShadows=False
)
 
isinma_kare_sayisi = 30
kare_sayaci = 0
 
TAKIP_MESAFESI = 60
 
toplam_urun_sayisi = 0
sonraki_nesne_id = 0
takip_edilen_nesneler = []
kaybolma_sayaclari = {}
MAX_KAYBOLMA_SURESI = 10
 
with open("olcum_raporu.csv", mode="w", newline="", encoding="utf-8") as dosya:
    yazici = csv.writer(dosya)
    yazici.writerow(["Urun_No", "Genislik_W_mm", "Yukseklik_H_mm"])
 
while True:
    ret, frame = cap.read()
    if not ret:
        cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        olcum_yapildi = False 
        sayim_yapildi = False
        continue
 
    kus_bakisi = cv2.warpPerspective(frame, matrix, (200, 300))
    gri = cv2.cvtColor(kus_bakisi, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gri, (5, 5), 0)
 
    kare_sayaci += 1
    learning_rate = 0.01 if kare_sayaci > isinma_kare_sayisi else 0.3
    fg_mask = bg_subtractor.apply(blur, learningRate=learning_rate)
 
    _, fg_mask = cv2.threshold(fg_mask, 200, 255, cv2.THRESH_BINARY)
    cekirdek = np.ones((7, 7), np.uint8)
    fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_OPEN, cekirdek)
    fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_CLOSE, cekirdek)
 
    maske = fg_mask
 
    konturlar, _ = cv2.findContours(maske, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
 
    cv2.line(kus_bakisi, (0, olcum_cizgisi_y), (200, olcum_cizgisi_y), (0, 0, 255), 2)
    cv2.line(kus_bakisi, (0, SAYIM_CIZGISI_Y), (200, SAYIM_CIZGISI_Y), (255, 0, 0), 2)
 
    cv2.putText(
        kus_bakisi,
        f"Uretilen Toplam Urun: {toplam_urun_sayisi}",
        (10, 25),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (0, 255, 255),
        2,
    )
 
    if kare_sayaci > isinma_kare_sayisi:
        su_anki_merkezler = []
        su_anki_boyutlar = {} # Ölçüm ve çizim için w, h, x, y değerlerini saklayacağız

        for kontur in konturlar:
            alan = cv2.contourArea(kontur)
            
            if 3000 < alan < 45000:
                x, y, w, h = cv2.boundingRect(kontur)
                hull = cv2.convexHull(kontur)
                hull_alani = cv2.contourArea(hull)
                solidity = alan / hull_alani if hull_alani > 0 else 0
                
                if h > 50 and solidity > 0.75:
                    merkez_x = x + (w // 2)
                    merkez_y = y + (h // 2)
                    
                    su_anki_merkezler.append((merkez_x, merkez_y))
                    # Merkez koordinatını anahtar olarak kullanıp boyutları kaydediyoruz
                    su_anki_boyutlar[(merkez_x, merkez_y)] = (w, h, x, y)
                    
        # --- ADIM 3: EŞLEŞTİRME VE ID ATAMA (CENTROID TRACKING) ---
        su_anki_takip = {} # Sadece bu karede aktif veya hafızada olanları tutacak

        if len(takip_edilen_nesneler) == 0:
            # Ekranda hiç takip edilen nesne yoksa, hepsine yeni ID ver
            for pt in su_anki_merkezler:
                # Format: (x, y, sayildi_mi, olculdu_mu)
                takip_edilen_nesneler[sonraki_nesne_id] = (pt[0], pt[1], False, False)
                kaybolma_sayaclari[sonraki_nesne_id] = 0
                su_anki_takip[sonraki_nesne_id] = (pt[0], pt[1], False, False)
                sonraki_nesne_id += 1
        else:
            nesne_idleri = list(takip_edilen_nesneler.keys())
            eski_merkezler = [takip_edilen_nesneler[id][:2] for id in nesne_idleri]
            
            kullanilan_idler = set()
            kullanilan_merkez_idx = set()
            
            # Eski merkezlerle yeni merkezleri mesafeye göre eşleştir
            for i, (eski_x, eski_y) in enumerate(eski_merkezler):
                nesne_id = nesne_idleri[i]
                
                en_kisa_mesafe = float('inf')
                eslesen_idx = -1
                
                for j, (yeni_x, yeni_y) in enumerate(su_anki_merkezler):
                    if j in kullanilan_merkez_idx:
                        continue
                    
                    mesafe = math.hypot(eski_x - yeni_x, eski_y - yeni_y)
                    
                    if mesafe < en_kisa_mesafe:
                        en_kisa_mesafe = mesafe
                        eslesen_idx = j
                
                # Eğer eşleşen nokta yeterince yakınsa (TAKIP_MESAFESI)
                if eslesen_idx != -1 and en_kisa_mesafe < TAKIP_MESAFESI:
                    yeni_x, yeni_y = su_anki_merkezler[eslesen_idx]
                    _, _, sayildi_mi, olculdu_mu = takip_edilen_nesneler[nesne_id]
                    
                    su_anki_takip[nesne_id] = (yeni_x, yeni_y, sayildi_mi, olculdu_mu)
                    kaybolma_sayaclari[nesne_id] = 0 # Ekranda gördük, sayacı sıfırla
                    
                    kullanilan_idler.add(nesne_id)
                    kullanilan_merkez_idx.add(eslesen_idx)
            
            # Eşleşmeyen YENİ merkezleri sisteme ekle (Yeni Nesne)
            for j, pt in enumerate(su_anki_merkezler):
                if j not in kullanilan_merkez_idx:
                    su_anki_takip[sonraki_nesne_id] = (pt[0], pt[1], False, False)
                    kaybolma_sayaclari[sonraki_nesne_id] = 0
                    sonraki_nesne_id += 1
            
            # Eşleşmeyen ESKİ nesnelerin kaybolma süresini artır
            for nesne_id in nesne_idleri:
                if nesne_id not in kullanilan_idler:
                    kaybolma_sayaclari[nesne_id] += 1
                    if kaybolma_sayaclari[nesne_id] <= MAX_KAYBOLMA_SURESI:
                        # Hemen silme, son bilinen konumunda bir süre daha hatırla
                        su_anki_takip[nesne_id] = takip_edilen_nesneler[nesne_id]
                    else:
                        # Çok uzun süre görünmedi, listeden çıkar
                        kaybolma_sayaclari.pop(nesne_id, None)

        # Takip listemizi güncel listeyle değiştiriyoruz
        takip_edilen_nesneler = su_anki_takip.copy()
        
        # --- ADIM 4: SAYIM, ÖLÇÜM VE EKRANA ÇİZİM ---
        for nesne_id, veriler in takip_edilen_nesneler.items():
            merkez_x, merkez_y, sayildi_mi, olculdu_mu = veriler
            
            # Nesne o an ekrandaysa (boyutlar sözlüğünde varsa) işlemleri ve çizimleri yap
            if (merkez_x, merkez_y) in su_anki_boyutlar:
                w, h, x, y = su_anki_boyutlar[(merkez_x, merkez_y)]
                
                # Ekrana yeşil kutuyu ve nesne ID'sini çiz (Gün 16-17 Görevi)
                cv2.rectangle(kus_bakisi, (x, y), (x + w, y + h), (0, 255, 0), 2)
                cv2.putText(
                    kus_bakisi, f"ID: {nesne_id}", (x, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2
                )
                
                # ÖLÇÜM İŞLEMİ
                if olcum_cizgisi_y - 10 < merkez_y < olcum_cizgisi_y + 10:
                    if not olculdu_mu:  # Sadece 1 kez ölç
                        genislik_mm = w / PIXEL_PER_MM
                        yukseklik_mm = h / PIXEL_PER_MM
                        
                        print(f"NET ÖLÇÜM -> ID: {nesne_id} | Genişlik: {genislik_mm:.1f} mm, Yükseklik: {yukseklik_mm:.1f} mm")
                        
                        # Nesnenin "ölçüldü" durumunu True yap
                        takip_edilen_nesneler[nesne_id] = (merkez_x, merkez_y, sayildi_mi, True)
                
                # Ekranda ölçüm değerlerini gösterme (Anlık)
                genislik_mm_anlik = w / PIXEL_PER_MM
                yukseklik_mm_anlik = h / PIXEL_PER_MM
                cv2.putText(
                    kus_bakisi, f"W: {genislik_mm_anlik:.1f} H: {yukseklik_mm_anlik:.1f}",
                    (x - 10, y + h + 15), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1
                )

                # SAYIM VE RAPORLAMA İŞLEMİ (Gün 18-19 ve Gün 20 Görevleri)
                if SAYIM_CIZGISI_Y - 10 < merkez_y < SAYIM_CIZGISI_Y + 10:
                    if not sayildi_mi:  # Çift saymayı önleme: Sadece 1 kez say
                        toplam_urun_sayisi += 1
                        
                        # Nesnenin "sayıldı" durumunu True yap
                        _, _, _, guncel_olculdu_mu = takip_edilen_nesneler[nesne_id]
                        takip_edilen_nesneler[nesne_id] = (merkez_x, merkez_y, True, guncel_olculdu_mu)
                        
                        # CSV dosyasına ölçüm raporunu ekle (Urun_No yerine nesne_id yazdırıyoruz)
                        try:
                            with open("olcum_raporu.csv", mode="a", newline="", encoding="utf-8") as dosya:
                                yazici = csv.writer(dosya)
                                yazici.writerow([
                                    toplam_urun_sayisi,
                                    round(genislik_mm_anlik, 1), 
                                    round(yukseklik_mm_anlik, 1)
                                ])
                        except Exception as e:
                            print(f"Rapor yazdırılırken hata oluştu: {e}")
 
    cv2.imshow("Orijinal Video", frame)
    cv2.imshow("Maske (Siyah-Beyaz)", maske)
    cv2.imshow("Boyut Olcum Nesnesi", kus_bakisi)
 
    if cv2.waitKey(80) & 0xFF == 27:
        break
 
cap.release()
cv2.destroyAllWindows()