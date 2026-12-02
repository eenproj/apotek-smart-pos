# **Panduan GitHub — Tahap 11 sebagai Kandidat Baseline Audit Akhir**

Paket **APOTEK SMART POS Modular PWA Tahap 11** sebaiknya diperlakukan sebagai *candidate baseline*, bukan langsung sebagai versi produksi. Tujuannya adalah membekukan hasil refactoring, menyediakan titik pembanding yang dapat ditelusuri, lalu membuktikan bahwa pemisahan modul tidak merusak fungsi aplikasi sebelum deployment produksi diperbarui.

Paket Tahap 11 yang menjadi acuan:

- File: `APOTEK_SMART_POS_MODULAR_PWA.zip`
- SHA-256: `b318d2dc62b73722b71831187f58fdb690fd502f9644fec76ac33da9b90ab963`
- Perubahan Tahap 11: pemisahan modul User Management, Role/Access Control, Tenant Management, dan License Management.
- `Code.gs`, API backend, dan skema Spreadsheet tidak diubah pada Tahap 11.
- Build GitHub Pages berada di `github-pages/`; source Apps Script berada di `gas/`.

Unduh paket Tahap 11⁠

## **1. Penempatan paket di repository GitHub**

Saya menyarankan agar source refactoring dan file yang benar-benar dipublikasikan ke GitHub Pages dipisahkan. Dengan begitu, file Apps Script tidak tercampur dengan file statis yang disajikan ke pengguna.

Struktur repository yang disarankan:

```
APOTEK-SMART-POS/
│
├── source/
│   └── stage-11/
│       ├── gas/
│       │   ├── Code.gs
│       │   ├── index.html
│       │   ├── body_shell.html
│       │   ├── css_global.html
│       │   ├── js_app_core.html
│       │   ├── js_user_management.html
│       │   ├── js_access_control.html
│       │   ├── js_tenant.html
│       │   ├── js_license.html
│       │   └── ...modul lainnya
│       │
│       ├── docs/
│       │   ├── README-REFACTOR-PWA.md
│       │   ├── STAGE11-USER-ROLE-TENANT-LICENSE-MODULE.txt
│       │   └── ...dokumentasi tahap sebelumnya
│       │
│       └── SHA256SUMS.txt
│
├── github-pages/
│   ├── index.html
│   ├── api-bridge.js
│   ├── pwa-config.js
│   ├── pwa-register.js
│   ├── service-worker.js
│   ├── manifest.webmanifest
│   └── icons/
│
└── README.md
```

**Catatan penting mengenai GitHub Pages:** folder `github-pages/` adalah build statis yang sudah dikompilasi. File `gas/index.html` masih menggunakan sintaks Apps Script `include()` sehingga tidak boleh dijadikan halaman GitHub Pages secara langsung.

Ada dua cara publikasi yang aman:

1. Jika GitHub Pages saat ini menggunakan branch `gh-pages`, salin **isi folder&#x20;**`github-pages/` ke root branch tersebut.
2. Jika GitHub Pages menggunakan branch utama dengan folder publikasi tertentu, sesuaikan lokasi publikasinya dengan konfigurasi Pages yang sedang digunakan. Pastikan `index.html`, `api-bridge.js`, `pwa-config.js`, service worker, manifest, dan folder ikon berada pada lokasi yang sesuai dengan URL aplikasi.

Jangan memindahkan folder `gas/` ke root publikasi Pages. Folder tersebut merupakan source untuk Apps Script, bukan build statis.

## **2. Buat branch khusus kandidat audit**

Jangan langsung mengganti branch produksi atau branch yang sedang dipakai GitHub Pages.

Buat branch khusus, misalnya:

`audit/stage-11-baseline`

Jika menggunakan Git lokal:

```
git checkout main
git pull origin main

git checkout -b audit/stage-11-baseline
```

Kemudian ekstrak paket Tahap 11 dan tempatkan isinya pada direktori `source/stage-11/`. Salin isi `github-pages/` ke direktori build yang disepakati repository.

Periksa perubahan sebelum commit:

```
git status
git diff --stat
git diff --check
```

Commit kandidat baseline:

```
git add .
git commit -m "refactor: establish Stage 11 audit baseline"
git push -u origin audit/stage-11-baseline
```

Buat tag setelah commit kandidat sudah diperiksa:

```
git tag -a stage11-audit-baseline-2026-12-02 \
  -m "APOTEK SMART POS Stage 11 audit candidate baseline"

git push origin stage11-audit-baseline-2026-12-02
```

