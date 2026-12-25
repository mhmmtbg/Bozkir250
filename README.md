# Bozkır 250

250 cc çift amaçlı (dual-sport) motosiklet için özgün konsept tasarım: 543 kalem parça listesi, 3B görüntüleyici, CAD modelleri, teknik resimler, dayanım hesapları, gösterge paneli elektroniği ve üretim, montaj, çalıştırma belgeleri.

> **Konsept tasarımdır.** Hiçbir parça üretilmedi ve test edilmedi. Dayanım, tolerans ve yol uygunluğu bağımsız bir mühendis tarafından onaylanmadan imalat ve sürüş için kullanılamaz.

## İçerik

| Klasör | İçerik |
|---|---|
| `viewer/dist/` | `dual_sport_250_viewer.html` (çevrimdışı tek dosya) ve GLB model |
| `viewer/src/` | Parametrik model ve görüntüleyici kaynağı |
| `cad/resimler/` | 253 imalat parçasının A3 teknik resimleri (sistem başına PDF) |
| `cad/dxf/` | Aynı resimler DXF olarak |
| `cad/*.py`, `cad/export.mjs` | Katı model, çakışma, resim, analiz üretim hattı |
| `docs/01_Uretim_Plani.pdf` | Operasyon sıraları, geçmeler, kalite planı, tedarik listesi, açık konular |
| `docs/02_Montaj_Talimati.pdf` | Alt grup alt grup montaj, torklar, patlatılmış görünümler |
| `docs/03_Motor_Kalite_Kontrol_ve_Calistirma.pdf` | Ölçüm kartları, ilk marş, rodaj, durdurma sınırları |
| `docs/04_Dayanim_Analizi.pdf` | Sonlu eleman ve motor hesapları, hesaplanmayan parçalar |
| `electronics/dashboard/` | Gösterge paneli: KiCad şema ve kart, gerber, ESP32-S3 yazılımı |

STEP dosyaları `cad/step/` klasöründedir (543 parça ve 10 sistem montajı, sistem başına zip). Aynı parçalar, resimler ve belgeler [Google Drive klasöründe](https://drive.google.com/drive/folders/1vZJPj0D5dtmAZqPgt76Y9bb5xtO9PsXh) de vardır.

## Yeniden üretme

```sh
cd viewer/src && npm install && node build.mjs && node pack.mjs   # görüntüleyici
cd ../../cad && node export.mjs && python3 01_solids.py && sh hepsi.sh   # katı model ve resimler
python3 07_analiz.py fea an sasi && python3 04_export.py          # analiz, STEP ve paketler
```

Gerekenler: Node 22, Python 3.13, cadquery-ocp, manifold3d, trimesh, gmsh, CalculiX (`ccx`), reportlab, ezdxf, pypdf.

Koordinatlar: x ileri, y yukarı, z sağ. Birim mm.

## Bilinen açıklar

Karter, silindir ve kapak dökümlerinin dayanımı hesaplanmadı. Vites kavrama dişleri ve aks sıkma cıvataları ayrıntılı modellenmedi. Yorulma, soğutma ve yağlama akışı ile elektronik kart donanım üzerinde doğrulanmadı. Tam liste üretim planının 9. bölümündedir.
