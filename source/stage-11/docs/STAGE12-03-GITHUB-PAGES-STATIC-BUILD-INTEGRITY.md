# ST12-03 — GitHub Pages Static Build Integrity

## Tujuan
Memastikan artefak `github-pages/` merupakan HTML/CSS/JavaScript statis yang dapat disajikan GitHub Pages dan tidak menyisakan ekspresi template server Google Apps Script.

## Perubahan
- Menghapus atribut `data-reset-token` yang berisi ekspresi `<?= ... ?>` dari `github-pages/index.html`.
- Alur reset password pada static build tetap membaca `resetToken` dari query string melalui `URLSearchParams`; token tetap divalidasi backend melalui `validatePasswordResetToken`.
- Template `gas/index.html` tidak diubah karena ekspresi `<?= passwordResetToken || '' ?>` memang diperlukan oleh HtmlService.
- Service worker dinaikkan menjadi `apotek-shell-v8-stage12-st12-03` agar browser mengambil shell baru setelah cutover.
- Ditambahkan `tools/validate-github-pages-build.js` untuk memeriksa template marker, aset lokal, manifest, dan daftar aset service worker.

## Validasi lokal
Jalankan dari root repository: `node tools/validate-github-pages-build.js`.
Validator ini memeriksa keberadaan aset yang direferensikan dan sintaks manifest JSON; ini bukan pengganti pengujian browser atau pengujian jaringan GitHub Pages.

## Batasan keamanan
Reset token tidak ditanam ke HTML statis. Tautan reset tetap membawa token melalui query string sesuai alur email yang sudah ada. Backend tetap menjadi otoritas validasi token, masa berlaku, dan penggunaan satu kali. Jangan mencatat token query string ke log analitik atau diagnostic.

## Batasan rilis
Paket ini belum boleh dipublikasikan ke `https://eenproj.github.io` sampai ST12-08 (backend candidate verification) lulus. Jangan mengubah endpoint aktif produksi selama pekerjaan ST12-03.