Tag tersebut berfungsi sebagai titik referensi tetap. Jika nanti ditemukan regresi pada Tahap 12 atau tahap perbaikan berikutnya, source Tahap 11 tetap dapat dibandingkan atau dipulihkan.

**Jangan menjadikan tag ini sebagai tanda bahwa aplikasi sudah lulus audit produksi.** Statusnya masih kandidat baseline.

## **3. Pisahkan tiga lingkungan kerja**

**A. Baseline**

Dibekukan

Source dan build Tahap 11 yang sudah disimpan di branch dan tag GitHub. Jangan melakukan perbaikan langsung pada salinan ini.

**B. Staging**

Untuk pengujian

Tempat menguji source Apps Script, build GitHub Pages, login, transaksi, scanner, tenant, lisensi, dan PWA. Perbaikan hasil pengujian dilakukan di branch kerja terpisah.

**C. Production**

Tetap berjalan

Deployment yang sedang digunakan pengguna. Tidak diganti sampai seluruh pemeriksaan regresi dan persetujuan rilis selesai.

Untuk Apps Script, gunakan deployment staging yang terpisah dari deployment produksi. Perlu diperhatikan bahwa deployment 435 dan 437 yang berada dalam satu project Apps Script dapat tetap berbagi Script Properties dan sumber data yang sama. Deployment ID yang berbeda tidak otomatis berarti data dan konfigurasi terisolasi.

Karena itu, jangan melakukan pengujian penghapusan tenant, lisensi, atau perubahan data yang berisiko pada Spreadsheet produksi. Gunakan salinan data atau lingkungan staging yang benar-benar terisolasi.

## **4. Pemeriksaan awal setelah source masuk GitHub**

Lakukan pemeriksaan berikut sebelum mengunggah source ke Apps Script staging.

### **A. Periksa kelengkapan file**

Pastikan empat modul Tahap 11 tersedia:

| File                      | Fungsi                 |
| ------------------------- | ---------------------- |
| `js_user_management.html` | Pengelolaan pengguna   |
| `js_access_control.html`  | Pengaturan akses fitur |
| `js_tenant.html`          | Pengelolaan tenant     |
| `js_license.html`         | Pengelolaan lisensi    |

Periksa juga `gas/index.html`. Urutan include yang diharapkan adalah:

```
<?!= include('js_tenant'); ?>
<?!= include('js_license'); ?>
<?!= include('js_user_management'); ?>
<?!= include('js_access_control'); ?>
<?!= include('js_app_core'); ?>
```

Urutan ini penting karena modul tenant menyediakan helper yang digunakan modul license dan user. Semua modul tetap berupa classic script agar fungsi global dapat dipanggil oleh inline event handler yang sudah ada.

### **B. Periksa konsistensi build GitHub Pages**

Pastikan file `github-pages/index.html`:

- Tidak mengandung `<?!= include(...) ?>`.
- Sudah berisi isi seluruh partial HTML.
- Memuat modul Tahap 11.
- Tetap memuat `api-bridge.js` dan `pwa-config.js` dari lokasi yang benar.
- Memiliki versi service worker:

```
const SW_VERSION='apotek-shell-v5-stage11';
```

Jangan mengubah versi service worker tanpa alasan. Perubahan versi diperlukan ketika build baru harus memicu pembaruan cache pada perangkat pengguna.

### **C. Pemeriksaan otomatis lokal**

Jalankan pemeriksaan berikut dari direktori kerja hasil ekstraksi paket. Pemeriksaan ini membutuhkan Node.js dan Python 3.

```
# Periksa arsip
unzip -t APOTEK_SMART_POS_MODULAR_PWA.zip

# Periksa perubahan whitespace dan konflik patch
git diff --check

# Periksa sintaks file JavaScript hasil ekstraksi
node --check path/to/extracted-script.js
```

Untuk pemeriksaan source yang lebih lengkap, gunakan skrip audit yang mengekstrak blok JavaScript dari file HTML, lalu menjalankan `node --check` pada setiap blok. Jangan hanya memeriksa `index.html`, sebab source Apps Script terdiri dari beberapa partial.

Tahap 11 sebelumnya telah melewati pemeriksaan statis berikut: syntax JavaScript, kesetaraan jumlah deklarasi fungsi dan variabel top-level terhadap baseline Tahap 10, keunikan fungsi yang dipindahkan, urutan include, ekspansi build Pages, hash backend `Code.gs`, dan integritas ZIP. Pemeriksaan tersebut merupakan hasil pemeriksaan source, bukan bukti bahwa seluruh workflow sudah berhasil ketika dijalankan di browser atau Apps Script.

