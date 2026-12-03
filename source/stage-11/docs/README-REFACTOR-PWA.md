# APOTEK SMART POS — Modular Refactor & PWA

## Source and preservation strategy
The refactor uses `app(20261127-065832).html` and `Code(20261127-042137).gs`. All 105 style blocks are extracted intact into `css_global.html`. The original body markup is retained in `body_shell.html`; the APOTEK_PWA_MODE bootstrap remains in the head immediately before pwa-config.js/api-bridge.js. The 6 inline scripts are preserved in source order and separated into config, app core, password reset, System Health/Integrity and interaction modules. The large application core remains one file in this first safe pass because many global functions, inline onclick handlers, dynamically generated views and shared state are tightly coupled. Splitting those functions automatically by tab would risk breaking global references.

## Apps Script files
Upload every `.html` file in `gas/` as an Apps Script HTML file (without `.html` in the Apps Script file name), and replace `Code.gs` with `gas/Code.gs`. `doGet()` now loads `index`; `include(filename)` returns HTML partial contents.

The template syntax is used in `gas/index.html`, e.g. `<?!= include('css_global'); ?>`. `body_shell` is markup; `js_*` partials contain their own script tags.

## GitHub Pages / static PWA
GitHub Pages does not execute Apps Script template tags. Therefore `github-pages/index.html` is a compiled static build with all includes expanded. Publish the CONTENTS of `github-pages/` to the GitHub Pages app root. Keep `pwa-config.js` and `api-bridge.js` in that same root.

## Cache strategy
`service-worker.js` uses Cache First for same-origin static assets and navigation fallback to the cached `index.html`. Cross-origin requests and non-GET requests (including Apps Script API writes) are not cached/intercepted. Offline mode can display the app shell; server-dependent operations still require connectivity unless the existing offline queue explicitly supports them.

## Important architecture note
The project currently has two execution environments: Apps Script HtmlService and GitHub Pages PWA. Apps Script include partials are only evaluated by HtmlService. Do not upload the uncompiled `gas/index.html` to GitHub Pages. Publish the compiled `github-pages/index.html` instead.

## Chrome DevTools Lighthouse test
1. Deploy `github-pages/` to HTTPS GitHub Pages.
2. Open the deployed app in Chrome; DevTools → Application → Manifest: verify name, icons, start URL and installability.
3. Application → Service Workers: verify `service-worker.js` is activated and controls the page.
4. Application → Cache Storage: verify `apotek-shell-v1-shell` contains `index.html`, manifest and PWA assets.
5. DevTools → Network: enable Offline and reload. The app shell should load. Verify server-backed login/data calls are shown as unavailable; do not interpret offline shell loading as offline backend availability.
6. Lighthouse → mode Navigation, category Progressive Web App (if available) and Performance/Best Practices; run audit. Fix HTTPS, manifest, icons, service-worker and console errors.
7. Test install via Chrome address-bar install icon / menu → Install app.

## Safe second-stage menu refactor
The current app uses dynamic rendering via a large shared JS core. Split menu logic incrementally by extracting one feature family at a time only after dependency mapping (functions, globals, DOM IDs, event handlers). Recommended order: Dashboard, Master Produk, Supplier, Pembelian, Kasir, Persediaan/Opname, Laporan, System Health/Integrity, Access/Tenant/Licensing. Keep the core's shared helpers/state in `js_app_core.html` until each feature module is dependency-clean.


## Stage 2 — Dashboard Modularization

Dashboard behavior has been extracted from `js_app_core.html` into `gas/js_dashboard.html` (and expanded into the static GitHub Pages build). The module contains the Dashboard renderer, KPI metric cards and weekly trend calculation, chart mode/navigation state, chart data loading/rendering, SVG chart tooltip behavior, and stock-filter navigation. It is loaded immediately before `js_app_core.html` so `renderDashboard` is defined before the core router can call it.

The generic `metric()` helper remains in the shared core. Dashboard notification table rendering/loading remains in the shared notification subsystem because it is also coupled to the app-wide notification flow. All existing dashboard DOM IDs, inline `onclick` names, API method names (`getDashboardChart`), and shared global names are preserved. Dashboard CSS remains in `css_global.html` in this stage: its rules are interleaved with global theme overrides and responsive rules, so extracting only matching selectors could change cascade order.

Dashboard module dependencies: shared globals/helpers `DATA`, `TOKEN`, `$`, `call`, `money`, `esc`, `loadNotifications`, `page`, `INVENTORY_SEARCH`, `INVENTORY_LOW_STOCK_ONLY`, `INVENTORY_STATUS_FILTER`, and `INVENTORY_EXPIRY_FILTER`. The module deliberately remains a classic script (not ES module) to preserve global function visibility for inline event handlers.


## Stage 3 — Master Produk Modularization

Modul `gas/js_product.html` memuat state dan fungsi UI Master Produk: pencarian, filter,
pagination server-side, tabel virtual, ekspor, template Excel, impor, form tambah/edit,
dan penyimpanan. `index.html` memuat modul ini sebelum `js_app_core.html` agar state
`PRODUCT_PAGE_NUMBER` tersedia bagi fungsi `delMaster()` yang masih menjadi fungsi bersama
di core. CSS produk dan integrasi scanner lintas-menu tetap dipertahankan di lokasi bersama.

