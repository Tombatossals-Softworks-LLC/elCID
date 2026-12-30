# El Cid Campeador · Edición Leyenda

> En Vivar has dejado las puertas abiertas. ¿Quién ha de entrar?

Una aventura conversacional en castellano para **Commodore 64 y Commodore 128**. El rey te ha dado nueve días para dejar Castilla. En Burgos nadie se atreve a abrirte la puerta. Una niña de nueve años sale a tu encuentro. Por delante quedan diez lances, doce gestas y un cantar que recordará lo que hiciste con cada uno.

![El Cid ante el amanecer](docs/title.png) ![La puerta de Burgos](docs/room04.png)

[Vídeo de la partida](media/el-cid-burgos.mp4) · [Tema de portada](media/portada.mp3) · [Galería y material para la web](media/)

## Elige tu máquina

| Equipo | Juego | Arranque |
| --- | --- | --- |
| C64 con EasyFlash o VICE | **[Cartucho Leyenda](leyenda64.crt)** | Inserta el cartucho y reinicia. Las 40 ilustraciones están en el cartucho. |
| C64 con 1581 | [Disco D81](leyenda64.d81) | `LOAD"ELCID",8` y luego `RUN` |
| C128 nativo con 1581 | [Disco D81](leyenda128.d81) | En 40 columnas, `DLOAD"ELCID"` y luego `RUN` |
| C64 con 1541 | [Cara A](leyenda64-a.d64) · [Cara B](leyenda64-b.d64) | Arranca con A como en el C64 de arriba. |
| C128 nativo con 1571 | [Cara A](leyenda128-a.d64) · [Cara B](leyenda128-b.d64) | Arranca con A en 40 columnas. |

En GitHub abre el archivo elegido y pulsa **Download raw file**. Para jugar en VICE usa `x64sc` o `x128`. En disco, monta la imagen en la unidad 8. Con dos caras, cambia el disco cuando se te pida y pulsa **RETURN**. Con el cartucho solo necesitas un disco si vas a guardar partidas. Para conservar el CRT original puedes arrancar con `x64sc +easyflashcrtwrite -cartcrt leyenda64.crt`.

## Primeros pasos

En la portada pulsa **RETURN** para partir, **R** para recuperar una partida o **C** para ver los créditos. Escribe tus órdenes sin tildes, con N en lugar de Ñ. Prueba `LEE CARTA`, `MIRA CORNEJA` y `BAJA`. A Babieca no le hace mucha gracia que intentes montarlo a pelo.

| Orden | Acción |
| --- | --- |
| `N`, `S`, `E`, `O`, `SUBE`, `BAJA` | Sigue un rumbo de la franja azul. |
| `MIRA` o `M` | Vuelve a leer el lugar. Hay descripciones que cambian según tus actos. |
| `COGE LA SILLA`, `HABLA CON LA NINA` | Puedes intercalar artículos y preposiciones. |
| `COGE TODO` | Recoge cuanto haya a la vista. |
| `1`, `2` o `3` | En un lance, da la orden que lleva ese número. También puedes escribirla. |
| **F1** o `AYUDA` | Consulta los mandos. |
| **F3** o `I` | Mira qué llevas en la bolsa. |
| **F5** o `PISTA` | Pide una pista del lugar. |
| **F7** o `GESTAS` | Consulta las doce gestas. |
| `DESHAZ` | Deshaz el último paso. Tras una derrota, pulsa **R** para reintentarlo. |
| `MUSICA` | Activa o silencia la música y los efectos del SID. |
| `EFECTOS` | Quita o devuelve los destellos y sacudidas de los lances. |
| `CREDITOS` | Abre los créditos durante la partida. Con **RETURN** vuelves al mismo lugar. |
| `GRABA` y `RECUPERA` | Guarda o recupera una partida de la unidad 8. |

**Partidas.** Usa una copia con permiso de escritura. El archivo `GESTA` conserva una partida por disco y se reemplaza al guardar. Con dos caras, recupera en la misma cara donde grabaste. Con EasyFlash sirve un disco de datos en blanco. Las partidas de Leyenda y de la edición clásica funcionan por separado. Las que grabaste con una versión de Leyenda anterior a los lances no se pueden recuperar.

![Vivar](docs/room01.png) ![La glera del Arlanzón](docs/room07.png)

## Tres cantares, doce gestas

Recorre 32 lugares desde Vivar hasta el palenque de Carrión. La cartela cuenta los días que te quedan en Castilla y, desde el Duero, las lanzas que te siguen. Empiezas con 60. Cada error en el campo se lleva a algunos.

