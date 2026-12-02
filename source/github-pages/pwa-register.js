(function(){
  if(!('serviceWorker' in navigator))return;
  window.addEventListener('load',function(){navigator.serviceWorker.register('./service-worker.js',{scope:'./'}).then(function(reg){console.info('[APOTEK_PWA] Service worker registered',reg.scope);}).catch(function(err){console.error('[APOTEK_PWA] Service worker registration failed',err);});});
})();
