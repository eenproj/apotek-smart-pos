# ST12-02 — Production Endpoint Configuration & Backend Release Isolation

## Tujuan
Memisahkan endpoint backend aktif dan kandidat, mencegah fallback diam-diam, serta memastikan setiap request aplikasi hanya berjalan setelah identitas release backend cocok.

## Konfigurasi frontend
`github-pages/pwa-config.js` menyediakan `backend.mode`, `backend.active`, `backend.candidate`, dan `backend.requireReleaseVerification`. `mode: "candidate"` memilih URL kandidat tanpa fallback ke URL aktif. URL kandidat sengaja kosong sampai deployment GAS baru dibuat.

## Identitas backend
Backend menyediakan metode publik read-only `pwaGetBackendReleaseInfoV1`, yang masuk allowlist gateway dan mengembalikan release ID, protokol, Script ID, service URL, dan waktu pemeriksaan. Metode ini tidak membaca atau menulis database bisnis. Release ID: `APOTEK_ST12_02_PRODUCTION_2026_12_03`.

## Proteksi request
Bridge memanggil `pwaGetBackendReleaseInfoV1` sebelum request API lain. Jika endpoint tidak tersedia atau release ID tidak cocok, request aplikasi ditolak. Diagnostic `BACKEND_RELEASE_MISMATCH` dicatat. Pemeriksaan dapat dipaksa ulang melalui `ApotekApiBridge.verifyBackendRelease(true)`.

## Prosedur verifikasi
1. Deploy backend baru sebagai versi baru pada Apps Script project produksi; jangan mengubah deployment 435/437.
2. Isi `backend.candidate.url` dengan URL `/exec` deployment baru.
3. Samakan `candidate.expectedReleaseId` dengan konstanta backend.
4. Jalankan `ApotekApiBridge.verifyBackendRelease(true)` pada paket kandidat.
5. Lakukan smoke test read-only sebelum pengujian operasi tulis.
6. Jangan mempublikasikan frontend atau melakukan cutover sebelum ST12-08 lulus.

## Batasan dan rollback
`backend.active.url` mempertahankan endpoint lama sebagai referensi rollback. Script ID mengidentifikasi project, bukan nomor deployment; release ID eksplisit memverifikasi identitas kode. Deployment dalam project GAS yang sama tetap berbagi Script Properties, trigger, dan resource. Endpoint isolation tidak mengisolasi database atau konfigurasi project.