## **5. Unggah ke lingkungan Apps Script staging**

Lakukan penggantian file pada project staging, bukan project produksi.

1. Buat atau siapkan project Apps Script staging.
2. Pertahankan konfigurasi staging dan koneksi data yang terisolasi dari produksi.
3. Unggah `gas/Code.gs`.
4. Buat atau perbarui seluruh file HTML dari folder `gas/`, termasuk empat modul Tahap 11.
5. Pastikan nama file di Apps Script tidak memakai ekstensi `.html`.
6. Periksa `doGet()` dan fungsi `include()` pada `Code.gs`.
7. Buat deployment web app staging versi baru.
8. Buka URL staging dalam jendela browser baru dan lakukan pengujian dari login awal.

Karena backend `Code.gs` Tahap 11 tidak berubah dari baseline sebelumnya, jangan melakukan perubahan backend hanya untuk mengikuti proses modularisasi. Jika ditemukan masalah backend, catat sebagai temuan audit tersendiri dan jangan langsung mencampurkannya dengan perubahan pemisahan modul.

## **6. Pemeriksaan regresi fungsional**

Lakukan pengujian berdasarkan kelompok fitur. Gunakan akun dan data staging, bukan data produksi.

### **A. Login, sesi, dan hak akses**

- Login Admin berhasil.
- Login Kasir berhasil.
- Login Gudang berhasil.
- Login menggunakan email yang terdaftar pada tenant yang benar.
- Session persistence tetap berfungsi sesuai kebijakan masa sesi.
- Menu yang tidak diizinkan tidak tampil pada role terkait.
- Akses API tetap ditolak oleh backend apabila pengguna tidak memiliki otorisasi, meskipun UI dimanipulasi.

### **B. User Management**

- Daftar pengguna tampil.
- Pencarian pengguna berfungsi.
- Pagination server-side berfungsi saat berpindah halaman.
- Tambah pengguna berhasil.
- Edit pengguna berhasil.
- Nonaktifkan pengguna berhasil.
- Hapus permanen hanya tersedia sesuai kewenangan.
- Panel delegated license menampilkan hubungan lisensi dengan benar.
- Tidak terjadi duplikasi aksi saat tombol ditekan berulang.

### **C. Role & Permission**

- Perubahan akses fitur dapat disimpan.
- Reset hak akses default berfungsi.
- Hak akses Kasir, Pembelian, dan Gudang sesuai konfigurasi.
- Perubahan akses berlaku setelah login ulang atau mekanisme refresh hak akses yang berlaku.
- Backend tetap melakukan validasi izin pada setiap operasi yang membutuhkan otorisasi.

### **D. Tenant Management**

- Daftar tenant tampil.
- Detail tenant dapat dibuka dan ditutup.
- Pembuatan tenant berhasil.
- Salin kredensial tenant berfungsi.
- Aktivasi dan nonaktifkan tenant berhasil.
- Tenant `DEFAULT` tidak dapat dihapus.
- Penghapusan hanya diuji pada tenant staging yang aman.
- Email unik dan relasi tenant tidak rusak.

### **E. License Management**

- Daftar lisensi tampil.
- Pembuatan lisensi berhasil.
- Perpanjangan lisensi berhasil.
- Aktivasi dan nonaktifkan lisensi berhasil.
- Penghapusan lisensi master dan delegated sesuai aturan.
- `ParentLicenseID` dan `OwnerAdminEmail` tetap benar.
- `LicenseType`, `StartDate`, `DurationDays`, `ExpiryDate`, dan `Status` konsisten.
- Email yang sudah terdaftar tidak dapat digunakan secara tidak semestinya pada tenant lain.

### **F. Password reset**

- Permintaan reset password berhasil.
- Link token mengarah ke halaman yang benar.
- Token kedaluwarsa ditolak.
- Token yang sudah digunakan tidak dapat digunakan kembali.
- Password baru dapat digunakan untuk login.

### **G. Regresi modul aplikasi lainnya**

Modularisasi Tahap 11 tidak seharusnya mengubah workflow berikut. Namun, semuanya tetap harus diuji karena modul baru dimuat sebelum core aplikasi.

