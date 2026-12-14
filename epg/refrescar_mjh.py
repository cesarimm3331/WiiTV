#!/usr/bin/env python3
"""Refresca los site_id de i.mjh.nz casando por nombre visible.

Los site_id de Plex/Pluto en guides.json rotan (cambia el prefijo), así que
se descargan los XML actuales de cada plataforma de i.mjh.nz, se indexan
por <display-name> normalizado y se regenera canales/i.mjh.nz.channels.xml
solo con canales de WiiTV cuyo nombre casa exacto.
"""
import json, os, re, sys, unicodedata, urllib.request
from xml.sax.saxutils import quoteattr, escape

BASE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(BASE, 'mjh-cache')
PLATAFORMAS = [
    ('Plex/es', 'es'), ('Plex/mx', 'es'), ('Plex/us', 'en'), ('Plex/ca', 'en'),
    ('Plex/gb', 'en'), ('Plex/fr', 'fr'), ('Plex/au', 'en'), ('Plex/nz', 'en'),
    ('PlutoTV/es', 'es'), ('PlutoTV/mx', 'es'), ('PlutoTV/ar', 'es'),
    ('PlutoTV/cl', 'es'), ('PlutoTV/br', 'pt'), ('PlutoTV/us', 'en'),
    ('PlutoTV/gb', 'en'), ('PlutoTV/de', 'de'), ('PlutoTV/fr', 'fr'),
    ('PlutoTV/ca', 'en'), ('PlutoTV/it', 'it'),
    ('Roku/all', 'en'), ('SamsungTVPlus/us', 'en'), ('SamsungTVPlus/es', 'es'),
    ('SamsungTVPlus/gb', 'en'), ('SamsungTVPlus/de', 'de'),
    ('SamsungTVPlus/fr', 'fr'), ('SamsungTVPlus/it', 'it'),
    ('Flash/epg', 'en'), ('MeTV/epg', 'en'), ('PBS/all', 'en'),
    ('SkyGo/epg', 'en'), ('Foxtel/epg', 'en'), ('Binge/epg', 'en'),
    ('Kayo/epg', 'en'), ('DStv/za', 'en'), ('Singtel/epg', 'en'),
    ('nz/epg', 'en'), ('au/Sydney/epg', 'en'),
]
URL = 'https://raw.githubusercontent.com/matthuisman/i.mjh.nz/master/{}.xml'

def norm(s):
    s = unicodedata.normalize('NFD', s.lower())
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    s = s.replace('+', 'plus').replace('&', 'and')
    s = re.sub(r'\(.*?\)', '', s)
    s = re.sub(r'\b(hd|sd|fhd|uhd|4k)\b', '', s)
    return re.sub(r'[^a-z0-9]', '', s)

def descargar(path):
    os.makedirs(CACHE, exist_ok=True)
    destino = os.path.join(CACHE, path.replace('/', '_') + '.xml')
    if not os.path.exists(destino):
        req = urllib.request.Request(URL.format(path),
                                     headers={'User-Agent': 'WiiTV-EPG/1.0'})
        with urllib.request.urlopen(req, timeout=120) as r:
            datos = r.read()
        open(destino, 'wb').write(datos)
    return open(destino, encoding='utf-8', errors='ignore').read()

def main():
    mapeo = json.load(open(os.path.join(BASE, 'mapeo.json')))
    indice = {}  # nombre normalizado -> [(path, id, lang)]
    for path, lang in PLATAFORMAS:
        try:
            xml = descargar(path)
        except Exception as e:
            print(f'{path}: ERROR {e}', file=sys.stderr)
            continue
        n = 0
        for m in re.finditer(r'<channel id="([^"]+)">\s*<display-name>([^<]+)</display-name>', xml):
            indice.setdefault(norm(m.group(2)), []).append((path, m.group(1), lang))
            n += 1
        print(f'{path}: {n} canales')
    # preferencia de plataforma: es/pt primero, luego en, resto
    def rango(opcion):
        path, _id, lang = opcion
        return {'es': 0, 'pt': 1, 'en': 2}.get(lang, 3)
    lineas, casados = [], 0
    for m in mapeo:
        if not m['id']:
            continue
        opciones = indice.get(norm(m['nombre']))
        if not opciones:
            continue
        path, cid, lang = sorted(opciones, key=rango)[0]
        casados += 1
        lineas.append(
            f'  <channel site="i.mjh.nz" lang={quoteattr(lang)} '
            f'xmltv_id={quoteattr(m["id"])} site_id={quoteattr(path + "#" + cid)}>'
            f'{escape(m["nombre"])}</channel>')
    ruta = os.path.join(BASE, 'canales', 'i.mjh.nz.channels.xml')
    with open(ruta, 'w', encoding='utf-8') as fh:
        fh.write('<?xml version="1.0" encoding="UTF-8"?>\n<channels>\n')
        fh.write('\n'.join(lineas))
        fh.write('\n</channels>\n')
    print(f'casados por nombre: {casados} -> {ruta}')

if __name__ == '__main__':
    main()
