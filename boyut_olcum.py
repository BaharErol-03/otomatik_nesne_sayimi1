import cv2
import numpy as np
import csv
import math
import config  # YENİ: Ayar dosyamızı sisteme dahil ettik

def ana_sistemi_baslat():
    # Değişkenler artık config dosyasından çekiliyor
    cap = cv2.VideoCapture(config.VIDEO_YOLU)
    
    pts1 = np.float32([[200, 480], [440, 480], [200, 0], [440, 0]])
    pts2 = np.float32([[0, 0], [200, 0], [0, 300], [200, 300]])
    matrix = cv2.getPerspectiveTransform(pts1, pts2)
    
    bg_subtractor = cv2.createBackgroundSubtractorMOG2(
        history=300, varThreshold=40, detectShadows=False
    )
    
    kare_sayaci = 0
    toplam_urun_sayisi = 0
    sonraki_nesne_id = 0
    takip_edilen_nesneler = {}
    kaybolma_sayaclari = {}
    
    # Rapor dosyasını hazırlama
    with open("olcum_raporu.csv", mode="w", newline="", encoding="utf-8") as dosya:
        yazici = csv.writer(dosya)
        yazici.writerow(["Urun_No", "Genislik_W_mm", "Yukseklik_H_mm"])
        
    while True:
        ret, frame = cap.read()
        if not ret:
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            continue
            
        kus_bakisi = cv2.warpPerspective(frame, matrix, (200, 300))
        
        gri = cv2.cvtColor(kus_bakisi, cv2.COLOR_BGR2GRAY)
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
        gri_clahe = clahe.apply(gri)
        blur = cv2.GaussianBlur(gri_clahe, (7, 7), 0)
        
        kare_sayaci += 1
        learning_rate = 0.01 if kare_sayaci > config.ISINMA_KARE_SAYISI else 0.3
        fg_mask = bg_subtractor.apply(blur, learningRate=0.001)
        
        # WATERSHED İLE YAPIŞIK NESNELERİ AYIRMA
        _, fg_mask = cv2.threshold(fg_mask, 200, 255, cv2.THRESH_BINARY)
        # Sadece çerçevesi alınan şekillerin içini doldur 
        gecici_konturlar, _ = cv2.findContours(fg_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(fg_mask, gecici_konturlar, -1, 255, -1)
        # 1. Delikleri kapatmak için BÜYÜK çekirdek (CLOSE)
        kapanis_cekirdegi = np.ones((3, 3), np.uint8)
        maske = cv2.morphologyEx(fg_mask, cv2.MORPH_CLOSE, kapanis_cekirdegi, iterations=2)
        
        # 2. Etraftaki ufak gürültüleri silmek için KÜÇÜK çekirdek (OPEN)
        acilis_cekirdegi = np.ones((5, 5), np.uint8)
        maske = cv2.morphologyEx(maske, cv2.MORPH_OPEN, acilis_cekirdegi, iterations=1)
        
        # 1. Kesin arka planı bul (Sure Background)
        sure_bg = cv2.dilate(maske, acilis_cekirdegi, iterations=3)
        
        # 2. Kesin ön planı bul (Sure Foreground) - Mesafe Dönüşümü ile
        dist_transform = cv2.distanceTransform(maske, cv2.DIST_L2, 5)
        # Tepe noktalarını bulmak için eşik değeri uyguluyoruz
        _, sure_fg = cv2.threshold(dist_transform, 0.95 * dist_transform.max(), 255, 0) #"Sadece ve sadece nesnenin en tepesindeki en sivri %5'lik kısmı merkez olarak kabul et, gerisini kes at!"
        sure_fg = np.uint8(sure_fg)
        
        # 3. Sınır bölgesi (Unknown region)
        unknown = cv2.subtract(sure_bg, sure_fg)
        
        # 4. Etiketleme (Marker labelling)
        _, markers = cv2.connectedComponents(sure_fg)
        markers = markers + 1         # Arka planı 0 yerine 1 yapıyoruz
        markers[unknown == 255] = 0   # Sınırları 0 yapıyoruz
        
        # 5. Watershed Uygulaması (Orijinal renkli kopya üzerinde)
        kus_bakisi_kopya = kus_bakisi.copy()
        markers = cv2.watershed(kus_bakisi_kopya, markers)
        
        # 6. Birbirinden ayrılmış nesnelerin konturlarını listeye ekle
        konturlar = []
        for etiket in range(2, markers.max() + 1):
            hedef_maske = np.zeros(markers.shape, dtype="uint8")
            hedef_maske[markers == etiket] = 255
            
            cnts, _ = cv2.findContours(hedef_maske, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            if len(cnts) > 0:
                en_buyuk_cnt = max(cnts, key=cv2.contourArea)
                konturlar.append(en_buyuk_cnt)
        
        # Çizgi kordinatları config'den geliyor
        cv2.line(kus_bakisi, (0, config.OLCUM_CIZGISI_Y), (200, config.OLCUM_CIZGISI_Y), (0, 0, 255), 2)
        cv2.line(kus_bakisi, (0, config.SAYIM_CIZGISI_Y), (200, config.SAYIM_CIZGISI_Y), (255, 0, 0), 2)
        
        cv2.putText(kus_bakisi, f"Uretilen Toplam Urun: {toplam_urun_sayisi}", (10, 25),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2)
        
        if kare_sayaci > config.ISINMA_KARE_SAYISI:
            su_anki_merkezler = []
            su_anki_boyutlar = {}
            
            for kontur in konturlar:
                alan = cv2.contourArea(kontur)
                # Filtreler config'den geliyor
                if config.MIN_ALAN < alan < config.MAX_ALAN:
                    x, y, w, h = cv2.boundingRect(kontur)
                    hull = cv2.convexHull(kontur)
                    hull_alani = cv2.contourArea(hull)
                    solidity = alan / hull_alani if hull_alani > 0 else 0
                    
                    if h > config.MIN_YUKSEKLIK and solidity > config.MIN_SOLIDITY:
                        merkez_x = x + (w // 2)
                        merkez_y = y + (h // 2)
                        su_anki_merkezler.append((merkez_x, merkez_y))
                        su_anki_boyutlar[(merkez_x, merkez_y)] = (w, h, x, y)
                        
            # EŞLEŞTİRME VE ID ATAMA (TRACKING) 
            su_anki_takip = {}
            if len(takip_edilen_nesneler) == 0:
                for pt in su_anki_merkezler:
                    takip_edilen_nesneler[sonraki_nesne_id] = (pt[0], pt[1], False, False)
                    kaybolma_sayaclari[sonraki_nesne_id] = 0
                    su_anki_takip[sonraki_nesne_id] = (pt[0], pt[1], False, False)
                    sonraki_nesne_id += 1
            else:
                nesne_idleri = list(takip_edilen_nesneler.keys())
                eski_merkezler = [takip_edilen_nesneler[id][:2] for id in nesne_idleri]
                kullanilan_idler = set()
                kullanilan_merkez_idx = set()
                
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
                            
                    if eslesen_idx != -1 and en_kisa_mesafe < config.TAKIP_MESAFESI:
                        yeni_x, yeni_y = su_anki_merkezler[eslesen_idx]
                        _, _, sayildi_mi, olculdu_mu = takip_edilen_nesneler[nesne_id]
                        su_anki_takip[nesne_id] = (yeni_x, yeni_y, sayildi_mi, olculdu_mu)
                        kaybolma_sayaclari[nesne_id] = 0
                        kullanilan_idler.add(nesne_id)
                        kullanilan_merkez_idx.add(eslesen_idx)
                        
                for j, pt in enumerate(su_anki_merkezler):
                    if j not in kullanilan_merkez_idx:
                        su_anki_takip[sonraki_nesne_id] = (pt[0], pt[1], False, False)
                        kaybolma_sayaclari[sonraki_nesne_id] = 0
                        sonraki_nesne_id += 1
                        
                for nesne_id in nesne_idleri:
                    if nesne_id not in kullanilan_idler:
                        kaybolma_sayaclari[nesne_id] += 1
                        if kaybolma_sayaclari[nesne_id] <= config.MAX_KAYBOLMA_SURESI:
                            su_anki_takip[nesne_id] = takip_edilen_nesneler[nesne_id]
                        else:
                            kaybolma_sayaclari.pop(nesne_id, None)
                            
            takip_edilen_nesneler = su_anki_takip.copy()
            
            # SAYIM, ÖLÇÜM VE ÇİZİM
            for nesne_id, veriler in takip_edilen_nesneler.items():
                merkez_x, merkez_y, sayildi_mi, olculdu_mu = veriler
                if (merkez_x, merkez_y) in su_anki_boyutlar:
                    w, h, x, y = su_anki_boyutlar[(merkez_x, merkez_y)]
                    
                    cv2.rectangle(kus_bakisi, (x, y), (x + w, y + h), (0, 255, 0), 2)
                    cv2.putText(kus_bakisi, f"ID: {nesne_id}", (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
                    
                    if config.OLCUM_CIZGISI_Y - 10 < merkez_y < config.OLCUM_CIZGISI_Y + 10:
                        if not olculdu_mu:
                            genislik_mm = w / config.PIXEL_PER_MM
                            yukseklik_mm = h / config.PIXEL_PER_MM
                            print(f"NET ÖLÇÜM -> ID: {nesne_id} | Genişlik: {genislik_mm:.1f} mm, Yükseklik: {yukseklik_mm:.1f} mm")
                            takip_edilen_nesneler[nesne_id] = (merkez_x, merkez_y, sayildi_mi, True)
                            
                    genislik_mm_anlik = w / config.PIXEL_PER_MM
                    yukseklik_mm_anlik = h / config.PIXEL_PER_MM
                    cv2.putText(kus_bakisi, f"W: {genislik_mm_anlik:.1f} H: {yukseklik_mm_anlik:.1f}", (x - 10, y + h + 15), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)

                    if config.SAYIM_CIZGISI_Y - 10 < merkez_y < config.SAYIM_CIZGISI_Y + 10:
                        if not sayildi_mi:
                            toplam_urun_sayisi += 1
                            _, _, _, guncel_olculdu_mu = takip_edilen_nesneler[nesne_id]
                            takip_edilen_nesneler[nesne_id] = (merkez_x, merkez_y, True, guncel_olculdu_mu)
                            try:
                                with open("olcum_raporu.csv", mode="a", newline="", encoding="utf-8") as dosya:
                                    yazici = csv.writer(dosya)
                                    yazici.writerow([toplam_urun_sayisi, round(genislik_mm_anlik, 1), round(yukseklik_mm_anlik, 1)])
                            except Exception as e:
                                print(f"Rapor hatası: {e}")
                                
        cv2.imshow("Orijinal Video", frame)
        cv2.imshow("Maske", maske)
        cv2.imshow("Boyut Olcum Nesnesi", kus_bakisi)
        
        if cv2.waitKey(80) & 0xFF == 27:
            break
            
    cap.release()
    cv2.destroyAllWindows()

# Python dosyamız direkt çalıştırılırsa bu fonksiyonu tetikle
if __name__ == "__main__":
    ana_sistemi_baslat()