#!/usr/bin/env python3
"""Film Okuması içerik denetimi.

Her yeni ya da değişen okumadan sonra çalıştırılır:
    python3 okuma/kontrol.py            # yalnızca raporlar
    python3 okuma/kontrol.py --duzelt   # güvenli olanları otomatik düzeltir

Kurallar (kullanıcının şimdiye kadar istedikleri):
 1. Her okumanın JSON'u okunabilir olmalı, index.json'daki "dosya" ile eşleşmeli.
 2. conceptIds'deki her terim terimler.json'da tanımlı olmalı.
 3. "ogeler" dolu olmalı ve her öğe, o eksenin "turler" listesinde bulunmalı
    (kullanılan teknik listede kırmızı ve en başta görünür).
 4. Bir terim yalnızca konusuyla ilgili eksende kullanılmalı
    (ör. "toplu oyuncu kadrosu" kurgu okumasına konmaz).
 5. Kaynaklar: aynı URL iki kez olmaz; Wikipedia yalnızca "teyit" rolünde olur;
    her kaynakta ad, https URL, spoiler ve rol alanları bulunur.
 6. "neden" ve "akademik" maddelerinde kim + metin dolu olmalı.
 7. Yeni film okumaları önce "onizleme": true ile eklenir; kullanıcı onaylayınca kaldırılır.
 8. relatedFilmIds ve örnek filmler, katalogda bulunan IMDb kimlikleri olmalı (uyarı).
"""
import json, sys, re, os
from collections import Counter

D = os.path.dirname(os.path.abspath(__file__))
FIX = '--duzelt' in sys.argv

# Bir terimin hangi eksenlerde kullanılabileceği (boşsa her eksen serbest).
TERIM_EKSEN = {
    'toplu-oyuncu-kadrosu': {'mizansen', 'yonetmen-dili', 'anlati'},
    'uzun-plan': {'kurgu', 'goruntu'},
    'paralel-kurgu': {'kurgu', 'anlati'},
    'post-senkron-ses': {'ses'},
    'diegetik-ses': {'ses'},
    'kamera-ici-efekt': {'goruntu', 'yonetmen-dili'},
}

def load(p):
    with open(os.path.join(D, p), encoding='utf-8') as f:
        return json.load(f)

def save(p, d):
    with open(os.path.join(D, p), 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)

def norm_url(u):
    return u.split('#')[0].rstrip('/').replace('http://', 'https://').replace('://www.', '://')

hata, uyari = [], []
idx = load('index.json'); ter = load('terimler.json')
E, T = ter['eksenler'], ter['terimler']
idx_dirty = False

for rid, m in idx['okumalar'].items():
    yer = f'{rid}'
    dosya = m.get('dosya', '')
    if not re.fullmatch(r'r/[a-z0-9-]+\.json', dosya):
        hata.append(f'{yer}: geçersiz dosya yolu {dosya}'); continue
    try:
        R = load(dosya)
    except Exception as e:
        hata.append(f'{yer}: JSON okunamadı ({e})'); continue
    dirty = False
    eks = m.get('eksen')
    if eks not in E:
        hata.append(f'{yer}: bilinmeyen eksen {eks}'); continue
    if R.get('eksen') != eks:
        hata.append(f'{yer}: index eksen ({eks}) ile dosya eksen ({R.get("eksen")}) farklı')
    tur = E[eks].get('turler', [])
    # 2 + 4: terimler
    for c in R.get('conceptIds', []):
        if c not in T:
            hata.append(f'{yer}: terim tanımsız: {c}')
        elif c in TERIM_EKSEN and eks not in TERIM_EKSEN[c]:
            hata.append(f'{yer}: "{T[c]["ad"]}" terimi {eks} ekseniyle ilgili değil')
    if sorted(m.get('kavramlar', [])) != sorted(R.get('conceptIds', [])):
        uyari.append(f'{yer}: index kavramlar ile dosya conceptIds farklı')
        if FIX:
            m['kavramlar'] = list(R.get('conceptIds', [])); idx_dirty = True
    # 3: öğeler
    og = m.get('ogeler') or []
    if not og:
        hata.append(f'{yer}: "ogeler" boş; kullanılan teknik listede işaretlenmez')
    for o in og:
        if o not in tur:
            hata.append(f'{yer}: öğe "{o}" {eks} listesinde yok (terimler.json → eksenler.{eks}.turler)')
    # 5: kaynaklar
    src = R.get('sources', [])
    seen, keep = set(), []
    for s in src:
        u = s.get('url', '')
        if not u.startswith('https://'):
            hata.append(f'{yer}: https olmayan kaynak: {s.get("ad")}')
        for k in ('ad', 'spoiler', 'rol'):
            if k not in s:
                hata.append(f'{yer}: kaynakta "{k}" eksik: {s.get("ad") or u}')
        if 'wikipedia.org' in u and s.get('rol') != 'teyit':
            hata.append(f'{yer}: Wikipedia birincil kaynak olamaz: {s.get("ad")}')
            if FIX: s['rol'] = 'teyit'; dirty = True
        k = norm_url(u)
        if k in seen:
            uyari.append(f'{yer}: tekrarlanan kaynak: {s.get("ad")}')
            if FIX: dirty = True; continue
        seen.add(k); keep.append(s)
    if FIX and dirty:
        R['sources'] = keep
    if not any(s.get('rol') == 'birincil' for s in src):
        hata.append(f'{yer}: hiç birincil kaynak yok')
    # 6: neden / akademik
    for alan in ('neden', 'nedenSpoiler', 'akademik'):
        for x in R.get(alan, []) or []:
            if not (x.get('kim') and x.get('metin')):
                hata.append(f'{yer}: {alan} maddesinde kim/metin eksik')
    if FIX and dirty:
        save(dosya, R)

# 1: index'te olmayan dosyalar
for f in sorted(os.listdir(os.path.join(D, 'r'))):
    if f.endswith('.json') and f'r/{f}' not in {m['dosya'] for m in idx['okumalar'].values()}:
        uyari.append(f'r/{f}: index.json\'da yok (kullanılmıyor)')
# filmler listesi
for film, L in idx['filmler'].items():
    for r in L:
        if r not in idx['okumalar']:
            hata.append(f'{film}: listede olup tanımı olmayan okuma {r}')
# 7: önizleme durumu
on = Counter(film for film, L in idx['filmler'].items() for r in L if idx['okumalar'].get(r, {}).get('onizleme'))
for film, n in on.items():
    uyari.append(f'{film}: {n} okuma yalnızca önizlemede (onay sonrası "onizleme" kaldırılacak)')

if FIX and idx_dirty:
    save('index.json', idx)

for h in hata: print('HATA  ', h)
for u in uyari: print('UYARI ', u)
print(f'\n{len(idx["okumalar"])} okuma denetlendi: {len(hata)} hata, {len(uyari)} uyarı.')
sys.exit(1 if hata else 0)
