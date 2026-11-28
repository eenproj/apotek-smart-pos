# APOTEK SMART POS — GitHub Repository Migration Package (M1 & M2)

Paket ini menyusun ulang sumber Stage 8 ke direktori berdasarkan domain/sidebar dan fungsi runtime. **Isi file kode disalin apa adanya**; tidak ada refactor fungsi, perubahan API, perubahan urutan include, atau perubahan perilaku aplikasi pada M1 & M2.

## Status tahap
- **M1 — Repository baseline:** tersedia pada `compat/stage8-flat-baseline/` sebagai salinan Stage 8 dengan susunan datar yang kompatibel dengan build Stage 8.
- **M2 — Domain-based source organization:** tersedia pada `src/` dengan pengelompokan domain/sidebar. Nama file partial dipertahankan.
- **M3 (belum dilakukan):** build manifest/assembler yang membaca `src/` bertingkat dan menghasilkan file datar bernama asli untuk Google Apps Script serta bundle PWA.

## Struktur utama
```text
.
├── src/
│   ├── app-shell/
│   ├── styles/
│   ├── runtime/
│   │   ├── bootstrap/  lifecycle/  module-loader/  monitoring/  head/
│   │   └── legacy-core/
│   ├── shared/
│   └── features/
│       ├── dashboard/ master-data/ procurement/ cashier-sales/
│       ├── inventory-stock/ scanner-printer/ users-access/ tenant-license/
│       ├── reports-audit/ profile-settings/ account-access/
│       ├── system-health/ data-integrity/
├── compat/stage8-flat-baseline/
├── dist/pwa/index.bundle.html
├── docs/stage8-reference/
├── tests/
└── tools/build-static-stage8.py
```

## Build/deploy selama M1 & M2
1. Jangan menjalankan `tools/build-static-stage8.py` dari root repository dengan `src/` sebagai input; script Stage 8 mengharapkan `index.html` dan seluruh partial berada di direktori yang sama.
2. Untuk mereproduksi bundle Stage 8 saat ini, jalankan dari direktori kompatibilitas: `python build-static-stage8.py` dengan working directory `compat/stage8-flat-baseline/` (salinan script bernama `build-static.py` disertakan di sana).
3. File `dist/pwa/index.bundle.html` adalah bundle Stage 8 yang telah ada pada baseline, bukan hasil build baru dari struktur `src/`.
4. Untuk deployment GAS, pertahankan nama partial dan pola `include()` Stage 8. Jangan mengunggah direktori `src/` bertingkat sebagai pengganti partial GAS sebelum M3 menyediakan proses flatten/assembly.

## Batasan yang disengaja
- Tidak ada perubahan kode aplikasi.
- Tidak ada file `Code.gs` yang ditambahkan karena file backend tersebut tidak terdapat di paket Stage 8 sumber yang digunakan untuk migrasi ini.
- `js_global_core.html` tetap di `src/runtime/legacy-core/`; pemecahan lebih lanjut perlu tahap tersendiri dengan analisis dependensi dan regression test.
- `layout_before_*.html` dan `layout_tail.html` dipertahankan sebagai snapshot/fragmen historis, bukan diasumsikan sebagai partial aktif.
- M1 & M2 belum membuat pipeline build nested-source otomatis.

## Verifikasi integritas
`MIGRATION-MANIFEST.json` mencatat sumber asal, tujuan baru, ukuran, dan SHA-256 setiap file kode yang dipindahkan. `MIGRATION-REPORT.txt` merangkum pemeriksaan byte-identical dan hasil reproduksi bundle baseline.