Untuk GitHub Pages, gunakan build terkompilasi `github-pages/index.html`; file tersebut
sudah berisi isi partial dan tidak membutuhkan Apps Script `include()`.


## Stage 4 — Transaksi Pembelian Modularization

Workflow Rencana Pembelian, Pesanan Pembelian, dan Faktur Pembelian Multi-Item dipindahkan
ke `gas/js_purchase.html`. Pada Stage 6, workflow Retur Pembelian dipisahkan lebih lanjut ke
`gas/js_returns.html`. Helper tabel transaksi bersama tetap di core. Lihat dokumentasi Stage 4
dan Stage 6 untuk rincian kontrak dan pengujian.


## Stage 5 — Sales & Cashier

Sales and cashier UI, cart rendering, payment flow, checkout, and receipt rendering are in `gas/js_sales.html`. Shared offline queue, barcode/scanner lifecycle, product validation, and cross-menu transaction services remain in `js_app_core.html`. See `STAGE5-SALES-CASHIER-MODULE.txt` for scope and validation boundaries.


## Stage 6 — Purchase & Sales Returns

Workflow Retur Pembelian dan Retur Penjualan dipisahkan ke `gas/js_returns.html`, termasuk
form retur multi-item, keranjang retur, pemilihan invoice/struk asal, pemilihan batch, validasi
kuantitas yang dapat diretur, posting, detail, dan cetak retur pembelian. Shared transaction
cache/filter/list infrastructure remains in `js_app_core.html`. Module load order is
`js_dashboard` → `js_product` → `js_purchase` → `js_sales` → `js_returns` → `js_app_core`.
See `STAGE6-RETURNS-MODULE.txt` for the exact extraction scope and staging test requirements.


## Stage 7 — Inventory / Stock Opname / Stock Card

`gas/js_inventory.html` owns inventory browsing, batch-location actions, stock opname (including opening-stock and Excel import/export), opname history, and stock-card mutation history. Shared stock mutation/reconciliation infrastructure and global inventory filter/cache state remain in `js_app_core.html` to avoid changing cross-domain behavior.


## Stage 8 — Reports, Transaction Charts & Export Engine

The Reports page and preview renderer are now in `gas/js_reports.html`. Browser-side
file download/export handling for report PDF/XLSX and stock-card CSV is in
`gas/js_export.html`. The Dashboard's transaction charts remain in `gas/js_dashboard.html`
from Stage 2; Stage 8 intentionally reuses that implementation instead of duplicating it.
Backend report preview/generation functions and Spreadsheet access in `Code.gs` are unchanged.
Both new modules load before `js_app_core.html` to preserve global router and inline-handler
compatibility. See `STAGE8-REPORTS-CHARTS-EXPORT-MODULE.txt` for the exact scope and test boundary.


## Stage 9 — System Health, Data Integrity & Archiving

Client-side System Health, Integrity Diagnosis & Repair, Audit Log, Backup & Restore, and Data Archiving workflows are split into `js_integrity.html`, `js_audit.html`, `js_backup.html`, and `js_archiving.html`. Existing `js_system_health_integrity.html` remains the System Health dashboard. Backend APIs and spreadsheet schemas are unchanged. See `STAGE9-SYSTEM-HEALTH-INTEGRITY-ARCHIVING-MODULE.txt`.


## Stage 10 — Master Data, Supplier, Pharmacy Profile & Configuration

Generic master-data UI (kategori, satuan, rak), supplier UI, pharmacy profile/branding, and tax/discount configuration are split into `js_master_data.html`, `js_supplier.html`, `js_pharmacy_profile.html`, and `js_configuration.html`. Shared delete/mutation helpers, offline cache infrastructure, access/tenant/license administration, and backend APIs remain in core/backend respectively. See `STAGE10-MASTER-DATA-SUPPLIER-PROFILE-CONFIGURATION-MODULE.txt`.


## Stage 11 — User, Role, Tenant & License Management

User management, feature-access configuration, tenant administration, and license
administration are separated into `js_user_management.html`, `js_access_control.html`,
`js_tenant.html`, and `js_license.html`. Shared feature-access state remains in the core
because router and sidebar enforcement consume it. Tenant/license workspace helpers live
in `js_tenant.html` and are loaded before `js_license.html`. Password reset URL handling
remains in `js_password_reset.html`. No backend/API or spreadsheet schema changes were made.
See `STAGE11-USER-ROLE-TENANT-LICENSE-MODULE.txt` for extraction scope and staging tests.

## Stage 12 — Audit Remediation

- ST12-01: Repair Plan Version Metadata API. Lihat `STAGE12-01-REPAIR-PLAN-VERSION-METADATA-API.md` untuk perubahan, batasan, dan skenario staging.
- GitHub Pages service worker cache version: `apotek-shell-v6-stage12-st12-01`.
