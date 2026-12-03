/* Konfigurasi publik saja. Jangan pernah menaruh password/token/secret di sini.
 * ST12-02: endpoint dipilih eksplisit per release; tidak ada fallback diam-diam.
 * Isi candidate.url setelah deployment backend baru dibuat dan diverifikasi.
 */
window.APOTEK_PWA_CONFIG=Object.freeze({
  backend:Object.freeze({
    mode:"candidate",
    active:Object.freeze({url:"https://script.google.com/macros/s/AKfycbxhtRJl_oxPdQDS5adWc7b6sANfeDkEcdhuqfkaZb85gSPPcoPyVKRmD9fyinjLkunw1Q/exec",expectedReleaseId:"LEGACY_UNVERIFIED",requireReleaseVerification:false}),
    candidate:Object.freeze({url:"",expectedReleaseId:"APOTEK_ST12_02_PRODUCTION_2026_12_03"}),
    requireReleaseVerification:true
  }),
  gasWebAppUrl:"",
  appLabel:"APOTEK · SMART POS",
  apiProtocol:"pwa_api_v1",
  shellVersion:"1.4.10-st12-02",
  auth:{accessTokenTtlSeconds:900,refreshTokenTtlSeconds:21600,storage:"memory-only"}
});
