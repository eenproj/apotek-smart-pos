#!/usr/bin/env python3
"""Validate production PWA endpoint identity in source, package, and ZIP."""
from __future__ import annotations
import argparse, json, re, sys, zipfile
from pathlib import Path
from urllib.parse import urlparse

ROOT=Path(__file__).resolve().parents[1]
PRODUCTION_GAS_URL='https://script.google.com/macros/s/AKfycbwhMTDZyTNyL2nIDni9_Hw2C1gM6bIB9hMvBLBtdRaknINJkLtc2TqpkoHot1dcJquyUg/exec'

def extract(path: Path) -> str:
    if not path.is_file(): raise RuntimeError(f"missing config: {path.relative_to(ROOT)}")
    text=path.read_text(encoding="utf-8",errors="replace")
    m=re.search(r"gasWebAppUrl\s*:\s*['\\\"]([^'\\\"]+)",text)
    if not m: raise RuntimeError(f"gasWebAppUrl not found: {path.relative_to(ROOT)}")
    return m.group(1)

def require_prod(label: str, value: str):
    u=urlparse(value)
    if value.rstrip('/') != PRODUCTION_GAS_URL.rstrip('/') or u.scheme!='https':
        raise RuntimeError(f"{label} is not the approved production GAS endpoint: {value}")


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--skip-archive',action='store_true',help='validate source and package configs only')
    a=ap.parse_args()
    paths=[ROOT/'pwa-config.js',ROOT/'deploy-assets/pwa/pwa-config.js',ROOT/'dist/deploy/pwa/pwa-config.js']
    values=[]
    for p in paths:
        v=extract(p); require_prod(p.relative_to(ROOT).as_posix(),v); values.append(v)
        print(f'[PASS] {p.relative_to(ROOT)} -> approved production endpoint')
    if len(set(values))!=1: raise RuntimeError('PWA source/package endpoint values are inconsistent')
    if not a.skip_archive:
        archive=ROOT/'artifacts/apotek-smart-pos-pwa-deployment.zip'
        if not archive.is_file(): raise RuntimeError(f'missing PWA archive: {archive.relative_to(ROOT)}')
        with zipfile.ZipFile(archive) as z:
            bad=z.testzip()
            if bad: raise RuntimeError(f'PWA ZIP CRC error: {bad}')
            names=[n for n in z.namelist() if n.rsplit('/',1)[-1]=='pwa-config.js']
            if len(names)!=1: raise RuntimeError(f'expected exactly one pwa-config.js in archive; found {len(names)}')
            data=z.read(names[0]).decode('utf-8','replace')
            m=re.search(r"gasWebAppUrl\s*:\s*['\\\"]([^'\\\"]+)",data)
            if not m: raise RuntimeError('archive pwa-config.js has no gasWebAppUrl')
            require_prod('PWA archive pwa-config.js',m.group(1))
        print(f'[PASS] {archive.relative_to(ROOT)} -> CRC valid and production endpoint verified')
    print('[READY] Production PWA endpoint identity checks passed. No deployment performed.')
    return 0

if __name__=='__main__':
    try: sys.exit(main())
    except Exception as e:
        print(f'[FAIL] {e}',file=sys.stderr); sys.exit(2)
