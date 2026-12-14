#!/usr/bin/env python3
"""Generador de la guía compacta EPG de WiiTV (epg.json.gz, ventana 48 h).

Combina, sin duplicar programas:
  1. Guías públicas XMLTV (EPGTalk Latino, epgshare01 ES1, open-epg Spain,
     TDTChannels, epg.pw Brasil), descargadas frescas salvo --sin-descargar.
  2. Salidas del grabber de iptv-org en guias-grabber/<sitio>.xml
     (ver correr_grabber.sh y refrescar_mjh.py).
El mapeo canal WiiTV -> id/fuentes vive en mapeo.json (construir_mapeo.py).

Salida epg.json.gz:
  {"generado": <epoch>, "ventana_h": 48,
   "canales": {"<tvg-id>": [[inicio_epoch, fin_epoch, "título"], ...]}}
Horas en epoch UTC; la app convierte a hora local de la consola.
También escribe cobertura.json con estadísticas y mapeo-final.json con el
tvg-id sugerido por canal (listo para aplicar al archivo de canales).
"""
import argparse, collections, gzip, json, os, re, subprocess, sys, time, unicodedata
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

BASE = os.path.dirname(os.path.abspath(__file__))

GUIAS_PUBLICAS = {
    'EPGTalk Latino': 'https://raw.githubusercontent.com/acidjesuz/EPGTalk/master/Latino_guide.xml.gz',
    'epgshare ES1': 'https://epgshare01.online/epgshare01/epg_ripper_ES1.xml.gz',
    'open-epg Spain': 'https://www.open-epg.com/files/spain.xml.gz',
    'TDTChannels': 'https://www.tdtchannels.com/epg/TV.xml.gz',
    'epg.pw BR': 'https://epg.pw/xmltv/epg_BR.xml.gz',
}
# Prioridad de fuentes grabber (menor = preferida): guías LatAm/España/Brasil
# curadas primero, plataformas FAST después.
PRIORIDAD_GRABBER = [
    'mi.tv', 'gatotv.com', 'meuguia.tv', 'movistarplus.es',
    'orangetv.orange.es', 'programacion-tv.elpais.com', 'siba.com.co',
    'directv.com.uy', 'reportv.com.ar', 'programacion.tcc.com.uy',
    'nuevosiglo.com.uy', 'cableplus.com.uy', 'beinsports.com',
    'i.mjh.nz', 'plex.tv', 'xumo.tv', 'pluto.tv', 'watch.whaletvplus.com',
    'tv.blue.ch', 'tvtv.us', 'tv.sfr.fr', 'chaines-tv.orange.fr', 'sky.com',
    'shahid.mbc.net', 'cgates.lt', 'tvpassport.com', 'freeview.co.uk',
    'canalplus.com', 'programme-tv.net', 'pickx.be', 'meo.pt', 'teleboy.ch',
    'tv-programme.telecablesat.fr', 'epg.iptvx.one',
]
GRUPO_PAIS = {
    'México': 'mx', 'España': 'es', 'Argentina': 'ar', 'Chile': 'cl',
    'Ecuador': 'ec', 'Guatemala': 'gt', 'Nicaragua': 'ni', 'Perú': 'pe',
    'República Dominicana': 'do', 'Venezuela': 've', 'Paraguay': 'py',
    'Bolivia': 'bo', 'Colombia': 'co', 'Costa Rica': 'cr', 'Honduras': 'hn',
    'El Salvador': 'sv', 'Brasil': 'br',
}

def slug_id(nombre, grupo):
    s = unicodedata.normalize('NFD', nombre)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    s = re.sub(r'\(.*?\)', '', s).replace('+', 'Plus').replace('&', 'And')
    s = ''.join(w[:1].upper() + w[1:] for w in re.findall(r'[A-Za-z0-9]+', s))
    pais = GRUPO_PAIS.get(grupo, 'xx')
    return f'{s}.{pais}'

def parse_fecha(s):
    # XMLTV: 20261214120000 -0600  (offset opcional)
    m = re.match(r'(\d{14})\s*([+-]\d{4})?', s or '')
    if not m:
        return None
    dt = datetime.strptime(m.group(1), '%Y%m%d%H%M%S')
    if m.group(2):
        signo = 1 if m.group(2)[0] == '+' else -1
        off = signo * (int(m.group(2)[1:3]) * 3600 + int(m.group(2)[3:5]) * 60)
        return int(dt.replace(tzinfo=timezone.utc).timestamp()) - off
    return int(dt.replace(tzinfo=timezone.utc).timestamp())

