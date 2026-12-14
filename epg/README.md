# Guía de programación (EPG) de WiiTV

Esta carpeta genera `epg.json.gz` en la raíz del repo: la guía compacta
de 48 horas que la app WiiTV descarga para mostrar **Ahora / Sigue** en
252 de sus 836 canales (cobertura medida el 2026-12-14).

Formato: `{"generado": epoch, "ventana_h": 48, "canales":
{"<tvg-id>": [[inicio_epoch, fin_epoch, "título"], ...]}}`, horas en
epoch UTC; la app convierte a la hora local de la consola.

## Generación automática (GitHub Actions)

El workflow `.github/workflows/epg.yml` corre **cada día a las 09:00 UTC**
(03:00 en México) y también a mano desde **Actions → Guía EPG diaria →
Run workflow**. En cada corrida:

1. Instala el grabber de [iptv-org/epg](https://github.com/iptv-org/epg)
   y lo corre solo para los sitios que aportan a los canales de WiiTV,
   con listas reducidas (`canales/<sitio>.channels.xml`). Un sitio que
   falla o bloquea se registra y se sigue con los demás.
2. Descarga las guías públicas (EPGTalk Latino, epgshare01 ES1,
   open-epg Spain, TDTChannels, epg.pw Brasil).
3. Combina todo sin duplicar programas (`generar_epg.py`) y escribe
   `epg.json.gz` en la raíz del repo.
4. **Guardia de cobertura:** si los canales con guía caen a menos de la
   mitad de la referencia (252 → menos de 126), el job queda en rojo y
   **no** se publica la guía nueva; la anterior sigue sirviendo.
5. Si la guía cambió, la commitea como `Guía EPG diaria AAAA-MM-DD`.

La ventana es de 48 h, así que si un día la corrida falla, la guía
anterior todavía cubre un día más.

## Piezas

| Archivo | Qué es |
|---|---|
| `mapeo.json` | Mapeo curado canal WiiTV → id iptv-org + fuentes, con exclusiones de falsos positivos. |
| `generar_canales_grabber.py` | Genera `canales/<sitio>.channels.xml` reducidos desde el mapeo. |
| `refrescar_mjh.py` | Regenera la lista de i.mjh.nz por nombre visible (sus `site_id` de Plex/Pluto rotan). |
| `correr_grabber.sh` | Corre el grabber sitio por sitio (3 días, timeout 420 s/sitio), salida en `guias-grabber/`, resumen en `logs/resumen.txt`. |
| `generar_epg.py` | Combina guías públicas + grabber y escribe `epg.json.gz`, `cobertura.json` y `mapeo-final.json`. |

## Regenerar a mano (fuera de Actions)

```sh
git clone --depth 1 https://github.com/iptv-org/epg.git /tmp/epg-grabber
cd /tmp/epg-grabber && npm install --ignore-scripts --no-audit --no-fund
cd epg
export GRABBER=/tmp/epg-grabber
python3 generar_canales_grabber.py
python3 refrescar_mjh.py
bash correr_grabber.sh
python3 generar_epg.py --salida ../epg.json.gz
```

## Límites conocidos

- Los sitios del grabber a veces fallan o bloquean (orangetv, sky.com,
  canalplus y otros dieron 0 programas el 2026-12-14 y ya no se
  consultan); la cobertura puede variar unos canales entre días.
- La guía es de la señal mapeada; si el stream concreto es de otra
  región, los horarios pueden no coincidir. "Sin guía" es estado normal
  en la interfaz (584 canales, sobre todo FAST/loops y locales).
- Al agregar canales nuevos a `channels.m3u` hay que extender
  `mapeo.json` para que puedan tener guía; el workflow no lo hace solo.
