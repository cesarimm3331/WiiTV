# WiiTV

**TV en vivo para Wii U** (homebrew, Aroma). WiiTV reproduce canales de TV en vivo por internet (HLS): el video va en la TV y la lista de canales con los controles en el GamePad. También funciona con Pro Controller y Wiimote.

Versión actual: **1.24** · **1.772 canales**.

## Descarga

### Si es tu primera vez

Descarga el **paquete completo** (app y archivos necesarios):

**https://www.mediafire.com/file/6zgschr7q2asiox/WiiTV+1.6.zip/file**

Después descarga el **`wiitv.wuhb` más reciente** desde la última [release](https://github.com/cesarimm3331/WiiTV/releases) y **reemplaza el `wiitv.wuhb` que viene en el paquete** por ese más reciente, antes de copiar todo a la SD. Así empiezas directamente con la versión actual.

### Si ya tienes WiiTV

Actualiza desde la app en **Ajustes → Buscar actualizaciones**: los canales y la guía llegan al momento, y la app nueva se descarga ahí mismo y se aplica renombrando el archivo en la SD, como indica la app.

## Instalación

1. Descarga el paquete completo y descomprímelo.
2. Reemplaza el `wiitv.wuhb` del paquete por el más reciente de la última release.
3. Pega las dos carpetas, **`wiiu`** y **`WiiTV`**, en la raíz de la SD.
4. Reinicia la consola y abre WiiTV.
5. Los canales, la guía de programación y las actualizaciones llegan desde **Ajustes → Buscar actualizaciones**.

## Funciones

- Menú principal de **carpetas por categoría con iconos**: entra a Series, Películas, Deportes y más sin buscar con L/R
- Audio **MP2/MP3** con desentrelazado: muchos canales latinos que antes no sonaban ahora funcionan
- Canales cifrados **AES-128**, como la parrilla de Roku (FILMEX, Crunchyroll, Sonic, ALF y más)
- Audio aparte (**EXT-X-MEDIA**) con elección de idioma y video **fMP4/CMAF**
- Guía de programación Ahora/Sigue en más de 200 canales, regenerada a diario
- Favoritos y canales recientes por perfil, con tu Mii
- Búsqueda de canales y barra de desplazamiento táctil
- Tema claro estilo menú de Wii U y tema oscuro
- Idiomas: español, inglés y portugués
- Selección de pista de audio y volumen en el reproductor
- Reconexión automática si un canal se corta
- Temporizador de apagado
- Logos de canales y sonidos de interfaz personalizables
- Canales y guía se actualizan desde Ajustes; la app se descarga desde Ajustes y se aplica renombrando el archivo en la SD

## Controles

- **Carpetas:** cruceta para moverte, **A** abrir categoría, **+** buscar, **B** ajustes
- **Lista de canales:** cruceta para moverte, **A** reproducir, **X** favorito, **L/R** cambiar de grupo, **+** buscar, **B** volver a carpetas
- **Reproductor:** **B** volver, **A** espejo en GamePad, **arriba/abajo** volumen, **derecha** cambiar pista de audio

## Canales

1.772 canales en grupos como España, Deportes, Películas, Música, Brasil, Series, Animación, Documentales, Entretenimiento, México, Guatemala, Perú, Paraguay, Anime, Chile, Argentina, República Dominicana, Bolivia, Venezuela, Colombia, Honduras, Ecuador, Costa Rica, Noticias, Telenovelas, Nicaragua y El Salvador, con tandas nuevas de Roku, MP2, fMP4 y canales FAST en español (A&E, AMC, MTV, History, NatGeo, Sony, Universal, Canela, Runtime, Pokémon LATAM, Cartoon Cartoons y más).

La lista se actualiza desde la app; no necesitas descargar nada a mano.

## ¿Un canal no funciona o la app falla?

Abre un issue o manda el archivo `live_log.txt` de `SD:/wiiTV/` junto con el nombre del canal. Con eso se puede diagnosticar.

## ¿Quieres sugerir un canal?

Manda nombre, país y el enlace `.m3u8` si lo tienes. Para que funcione en WiiTV debe ser TV en vivo en **H.264** con audio **AAC, MP2 o MP3** (también canales AES-128 y fMP4), sin DRM, sin token de sesión y de unos **3 Mbps o menos**.

## Contacto

Para cualquier información, mi Discord es **cesarimm**.

Servidor de Discord: https://discord.gg/9YqBEJhvh

---

Hecho por César.