| Area             | Pemeriksaan minimum                       |
| ---------------- | ----------------------------------------- |
| Dashboard        | KPI, grafik, dan notifikasi               |
| Master Produk    | Cari, tambah, edit, barcode               |
| Pembelian        | Buat transaksi dan penerimaan barang      |
| Kasir            | Scan, cart, validasi stok/harga, checkout |
| Penjualan        | Daftar, detail, cetak struk               |
| Retur            | Retur pembelian dan penjualan             |
| Persediaan       | Batch, FEFO, lokasi rak, stok opname      |
| Laporan          | Preview, filter, ekspor                   |
| Backup & Restore | Backup, validasi, dan pemulihan staging   |
| System Health    | Diagnosis, status, dan hasil pemeriksaan  |
| Audit            | Catatan aktivitas dan perubahan data      |

Perhatikan khususnya fungsi global yang dipakai lintas menu, DOM ID, inline handler, dan urutan pemuatan script. Keberhasilan membuka halaman saja belum cukup untuk menyatakan regresi aman.

## **7. Pemeriksaan regresi GitHub Pages dan Hybrid PWA**

Setelah build statis Tahap 11 dipublikasikan ke URL staging, periksa juga perilaku PWA. Jangan menguji build staging dengan cache produksi yang masih aktif.

### **A. PWA dan cache**

- Halaman dapat dibuka melalui HTTPS.
- Manifest terbaca dan ikon tampil.
- Service worker berhasil ter-install dan aktif.
- Service worker mengontrol halaman aplikasi.
- Cache Storage berisi shell aplikasi dan aset yang diperlukan.
- Setelah versi build diperbarui, perangkat mendapatkan versi terbaru.
- Mode offline masih dapat menampilkan app shell.
- Operasi yang membutuhkan server tetap memberikan status offline yang benar.

### **B. API Bridge dan barcode scanner**

- `window.ApotekApiBridge` terinisialisasi dengan status `READY`.
- Login melalui bridge berhasil.
- Request dan response memiliki korelasi yang benar.
- Tidak terjadi timeout palsu ketika server memberikan respons terlambat.
- ACK diterima dan request lifecycle berakhir dengan status yang benar.
- Tidak ada transaksi keranjang yang terduplikasi.
- Scanner kamera desktop dapat digunakan.
- Scanner kamera Android dan iOS diuji secara terpisah.
- USB/Bluetooth scanner tetap berfungsi.
- Pemindaian barcode menghasilkan produk yang benar.
- Produk dari cache lokal tetap ditandai belum diverifikasi server.
- Harga dan stok direkonsiliasi sebelum transaksi diselesaikan.
- Offline queue tidak kehilangan transaksi yang memang sudah masuk antrean.

Untuk pengujian scanner, gunakan beberapa barcode dengan kondisi berbeda: tegak, miring, agak jauh, dan pencahayaan berbeda. Uji juga skenario membuka, menutup, dan membuka kembali scanner agar masalah lifecycle kamera tidak terlewat.

### **C. Uji transaksi dan integritas data**

Lakukan transaksi simulasi dengan data staging:

1. Pembelian produk dengan batch dan tanggal kedaluwarsa.
2. Penjualan produk dengan pemilihan batch FEFO.
3. Retur penjualan.
4. Retur pembelian.
5. Stok opname.
6. Transaksi ketika jaringan terputus.
7. Pemulihan koneksi dan sinkronisasi antrean.
8. Pemeriksaan kartu stok dan saldo batch setelah transaksi.

Pastikan satu transaksi tidak diposting dua kali, stok tidak menjadi negatif tanpa mekanisme yang memang mengizinkan, dan perubahan batch tercermin pada kartu stok.

## **8. Kriteria kelulusan sebelum deployment produksi**

Gunakan kriteria berikut sebagai gerbang rilis.

| Area         | Kriteria lulus                                                    |
| ------------ | ----------------------------------------------------------------- |
| Source       | Tidak ada syntax error atau deklarasi ganda yang tidak diharapkan |
| Modularisasi | Seluruh fungsi dan dependensi penting tetap tersedia              |
| Apps Script  | `doGet()`, `include()`, dan seluruh partial berhasil dimuat       |
| Login        | Seluruh role dapat login sesuai ketentuan                         |
| Permission   | UI dan backend sama-sama menegakkan otorisasi                     |
| Tenant       | Tidak ada kebocoran atau perubahan lintas tenant                  |
| License      | Relasi dan status lisensi benar                                   |
| Transaksi    | Pembelian, penjualan, retur, dan stok konsisten                   |
| Scanner      | Desktop dan smartphone lulus pengujian perangkat                  |
| PWA          | Manifest, service worker, cache, dan offline shell berfungsi      |
| Data         | Tidak ada kehilangan atau duplikasi transaksi                     |
| Audit        | Tidak ada temuan kritis atau tinggi yang belum ditangani          |

Saya menyarankan klasifikasi hasil:

- **PASS:** pengujian berhasil dan bukti tersedia.
- **WARNING:** ada keterbatasan atau masalah nonkritis yang sudah diketahui dan diterima.
- **FAIL:** ada masalah yang dapat merusak data, keamanan, transaksi, login, atau fungsi utama.

Jangan menyatakan siap produksi apabila masih terdapat FAIL pada autentikasi, otorisasi, isolasi tenant, transaksi, atau integritas stok.

## **9. Prosedur mengganti deployment produksi**

Setelah seluruh pengujian staging lulus, lakukan pergantian secara terkendali.

1. **Bekukan kandidat rilis**

   Pastikan branch kandidat tidak menerima perubahan baru. Simpan commit ID, tag, SHA-256, dan hasil pemeriksaan.
2. **Buat backup produksi**

   Backup Spreadsheet, konfigurasi penting, Script Properties, serta catat versi deployment aktif. Verifikasi bahwa backup dapat dibaca.
3. **Siapkan versi Apps Script baru**

   Unggah source yang sudah lulus uji ke project produksi. Buat versi baru dan lakukan deployment terkontrol. Jangan menghapus deployment lama.
4. **Publikasikan build GitHub Pages**

   Publikasikan isi `github-pages/` dari kandidat yang sama. Pastikan `index.html`, `api-bridge.js`, `pwa-config.js`, manifest, dan service worker berasal dari satu kandidat rilis.
5. **Lakukan smoke test produksi**

   Uji login, pemuatan dashboard, pembacaan produk, scanner, transaksi simulasi yang aman, dan akses role. Hindari transaksi uji yang mengubah data bisnis nyata.
6. **Pantau setelah pergantian**

   Periksa console browser, Apps Script execution log, bridge diagnostics, kegagalan request, dan perubahan data.
7. **Pertahankan jalur rollback**

   Jika ditemukan kegagalan kritis, kembalikan deployment Apps Script ke versi sebelumnya dan pulihkan build GitHub Pages sebelumnya. Periksa juga cache PWA agar pengguna tidak terus menggunakan shell versi yang bermasalah.

Khusus deployment Apps Script, membarui deployment yang sudah ada ke versi baru berbeda dengan membuat deployment baru. Catat deployment ID dan version number yang digunakan. Mengembalikan deployment ke versi sebelumnya juga harus dilakukan secara eksplisit; jangan menganggap perubahan GitHub otomatis mengembalikan versi backend.

## **10. Formulir hasil pengujian regresi**

Gunakan catatan berikut untuk setiap kelompok pengujian. Formulir ini dapat disalin ke GitHub Issue atau dokumen audit.

| Informasi           | Isi                                     |
| ------------------- | --------------------------------------- |
| Baseline            | Stage 11                                |
| Commit ID           | Isi commit GitHub                       |
| Tag                 | `stage11-audit-baseline-2026-12-02`     |
| Environment         | Staging / Production                    |
| Browser & perangkat | Isi hasil pengujian                     |
| Modul yang diuji    | Nama modul                              |
| Hasil               | PASS / WARNING / FAIL                   |
| Bukti               | Screenshot, log, atau ID transaksi      |
| Temuan              | Uraian masalah                          |
| Tindakan            | Perbaikan atau alasan penerimaan risiko |
| Penguji & tanggal   | Isi hasil pengujian                     |

## **11. Rekomendasi alur akhir**

**Tahap 11 — Candidate Baseline**

Source dan build dibekukan di GitHub

**Final Refactoring Audit**

Arsitektur, dependensi, source/build parity, keamanan

**Staging Regression Test**

Apps Script, PWA, scanner, tenant, lisensi, transaksi

**Production Readiness Approval**

Semua kriteria kritis lulus dan bukti tersedia

**Production Deployment**

Pergantian terkontrol dengan rollback siap

**Rekomendasi saya:** jangan langsung melanjutkan pemisahan modul baru sebelum audit akhir. Gunakan Tahap 11 sebagai titik pembanding tetap. Tahap berikutnya sebaiknya **Tahap 12 — Final Refactoring Audit & Production Readiness Review**, dengan hasil akhir berupa daftar temuan berdasarkan tingkat risiko, bukti pemeriksaan, dan keputusan Go/No-Go untuk deployment produksi.

Dengan urutan ini, jika ditemukan masalah setelah Tahap 11, kita dapat membedakan apakah masalah berasal dari refactoring, konfigurasi deployment, cache PWA, atau perilaku backend—tanpa kehilangan baseline yang sudah dibekukan.&#x20;