**Lances.** Contra Fariz y Galve, ante Valencia, frente al león o en las Cortes, el texto te dice qué está pasando y tú das una de tres órdenes. No hay dados. Quien lee el campo acierta. Un fallo cuesta ánimo y hombres, pero la historia sigue, y muchas derrotas se pueden volver a intentar. Alguna orden buena no aparece en la lista.

![Minaya, a pie y cercado](docs/lance-minaya.png) ![El cerco de Valencia, séptima luna](docs/lance-valencia.png)

**Gestas.** Son doce actos de honra y ninguno es obligatorio. Lo que haces en Burgos o en Alcocer vuelve mucho después. Unos te dan ánimo en una batalla. Otros cambian quién llega primero a Corpes. El cantar termina con uno de cinco títulos y un epílogo que cuenta qué fue de quienes se cruzaron contigo.

![Despedida en Cardeña](docs/room08.png) ![Cortes de Toledo](docs/room29.png)

<details>
<summary>Ver escenas avanzadas y solución completa</summary>

![El sueño en el Duero](docs/scene34.png) ![El león del alcázar](docs/scene35.png)

[Solución con las doce gestas](WALKTHROUGH-LEYENDA.txt) · [Galería de las 40 ilustraciones](docs/laminas.png) · [Última estrofa](docs/legend.png)

</details>

## El sonido del camino

Escucha cómo cambia el cantar al dejar Castilla. En Cardeña, una segunda cuerda responde a la melodía sobre el bordón. En la frontera suena el tambor. Al llegar a Levante, la música sigue el agua de las acequias. En los lances el tambor se echa al galope, o se queda en tres notas que no terminan de resolverse. Prueba `CANTA` o `BAILA` y escucha también los cascos de Babieca, el cierre de las arcas y las monedas de Raquel e Vidas.

![Camino de Burgos](docs/room02.png) ![Créditos](docs/credits.png)

**Tombatossals Softworks LLC**

Hecho por David Abellán, Ignacio Pineda y Pablo Huguet.

## Edición clásica

Se mantiene la aventura en BASIC con escenas PETSCII residentes, las nuevas reglas de progresión y el guardado corregido. Funciona con un solo D64 y los mismos comandos de carga. Conserva sus siete gestas y [su propia solución](WALKTHROUGH.txt). Los lances, los atajos de función, la opción de deshacer y el diario pertenecen a Leyenda.

- [C64, BASIC 2.0](elcid.d64)
- [C128, BASIC 7.0](elcid128.d64) · [PRG autónomo sin las láminas de disco](ELCID-128.PRG)

## Desarrollo

La [auditoría técnica](docs/AUDITORIA.md) reúne los hallazgos, las referencias, el mapa de memoria y los resultados de las pruebas. La [documentación de la versión anterior](https://github.com/Tombatossals-Softworks-LLC/elCID/blob/f498cc955f7daf972d9f05d763d38198208da5c2/README.md) conserva el historial de optimización del BASIC y la configuración de ROM para CI.

Leyenda se compila con Python 3.10 o posterior y [cc65](https://github.com/cc65/cc65/tree/02647328e9d19ca765c3b209f619b0320335f2f0) en PATH. El guion está en [`native/gesta.py`](native/gesta.py) y [`native/prosa.py`](native/prosa.py). Desde la raíz del repositorio, la primera orden crea los discos y el cartucho. La segunda, con Node 20 o posterior, los juega de principio a fin en un pequeño banco de pruebas que no necesita las ROM de Commodore.

```sh
python native/build.py . .local/debug
node native/tools/test.mjs .local/debug .
```

La edición clásica y las pruebas de emulación necesitan además las utilidades de [VICE](https://vice-emu.sourceforge.io/).

```sh
python build/verify.py
python build/playtest.py --deep
python build/vice_smoke.py --cart --full --out captures
python build/vice_smoke.py --native --full
python build/vice_smoke.py --sides --full
python build/vice_zero.py --target 128
```

Las pruebas de emulación requieren las ROM de sistema y unidad de disco de tu instalación. El repositorio no las distribuye. Añade `--ntsc` para probar ese estándar.

## Licencia

© 2026 Tombatossals Softworks LLC. [PolyForm Noncommercial 1.0.0](LICENSE). La configuración adaptada de cc65 conserva [su licencia](native/cc65-LICENSE). La aventura recrea episodios del *Cantar de mio Cid*, de autor anónimo, con diálogos propios y pasajes de dominio público.
