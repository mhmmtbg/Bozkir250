# Bozkır 250

Özgün bir 250 cc dual-sport motosiklet konsepti: 504 BOM kalemi, 1.225 parça.

> **Konsept çalışmasıdır, imalat onayı yoktur.** Bu dosyalara göre üretilen bir motosiklete binilmemelidir. Bağımsız mühendislik doğrulaması, prototip testi ve tip onayı gerekir.

## Klasörler

| Klasör | İçerik |
|---|---|
| `viewer/dist` | Çevrimdışı 3B görüntüleyici (tek HTML) ve GLB model |
| `viewer/src` | Parametrik model ve görüntüleyici kaynağı |
| `cad` | Katı model, teknik resim ve analiz üretimi |

## Görüntüleyiciyi derleme

```sh
cd viewer/src
npm install
npm run build
```

Çıktı `dual_sport_250_viewer.html` olarak `viewer/src` içine yazılır.
