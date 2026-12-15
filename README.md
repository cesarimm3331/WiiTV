# WiiTV

**TV en vivo para Wii U** (homebrew, Aroma). WiiTV reproduce canales de TV en vivo por internet (HLS): el video va en la TV y la lista de canales con los controles en el GamePad. También funciona con Pro Controller y Wiimote.

Versión actual: **1.15** · **1.022 canales** en 26 grupos.

## Descarga

Paquete completo (app, plugin de actualización y archivos necesarios):

**https://www.mediafire.com/file/kraoer5ep22xynd/WiiTV+1.5.zip/file**

También puedes descargar solo `wiitv.wuhb` desde la última [release](https://github.com/cesarimm3331/WiiTV/releases).

## Instalación

1. Descarga el paquete completo y descomprímelo.
2. Pega las dos carpetas, **`wiiu`** y **`WiiTV`**, en la raíz de la SD.
3. Reinicia la consola y abre WiiTV.
4. Los canales, la guía de programación y las actualizaciones llegan desde **Ajustes → Buscar actualizaciones**.

### Actualización automática de la app

El paquete incluye el plugin `WiiTVActualizacion.wps` en `wiiu/environments/aroma/plugins/`. Con el plugin instalado, WiiTV descarga la versión nueva desde Ajustes y el cambio se aplica solo al salir al menú o reiniciar, sin sacar la SD.

## Funciones

- Guía de programación Ahora/Sigue en más de 200 canales, regenerada a diario
- Favoritos y canales recientes por perfil, con tu Mii
- Búsqueda de canales y barra de desplazamiento táctil
- Tema claro estilo menú de Wii U y tema oscuro
- Idiomas: español, inglés y portugués
- Selección de pista de audio y volumen en el reproductor
- Reconexión automática si un canal se corta
- Temporizador de apagado
- Logos de canales y sonidos de interfaz personalizables
- Actualizaciones de app, canales y guía desde Ajustes

## Controles

- **Lista de canales:** cruceta para moverte, **A** reproducir, **X** favorito, **L/R** cambiar de grupo, **+** buscar, **B** ajustes
- **Reproductor:** **B** volver, **A** espejo en GamePad, **arriba/abajo** volumen, **derecha** cambiar pista de audio

## Canales

1.022 canales en 26 grupos: España, Deportes, Películas, Música, Brasil, Series, Animación, Entretenimiento, México, Guatemala, Perú, Paraguay, Anime, Chile, Argentina, República Dominicana, Bolivia, Venezuela, Colombia, Honduras, Ecuador, Costa Rica, Noticias, Telenovelas, Nicaragua y El Salvador.

La lista se actualiza desde la app; no necesitas descargar nada a mano.

## ¿Un canal no funciona o la app falla?

Abre un issue o manda el archivo `live_log.txt` de `SD:/wiiTV/` junto con el nombre del canal. Con eso se puede diagnosticar.

## ¿Quieres sugerir un canal?

Manda nombre, país y el enlace `.m3u8` si lo tienes. Para que funcione en WiiTV debe ser TV en vivo en **H.264 + AAC**, sin DRM, sin token de sesión y de unos **3 Mbps o menos**.

## Compilar desde el código fuente

Con Docker y devkitPro/WUT:

```bash
docker run --rm -v "${PWD}:/project" wiitv-build bash scripts/build.sh
```

El resultado es `build/wiitv.wuhb`, que va en `SD:/wiiu/apps/`.

---

Hecho por César.