def leer_xmltv(ruta, ids_buscados, desde, hasta):
    """Devuelve {id_canal: [(inicio, fin, titulo)]} solo ids buscados y ventana."""
    salida = collections.defaultdict(list)
    if not os.path.exists(ruta):
        return salida
    abre = gzip.open if ruta.endswith('.gz') else open
    with abre(ruta, 'rb') as fh:
        for _evento, elem in ET.iterparse(fh, events=('end',)):
            if elem.tag == 'programme':
                canal = elem.get('channel')
                if canal in ids_buscados:
                    ini = parse_fecha(elem.get('start'))
                    fin = parse_fecha(elem.get('stop'))
                    titulo = elem.findtext('title') or ''
                    if ini and fin and fin > desde and ini < hasta and titulo.strip():
                        salida[canal].append((ini, fin, titulo.strip()))
                elem.clear()
    return salida

def descargar_guias_publicas():
    carpeta = os.path.join(BASE, 'guias-publicas')
    os.makedirs(carpeta, exist_ok=True)
    rutas = {}
    for nombre, url in GUIAS_PUBLICAS.items():
        destino = os.path.join(carpeta, re.sub(r'[^A-Za-z0-9]+', '_', nombre) + '.xml.gz')
        datos = None
        for intento in range(3):
            try:
                req = urllib.request.Request(url, headers={'User-Agent': 'WiiTV-EPG/1.0'})
                with urllib.request.urlopen(req, timeout=180) as r:
                    datos = r.read()
                break
            except Exception as e:
                print(f'{nombre}: reintento {intento+1} tras {e}', file=sys.stderr)
        if not datos:
            # algunos servidores cortan la respuesta a urllib; curl suele pasar
            r = subprocess.run(['curl', '-sL', '--max-time', '180', '-o', destino, url])
            if r.returncode == 0 and os.path.getsize(destino) > 1000:
                datos = open(destino, 'rb').read()
        if datos:
            open(destino, 'wb').write(datos)
            print(f'{nombre}: {len(datos)//1024} KB')
        else:
            print(f'{nombre}: ERROR al descargar; se usa copia previa si existe',
                  file=sys.stderr)
        if os.path.exists(destino):
            rutas[nombre] = destino
    return rutas

