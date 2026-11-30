# APOTEK SMART POS — M7.4 Authorization Update Overlay

Paket ini menyiapkan pembaruan lokal untuk gerbang otorisasi M7.4. Paket tidak melakukan deployment, tidak mengakses layanan remote, dan tidak menulis ke spreadsheet produksi.

## Isi
- `tools/apply-m7.4-update.py`: updater lokal.
- Membuat salinan keselamatan `tools/m7-release.py.pre-m7.4`.
- Memperbaiki token encoding `ΓÇö` menjadi em dash UTF-8 pada `tools/m7-release.py`.
- Membuat `tools/m7-authorization-m7.4.py` dari gerbang M7.3 tanpa menimpa skrip atau catatan M7.3.
- Gerbang M7.4 memeriksa endpoint Production pada konfigurasi PWA aktif dan `pwa-config.js` di dalam ZIP PWA.

## Cara menerapkan (Windows CMD)
Ekstrak ZIP ke root repository `apotek-smart-pos`, pertahankan struktur folder, lalu jalankan:

```cmd
python tools\apply-m7.4-update.py
```

Periksa hasil:

```cmd
python -m py_compile tools\m7-release.py tools\m7-authorization-m7.4.py
python tools\validate-production-pwa.py
git diff --check
git status --short
```

Bersihkan cache setelah pemeriksaan:

```cmd
if exist tools\__pycache__ rmdir /s /q tools\__pycache__
```

## Tahap manifest
`m7-release.py prepare` menulis ulang `dist/m7/M7-RELEASE-MANIFEST.json`. Jalankan hanya setelah memeriksa ulang semua argumen dan evidence lokal, serta tanpa `--approval-confirmed`. Pertahankan M6 report, backup evidence v3 M7.2.2, identitas GAS Production dan staging yang berbeda, GAS previous version `434`, serta PWA previous commit `a46a84f14bf996c369e7fdde1d1993e7d77af510`.

Jangan gunakan `m7-authorization.py` lama untuk M7.4.

## Persetujuan dan batasan
Persetujuan M7.3 tidak diwariskan ke M7.4. Jalankan pemeriksaan `check` terlebih dahulu. `authorize` hanya boleh dijalankan setelah operator berwenang menyetujui artefak M7.4 dengan hash yang sudah diverifikasi.

Dry-run JSON bukan pemulihan database aktual. Validasi endpoint tidak membuktikan deployment GAS atau PWA telah dilakukan. Ambil ulang hash setelah packaging terakhir. Jangan commit, push, atau deploy sebelum gerbang M7.4 lolos dan persetujuan operator baru tercatat.
