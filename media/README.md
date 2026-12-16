# El Cid Campeador · Material para la web

[Ver la partida de Vivar a Burgos](el-cid-burgos.mp4) · [Escuchar el tema de portada](portada.mp3) · [Abrir el índice de recursos](index.json)

![Perfil de Rodrigo con capa roja frente a una fortaleza al atardecer](ilustraciones/33-portada.png)

## Galería sin desenlaces

[![Rodrigo en su casa de Vivar](capturas/01-vivar.png)](capturas/01-vivar.png) [![El Cid cabalga hacia Burgos](capturas/02-camino-de-burgos.png)](capturas/02-camino-de-burgos.png)
[![La niña ante la puerta de Burgos](capturas/04-puerta-de-burgos.png)](capturas/04-puerta-de-burgos.png) [![La luna sobre el Arlanzón](capturas/07-arlanzon.png)](capturas/07-arlanzon.png)
[![Despedida de Jimena en Cardeña](capturas/08-cardena.png)](capturas/08-cardena.png) [![El Cid a caballo en el vado del Duero](capturas/11-duero.png)](capturas/11-duero.png)

## Archivos

| Recurso | Formato | Contenido |
| --- | --- | --- |
| [Capturas](capturas/) | PNG de 320 × 200 | Portada, créditos y once lugares del primer cantar en C64 PAL. |
| [Ilustraciones](ilustraciones/) | PNG de 320 × 128 | Doce láminas del VIC-II sin texto ni sprites, con la paleta de las capturas. |
| [Escenas avanzadas y finales](spoilers/) | PNG | Otras 28 capturas con sus 28 ilustraciones. Incluyen la derrota y los dos finales. |
| [De Vivar a Burgos](el-cid-burgos.mp4) | MP4 de 1280 × 800 a 25 fps | 48,68 segundos de juego con sonido SID, vídeo H.264, audio AAC y [capítulos WebVTT](capitulos.vtt). |
| [Tema de portada](portada.mp3) | MP3 mono de 44,1 kHz | Una vuelta del tema de apertura en el SID 6581. |

El [índice JSON](index.json) contiene rutas relativas a esta carpeta. Cada entrada de `scenes` incluye título, texto alternativo y captura. El campo `art` enlaza la lámina limpia cuando existe. Para la galería pública usa la selección ordenada de `highlights` o filtra por `spoiler === false`. La carpeta de desenlaces también es pública en GitHub.

Para conservar la nitidez de los píxeles, usa `image-rendering: pixelated` y mantén las proporciones originales. El vídeo se puede servir con estos archivos desde la raíz de la web.

```html
<video controls playsinline preload="metadata" width="1280" height="800"
       style="max-width:100%;height:auto" poster="media/capturas/33-portada.png">
  <source src="media/el-cid-burgos.mp4" type="video/mp4">
  <track kind="chapters" src="media/capitulos.vtt" srclang="es" label="Capítulos" default>
</video>
```

**El Cid Campeador · Edición Leyenda** para Commodore 64 y Commodore 128.

Hecho por David Abellán, Ignacio Pineda y Pablo Huguet. © 2026 Tombatossals Softworks LLC. [Licencia del repositorio](../LICENSE).