def prioridad_fuente(m, tipo, nombre_fuente):
    """Menor = más preferida. Intercala guías públicas según grupo."""
    grupo = m['grupo']
    if grupo == 'España':
        orden_publicas = ['epgshare ES1', 'open-epg Spain', 'TDTChannels', 'EPGTalk Latino', 'epg.pw BR']
    elif grupo == 'Brasil':
        orden_publicas = ['epg.pw BR', 'EPGTalk Latino']
    else:
        orden_publicas = ['EPGTalk Latino', 'epgshare ES1', 'open-epg Spain', 'TDTChannels', 'epg.pw BR']
    if tipo == 'guia':
        # guías públicas curadas por país van antes que plataformas FAST,
        # después que grabber LatAm/España
        base = 20
        return base + (orden_publicas.index(nombre_fuente)
                       if nombre_fuente in orden_publicas else 9)
    if nombre_fuente in PRIORIDAD_GRABBER:
        idx = PRIORIDAD_GRABBER.index(nombre_fuente)
        # los 13 primeros (curados) antes que guías públicas; FAST después
        return idx if idx < 13 else 30 + idx
    return 90

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sin-descargar', action='store_true',
                    help='reutiliza guias-publicas/ ya descargadas')
    ap.add_argument('--ventana-h', type=int, default=48)
    ap.add_argument('--salida', default=None,
                    help='ruta del epg.json.gz (defecto: junto al script)')
    args = ap.parse_args()

    ahora = int(time.time())
    desde, hasta = ahora - 2 * 3600, ahora + args.ventana_h * 3600
    mapeo = json.load(open(os.path.join(BASE, 'mapeo.json')))

    if args.sin_descargar:
        carpeta = os.path.join(BASE, 'guias-publicas')
        rutas_publicas = {}
        for nombre in GUIAS_PUBLICAS:
            destino = os.path.join(carpeta, re.sub(r'[^A-Za-z0-9]+', '_', nombre) + '.xml.gz')
            if os.path.exists(destino):
                rutas_publicas[nombre] = destino
    else:
        rutas_publicas = descargar_guias_publicas()

    # programas por fuente: grabber por sitio (id = id iptv-org del mapeo)
    programas_grabber = {}
    ids_grabber = {m['id'] for m in mapeo if m['id'] and m['fuentes_grabber']}
    for sitio in PRIORIDAD_GRABBER:
        ruta = os.path.join(BASE, 'guias-grabber', f'{sitio}.xml')
        if os.path.exists(ruta):
            programas_grabber[sitio] = leer_xmltv(ruta, ids_grabber, desde, hasta)
            n = sum(len(v) for v in programas_grabber[sitio].values())
            print(f'grabber {sitio}: {len(programas_grabber[sitio])} canales, {n} programas en ventana')
    # programas por guía pública (ids propios de cada guía)
    programas_publicas = {}
    for nombre, ruta in rutas_publicas.items():
        ids = {f['id'] for m in mapeo for f in m['fuentes_guia'] if f['fuente'] == nombre}
        programas_publicas[nombre] = leer_xmltv(ruta, ids, desde, hasta)
        n = sum(len(v) for v in programas_publicas[nombre].values())
        print(f'guía {nombre}: {len(programas_publicas[nombre])} canales, {n} programas en ventana')

    canales_salida = {}
    mapeo_final = []
    por_grupo = collections.Counter()
    total_grupo = collections.Counter()
    fuentes_usadas = collections.Counter()
    for m in mapeo:
        total_grupo[m['grupo']] += 1
        tvg_id = m['id'] or (slug_id(m['nombre'], m['grupo'])
                             if m['fuentes_guia'] else None)
        # candidatos: (prioridad, fuente, programas)
        candidatos = []
        if m['id']:
            for sitio, progs in programas_grabber.items():
                if progs.get(m['id']):
                    candidatos.append((prioridad_fuente(m, 'grabber', sitio),
                                       f'grabber:{sitio}', progs[m['id']]))
        for f in m['fuentes_guia']:
            progs = programas_publicas.get(f['fuente'], {}).get(f['id'])
            if progs:
                candidatos.append((prioridad_fuente(m, 'guia', f['fuente']),
                                   f"guia:{f['fuente']}", progs))
        aceptados = []
        if candidatos:
            candidatos.sort(key=lambda c: c[0])
            ocupados = []
            for _prio, fuente, progs in candidatos:
                nuevos = 0
                for ini, fin, titulo in sorted(progs):
                    if any(ini < f2 and fin > i2 for i2, f2 in ocupados):
                        continue
                    ocupados.append((ini, fin))
                    aceptados.append([ini, fin, titulo])
                    nuevos += 1
                if nuevos:
                    fuentes_usadas[fuente] += 1
            aceptados.sort()
        if aceptados and tvg_id:
            canales_salida[tvg_id] = aceptados
            por_grupo[m['grupo']] += 1
        mapeo_final.append({
            'nombre': m['nombre'], 'grupo': m['grupo'], 'tvg_id': tvg_id,
            'confianza': m['confianza'],
            'con_guia': bool(aceptados),
            'programas': len(aceptados),
        })

    salida = {'generado': ahora, 'ventana_h': args.ventana_h,
              'canales': canales_salida}
    ruta_salida = args.salida or os.path.join(BASE, 'epg.json.gz')
    with gzip.open(ruta_salida, 'wt', encoding='utf-8') as fh:
        json.dump(salida, fh, ensure_ascii=False, separators=(',', ':'))
    json.dump(mapeo_final, open(os.path.join(BASE, 'mapeo-final.json'), 'w'),
              ensure_ascii=False, indent=1)
    cobertura = {
        'generado': ahora,
        'total_canales': len(mapeo),
        'con_guia': sum(por_grupo.values()),
        'por_grupo': {g: [por_grupo[g], total_grupo[g]] for g in sorted(total_grupo)},
        'fuentes_usadas': dict(fuentes_usadas.most_common()),
        'tamano_epg_json_gz': os.path.getsize(ruta_salida),
    }
    json.dump(cobertura, open(os.path.join(BASE, 'cobertura.json'), 'w'),
              ensure_ascii=False, indent=1)
    print(f"\ncon guía: {cobertura['con_guia']}/{len(mapeo)} "
          f"({100*cobertura['con_guia']/len(mapeo):.1f}%)")
    print(f"epg.json.gz: {cobertura['tamano_epg_json_gz']//1024} KB")
    for g in sorted(total_grupo):
        print(f"  {g}: {por_grupo[g]}/{total_grupo[g]}")

if __name__ == '__main__':
    main()
