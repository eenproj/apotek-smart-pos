# ST12-01 — Repair Plan Version Metadata API

## Tujuan
Memperbaiki alur `rollbackIntegrityRepairPlanUI_()` yang meminta metadata versi Repair Plan melalui `getIntegrityRepairPlanVersion`, sementara endpoint tersebut sebelumnya belum tersedia di backend dan API Gateway allowlist.

## Perubahan

1. Menambahkan `getIntegrityRepairPlanVersion(token, tenantCode, planId)` pada `gas/Code.gs`.
2. Otorisasi menggunakan `integrityOwnerContext_()` sehingga hanya Admin Pemilik Skrip yang dapat meminta metadata, dan tenant harus terdaftar/aktif.
3. Memvalidasi format Plan ID (16 karakter heksadesimal), keberadaan plan, identitas plan, dan tenant.
4. Memvalidasi integritas checksum tersimpan dengan `integrityRepairAssertVersion_()` sebelum metadata dikirim.
5. Mengembalikan metadata minimum saja: ID, tenant, status, version, checksum, jumlah perubahan, timestamp, expiry, dan `canRollback`. Detail perubahan per sel serta bukti tidak dikirim ke browser.
6. Menambahkan nama endpoint ke `APOTEK_PWA_GATEWAY_ALLOWLIST_`.
7. Memperketat UI agar hanya melanjutkan rollback bila status `APPLIED`, `canRollback === true`, dan metadata version/checksum tersedia. Backend `rollbackIntegrityRepairPlan()` tetap menjadi otoritas final dan tetap memvalidasi versi, checksum, tenant, status, dan konflik nilai target.
8. Membangun ulang `github-pages/index.html` dari partial GAS dan menaikkan cache service worker menjadi `apotek-shell-v6-stage12-st12-01` agar perubahan UI tidak tertahan oleh cache Tahap 11.

## Perilaku keamanan
- Endpoint tidak mengembalikan `changes`, `before`, `after`, atau `evidence`.
- Tenant mismatch ditolak sebelum metadata diberikan.
- Checksum rusak atau plan tidak memiliki metadata versioning ditolak.
- `canRollback` bernilai true hanya untuk status `APPLIED`.
- Kedaluwarsa disajikan sebagai informasi; tidak otomatis memblokir rollback plan yang sudah `APPLIED`, karena TTL awal adalah masa hidup plan pending dan fungsi rollback yang ada tidak menerapkan TTL sebagai syarat.
- Pemeriksaan metadata dan rollback adalah dua request terpisah. Backend rollback tetap memeriksa expected version/checksum di bawah ScriptLock; perubahan/race setelah metadata dibaca akan ditolak.

## Pemeriksaan statis
- Syntax check `Code.gs` dengan Node.js.
- Syntax check seluruh script dalam partial HTML dan build statis.
- Pastikan fungsi backend dan allowlist masing-masing tepat satu.
- Pastikan UI memeriksa status/canRollback/version/checksum sebelum memanggil rollback.
- Pastikan build statis tidak memiliki directive `include()` yang belum diekspansi.
- Pastikan service worker precache asset tersedia.

## Pengujian staging wajib
1. Admin Pemilik Skrip + tenant benar + plan `APPLIED`: metadata dikembalikan dan rollback dapat diteruskan.
2. Role bukan Admin Pemilik Skrip: ditolak.
3. Tenant berbeda: ditolak tanpa membocorkan metadata plan.
4. Plan ID tidak valid / tidak ditemukan: ditolak.
5. JSON plan rusak atau checksum tidak cocok: ditolak.
6. Status `PENDING`, `EXECUTING`, `ROLLING_BACK`, `ROLLED_BACK`, atau `FAILED`: UI tidak meneruskan rollback.
7. Plan berubah setelah metadata diambil: backend rollback menolak expected version/checksum yang sudah usang.
8. Nilai target berubah setelah repair: backend rollback menolak konflik dan tidak menimpa perubahan baru.
9. Plan APPLIED melewati TTL awal: metadata tetap menjelaskan expiry; rollback eligibility mengikuti status APPLIED dan pemeriksaan konflik backend.

## Batasan hasil
Perubahan ini telah disiapkan pada source dan build. Pemeriksaan statis tidak membuktikan otorisasi runtime, Apps Script Properties, ScriptLock, backup Drive, atau pemulihan Spreadsheet. ST12-01 belum boleh dinyatakan lulus produksi sebelum seluruh skenario staging di atas berhasil.
