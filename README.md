# APOTEK SMART POS — GitHub Repository Migration M3

## M3 — Build Manifest & Source Assembler

M3 menjadikan `src/` sebagai sumber frontend utama dan menambahkan assembler berbasis manifest. File HTML disalin ke direktori datar dengan nama partial Stage 8 yang asli untuk kompatibilitas Google Apps Script, lalu `index.html` dirakit menjadi satu bundle PWA.

**Isi kode aplikasi tidak diubah oleh assembler.** Perubahan M3 hanya menambahkan manifest/build tooling dan memperbarui dokumentasi. Source HTML di `src/` tetap menjadi lokasi pengembangan.

## Struktur keluaran

```text
src/                              # sumber utama, dikelompokkan berdasarkan domain
BUILD-MANIFEST.json               # pemetaan source path -> nama output Stage 8
MIGRATION-MANIFEST.json           # rekam baseline SHA-256 M1/M2
 tools/
   build.py                       # assembler utama M3
   build-static-stage8.py         # alias kompatibilitas ke build.py
 dist/
   gas/                           # HTML partial datar untuk GAS (33 file)
   pwa/index.bundle.html           # bundle statis PWA
 compat/stage8-flat-baseline/     # baseline Stage 8 yang tidak diubah
 tests/                           # smoke tests Stage 7/8 dan test M3
```

`dist/gas/` hanya berisi frontend HTML. Paket Stage 8 sumber yang digunakan untuk M1/M2 tidak menyertakan `Code.gs`; karena itu folder ini bukan proyek GAS lengkap yang siap deploy sendirian. Backend GAS harus dipertahankan/ditambahkan dari repository aplikasi aktif.

## Cara menjalankan build

Jalankan dari root repository (direktori yang memiliki `BUILD-MANIFEST.json`):

```bash
python tools/build.py
```

Windows CMD juga menggunakan perintah yang sama:

```cmd
python tools\build.py
```

Tidak perlu berpindah ke `compat/stage8-flat-baseline/`. Assembler membaca `src/` secara langsung.

### Verifikasi kesamaan baseline Stage 8

Untuk memastikan semua 33 file masih identik dengan checksum awal M1/M2 dan bundle PWA sama byte-per-byte dengan bundle Stage 8:

```bash
python tools/build.py --verify-baseline
```

Gunakan `--verify-baseline` saat memeriksa paket migrasi awal. Setelah Anda mulai mengubah kode fitur di `src/`, verifikasi baseline memang akan gagal pada file yang berubah. Untuk build pengembangan normal, jalankan tanpa flag.

## Hasil build

- `dist/gas/index.html` dan seluruh partial HTML datar: siap menjadi bahan frontend untuk proses deployment GAS yang mempertahankan `include()`.
- `dist/pwa/index.bundle.html`: HTML tunggal hasil ekspansi include dari `src/app-shell/index.html`.

Assembler tidak mengubah `src/`, tidak memodifikasi `compat/stage8-flat-baseline/`, dan tidak menghapus file lain di `dist/gas/`. Ia hanya menghapus file HTML lama yang sebelumnya tercatat sebagai output assembler tetapi sudah tidak ada di manifest.

## Menguji hasil

Dari root repository:

```bash
python tests/m3-build-smoke.py
```

Test ini menjalankan assembler dengan verifikasi baseline, memeriksa semua partial hasil flatten identik dengan sumbernya, memeriksa bundle PWA identik dengan baseline Stage 8, lalu menjalankan dua smoke test Node Stage 7/8 jika Node.js tersedia.

## Memperbarui atau menambah modul di masa mendatang

1. Edit file sumber di `src/` saja.
2. Jika menambah partial baru, tambahkan entri `source` dan `output` pada `BUILD-MANIFEST.json`. `output` harus basename `.html` unik, tanpa direktori.
3. Pastikan pemanggilan `include('nama_partial')` memakai nama yang sama dengan basename output tanpa `.html`.
4. Jalankan `python tools/build.py`.
5. Periksa `dist/gas/` dan `dist/pwa/index.bundle.html`, jalankan test, lalu commit hasil build bila repository menyimpan artefak `dist/`.
6. Jangan edit langsung `dist/` atau `compat/`; perubahan akan tertimpa/tidak menjadi sumber utama.

## Aturan keamanan assembler

- Menolak path sumber di luar repository dan output yang bukan nama file datar.
- Menolak source/output duplikat, file sumber hilang, include tidak terpetakan, dan include rekursif.
- Memvalidasi seluruh graph include sebelum menulis keluaran.
- Menulis file melalui temporary file lalu atomic replace.
- Menghapus hanya file HTML yang tercatat di marker build sebelumnya dan sudah tidak ada di manifest.

## Batas pengujian

Build dan smoke tests memvalidasi pemetaan, integritas file, resolusi include, dan kompatibilitas bundle. Ini bukan pengujian deployment Google Apps Script, PWA hosting, kamera fisik, API server, stok, atau transaksi end-to-end.
