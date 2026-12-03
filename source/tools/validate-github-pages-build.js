#!/usr/bin/env node
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname, '..', 'github-pages');
const failures = [];
const required = [
  'index.html', 'pwa-config.js', 'api-bridge.js', 'pwa-register.js',
  'service-worker.js', 'manifest.webmanifest', 'icons/icon-192.png',
  'icons/icon-512.png'
];
for (const rel of required) {
  if (!fs.existsSync(path.join(root, rel))) failures.push(`Missing required asset: ${rel}`);
}
const read = rel => fs.readFileSync(path.join(root, rel), 'utf8');
if (fs.existsSync(path.join(root, 'index.html'))) {
  const html = read('index.html');
  // Apps Script template expressions must never ship in the static GitHub Pages build.
  if (/<\?(?:!=|=|php\b)/i.test(html)) failures.push('Apps Script/PHP template marker remains in github-pages/index.html');
  if (/data-reset-token\s*=\s*["'][^"']*<\?/i.test(html)) failures.push('Server-side reset-token template remains in static body markup');
  if (!/new URLSearchParams\(window\.location\.search\s*\|\|\s*['"]['"]\)/.test(html)) {
    failures.push('Password-reset query-string initialization was not found in static HTML');
  }
  // Validate local script and stylesheet/manifest/icon references without fetching remote assets.
  const refs = [];
  for (const m of html.matchAll(/<(?:script|link|img)\b[^>]*?\b(?:src|href)\s*=\s*["']([^"']+)["'][^>]*>/gi)) refs.push(m[1]);
  for (const ref of refs) {
    if (/\$\{|^(?:https?:|data:|blob:|#|\/\/)/i.test(ref)) continue;
    const clean = decodeURIComponent(ref.split(/[?#]/, 1)[0]);
    const resolved = path.resolve(root, clean);
    if (!resolved.startsWith(root + path.sep) && resolved !== root) {
      failures.push(`Local asset escapes GitHub Pages root: ${ref}`);
    } else if (!fs.existsSync(resolved)) {
      failures.push(`Missing local asset referenced by index.html: ${ref}`);
    }
  }
}
if (fs.existsSync(path.join(root, 'manifest.webmanifest'))) {
  try { JSON.parse(read('manifest.webmanifest')); }
  catch (e) { failures.push(`Invalid manifest.webmanifest JSON: ${e.message}`); }
}
if (fs.existsSync(path.join(root, 'service-worker.js'))) {
  const sw = read('service-worker.js');
  const version = sw.match(/const\s+SW_VERSION\s*=\s*['"]([^'"]+)['"]/);
  if (!version) failures.push('Service worker SW_VERSION not found');
  else if (version[1] !== 'apotek-shell-v8-stage12-st12-03') failures.push(`Unexpected service worker version: ${version[1]}`);
  const urls = [...sw.matchAll(/['"](\.\/[^'"]+)['"]/g)].map(m => m[1]);
  for (const ref of urls) {
    const resolved = path.resolve(root, ref);
    if (resolved.startsWith(root + path.sep) && !fs.existsSync(resolved)) failures.push(`Missing service-worker asset: ${ref}`);
  }
}
if (failures.length) {
  console.error('GITHUB PAGES STATIC BUILD: FAIL');
  for (const failure of failures) console.error(`- ${failure}`);
  process.exit(1);
}
console.log('GITHUB PAGES STATIC BUILD: PASS');
console.log(`- Required assets: ${required.length}`);
console.log('- No Apps Script/PHP template expressions in static index.html');
console.log('- Password-reset query-string initialization present');
console.log('- Local HTML assets and service-worker assets exist');
console.log('- manifest.webmanifest is valid JSON');
console.log('- Service worker version: apotek-shell-v8-stage12-st12-03');
