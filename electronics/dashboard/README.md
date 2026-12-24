# Gösterge paneli

4,3 inç 480×272 ekran, ESP32-S3-WROOM-1-N8R2, 4 katman 126×76 mm kart. Konsept tasarımdır; EMC, ISO 16750 titreşim/ısı ve yük boşalması (load dump) testleri yapılmadı.

| Yol | İçerik |
|---|---|
| `pcb/design.py` | Devrenin tek kaynağı: parçalar, netler, yerleşim |
| `pcb/bozkir250_dash.kicad_*` | KiCad 7 şema ve kart |
| `pcb/gerber`, `yerlesim.csv`, `kart_bom.csv` | Üretim dosyaları |
| `firmware/core` | Donanımdan bağımsız gösterge mantığı ve çizimi (C11) |
| `firmware/main` | ESP32-S3 donanım katmanı (ESP-IDF v5.3) |
| `firmware/sim` | PC testleri ve 3B görüntüleyicide çalışan WASM sürümü |
| `firmware/bin` | Derlenmiş tam imaj (adres 0x0) |

## Derleme ve yükleme

```sh
cd firmware
idf.py build
idf.py -p PORT flash        # ya da: esptool.py write_flash 0x0 bin/bozkir250_dash_full.bin
gcc -std=c11 core/dash.c sim/test.c -lm -o test && ./test
```

İlk yüklemede BOOT (SW1) basılı tutulup RESET (SW2) yapılır. USB, J3 üzerindendir.

## J1 araç konnektörü (Molex 43045-1600)

| Uç | Sinyal | Uç | Sinyal |
|---|---|---|---|
| 1 | Sürekli +12 V | 2 | Şase |
| 3 | Kontak +12 V | 4 | Şase |
| 5 | CAN H | 6 | CAN L |
| 7 | Sol sinyal (+12 V) | 8 | Sağ sinyal (+12 V) |
| 9 | Uzun far (+12 V) | 10 | Boş vites (şase) |
| 11 | Yağ basıncı (şase) | 12 | Yan ayak (şase = açık) |
| 13 | Düğme A (şase) | 14 | Düğme B (şase) |
| 15 | Yakıt şamandırası 0–90 Ω | 16 | Ön teker hızı (açık kollektör, 6 darbe/tur) |

## CAN, 500 kbit/s, 11 bit

| ID | Yön | Periyot | Baytlar |
|---|---|---|---|
| 0x100 | ECU → gösterge | 10 ms | 0–1 devir ×0,25 (LE), 2 gaz %, 3 motor °C+40, 4 vites (0 bilinmiyor), 5 bayraklar (bit0 arıza lambası) |
| 0x101 | ECU → gösterge | 1 s | 2 dış sıcaklık (int8) |
| 0x102 | ECU → gösterge | olay | 0 saat, 1 dakika |
| 0x200 | gösterge → ECU | 100 ms | 0–1 hız ×100 (LE), 2 yakıt %×2, 3 girişler, 4 uyarılar, 5 akü ×10 |

## Düğmeler

- **A kısa:** Toplam, Yol A, Yol B, Çalışma saati. **A uzun:** görünen yol sayacını sıfırlar.
- **B kısa:** Parlaklık (otomatik, 1, 2, 3). **B uzun (dururken):** Tema (otomatik, gündüz, gece).

## Tasarım kontrolü

KiCad DRC: bağlanmamış uç 0, açıklık hatası 0. Kalan uyarılar serigrafi ve kütüphane bağlantısı uyarılarıdır. Şema ile net listesi birebir eşleşir. ERC bu KiCad sürümünde komut satırından çalışmadığı için yapılmadı.
