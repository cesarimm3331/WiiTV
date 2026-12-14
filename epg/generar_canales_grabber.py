#!/usr/bin/env python3
"""Genera los *.channels.xml reducidos por sitio para el grabber de iptv-org,
a partir de mapeo.json. Solo incluye canales de WiiTV."""
import json, os, re
from xml.sax.saxutils import quoteattr, escape

BASE = os.path.dirname(os.path.abspath(__file__))
SITIOS = [
    'i.mjh.nz', 'plex.tv', 'mi.tv', 'gatotv.com', 'xumo.tv', 'pluto.tv',
    'watch.whaletvplus.com', 'tv.blue.ch', 'tvtv.us', 'tv.sfr.fr',
    'siba.com.co', 'movistarplus.es', 'chaines-tv.orange.fr',
    'orangetv.orange.es', 'programacion-tv.elpais.com', 'meuguia.tv',
    'directv.com.uy', 'reportv.com.ar', 'sky.com', 'shahid.mbc.net',
    'cgates.lt', 'tvpassport.com', 'freeview.co.uk', 'canalplus.com',
    'programme-tv.net', 'pickx.be', 'meo.pt', 'programacion.tcc.com.uy',
    'nuevosiglo.com.uy', 'cableplus.com.uy', 'beinsports.com',
    'teleboy.ch', 'tv-programme.telecablesat.fr', 'epg.iptvx.one',
]

def pais_id(i):
    return i.rsplit('.', 1)[1] if '.' in i else ''

def fuente_valida(m, f):
    # mi.tv: site_id lleva prefijo de país (mx#...); si no coincide con el
    # país del canal, es otra señal (p. ej. Canal 7 Jujuy con guía chilena)
    if f['site'] == 'mi.tv':
        m_pref = re.match(r'^([a-z]{2})#', f['site_id'])
        if m_pref and pais_id(m['id']) and m_pref.group(1) != pais_id(m['id']):
            return False
    return True

def main():
    mapeo = json.load(open(os.path.join(BASE, 'mapeo.json')))
    os.makedirs(os.path.join(BASE, 'canales'), exist_ok=True)
    for sitio in SITIOS:
        grabber = os.environ.get('GRABBER', os.path.join(BASE, 'grabber'))
        if os.path.isdir(os.path.join(grabber, 'sites')) and not os.path.isdir(os.path.join(grabber, 'sites', sitio)):
            print(f'{sitio}: NO existe en el grabber, se omite')
            continue
        # una sola entrada por canal y sitio: la de mejor idioma/región
        def rango(m, f):
            lang = f['lang'] or ''
            r = {'es': 0, 'pt': 1, 'en': 2}.get(lang, 3)
            if pais_id(m['id']) and f"/{pais_id(m['id'])}#" in f['site_id']:
                r -= 2
            if '/es#' in f['site_id'] or '/mx#' in f['site_id']:
                r -= 1
            return r
        mejores = {}
        for m in mapeo:
            if not m['id']:
                continue
            for f in m['fuentes_grabber']:
                if f['site'] != sitio or not fuente_valida(m, f):
                    continue
                if m['id'] not in mejores or rango(m, f) < rango(m, mejores[m['id']][1]):
                    mejores[m['id']] = (m, f)
        lineas = []
        for m, f in mejores.values():
            if True:
                lineas.append(
                    f'  <channel site={quoteattr(sitio)} lang={quoteattr(f["lang"] or "es")} '
                    f'xmltv_id={quoteattr(m["id"])} site_id={quoteattr(f["site_id"])}>'
                    f'{escape(m["nombre"])}</channel>')
        if not lineas:
            print(f'{sitio}: 0 canales')
            continue
        ruta = os.path.join(BASE, 'canales', f'{sitio}.channels.xml')
        with open(ruta, 'w', encoding='utf-8') as fh:
            fh.write('<?xml version="1.0" encoding="UTF-8"?>\n<channels>\n')
            fh.write('\n'.join(lineas))
            fh.write('\n</channels>\n')
        print(f'{sitio}: {len(lineas)} canales -> {ruta}')

if __name__ == '__main__':
    main()
