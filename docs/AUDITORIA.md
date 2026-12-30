# El Cid Campeador · Auditoría de las ediciones Leyenda y clásica

La revisión partió de [f498cc9](https://github.com/Tombatossals-Softworks-LLC/elCID/tree/f498cc955f7daf972d9f05d763d38198208da5c2). El objetivo fue conservar una aventura de texto jugable en castellano, con los tres cantares y desenlaces del juego, y dar a las ilustraciones suficiente resolución para contar parte de la historia.

![El Cid en Vivar](room01.png) ![La niña de Burgos](room04.png)

## Qué fallaba

| Hallazgo | Corrección y prueba |
| --- | --- |
| El BASIC recorría los índices 0 a 31 al grabar y recuperar una matriz cuyo último índice era 30. En Burgos se reproducía `BAD SUBSCRIPT ERROR IN 851`. | Un límite común para dimensionar, guardar y restaurar las 38 entradas actuales. En VICE se alteraron sala, inventario e indicadores antes de restaurarlos y comparar la RAM. |
| El jugador podía saltarse partes de la campaña y escalar Castejón sin esperar al alba. Fingir la retirada, ceñirse Tizona o mostrar la prueba en las Cortes podía carecer de consecuencia. | 91 reglas y 12 condiciones de paso. Se comprobaron tanto los rechazos como la ruta ganadora. Se puede terminar sin gestas. |
| El analizador interpretaba el artículo como nombre y varios textos no cabían en el área de respuesta. | Artículos y espacios opcionales. Pistas para 32 lugares. Pruebas de anchura por línea, alias y comandos como `HABLA CON LA NINA`. |
| Código del C128 clásico usaba temporalmente bytes del editor sin restituirlos. Su cálculo de memoria tokenizaba como BASIC 2.0. | Se preservan los bytes de trabajo del editor y se mide el programa con el dialecto de cada máquina. Los ficheros temporales y la invocación del intérprete funcionan en Windows. |
| El editor del C128 nativo reponía el modo de texto sobre el bitmap. En una primera compilación la línea inferior también modificaba el trampolín de interrupción en RAM. Al repetir guardados aparecía un bloqueo en `$FF17`. | Se reserva `$FF00–$FF3F`, se deja su matriz en negro y se configura `$D8` para conservar el modo. Se vigila la rutina de interrupción al mover al jugador. Pasaron 12 ciclos consecutivos de grabación, cambios y recuperación. |
| En la primera edición de Leyenda, las aves del camino de Burgos atravesaban a Rodrigo. Las llamas compartían una separación fija, ajena a los soportes. | La prueba de Burgos compara 30 fotogramas por lugar con la lámina base. El vuelo queda en el cielo, dentro de x = 91…154 e y = 5…19. Las llamas tienen pies independientes en (49, 71) y (274, 71). Se comprueba que ambas lucen y varían. |
| Había brillos en rostros, reflejos fuera del agua y pájaros en el interior del alcázar. | Se revisaron las trayectorias en las 40 láminas de las dos rutas. Cada una lleva su propio [guion de animación](../native/luces.py), con posiciones y fases medidas sobre los píxeles del VIC. |
| En el cartucho se observó una espera indefinida de la comunicación serie en el KERNAL del C64 durante `GRABA` o `RECUPERA`. | Se desactivan los sprites antes de la operación de disco para dejar libres los ciclos de DMA. En la prueba posterior se completaron diez rondas consecutivas en VICE con 1541 y una copia del disco. |

Los defectos de la última fila se encontraron al desarrollar Leyenda. La versión anterior representaba las escenas con caracteres.

## Los lances y las gestas

La primera Leyenda se veía bien, pero sus batallas se resolvían con una sola palabra y casi ninguna decisión dejaba huella. Esta versión conserva las 40 ilustraciones y cambia lo que ocurre delante de ellas. El guion nuevo está en [gesta.py](../native/gesta.py). La edición clásica no cambia.

| Decisión | De dónde viene |
| --- | --- |
| Diez lances de dos a cinco golpes. El texto muestra la situación y pide una de tres órdenes. El acierto depende sólo de leerla. | En [Pendragon](https://gamedeveloper.com/design/dreaming-spires-dynamic-narrative-layer-by-layer) cada asalto insinúa en prosa el siguiente. Su autor cuenta que quien se saltaba el texto creía que el combate era azar, así que aquí el indicio va en otro color y solo. |
| Un fallo cuesta ánimo y hombres y la historia continúa. Las cifras quedan en la cartela, fuera de la prosa. | La [reseña de Kerkerkruip](https://emshort.blog/2011/10/09/if-comp-2011-kerkerkruip/) de Emily Short señala lo que distrae mezclar números y narración. |
| Todas las muertes se anuncian antes. `R` y `DESHAZ` devuelven el paso anterior. No hay callejones sin salida. | La [escala de crueldad](https://www.ifwiki.org/Cruelty_scale) de Andrew Plotkin, [Why Adventure Games Suck](https://grumpygamer.com/why_adventure_games_suck) y [The Craft of Adventure](https://www.ifarchive.org/if-archive/info/Craft.Of.Adventure.txt). |
| Doce gestas optativas que vuelven más tarde como ánimo, como aliados o en el epílogo. Cinco títulos finales. | Las ramas se juntan enseguida y lo que cambia es el estado, uno de los [patrones de Sam Kabo Ashwell](https://heterogenoustasks.wordpress.com/2015/01/26/standard-patterns-in-choice-based-games/). |
| Los golpes salen del poema: Pero Bermúdez que no aguanta y se lanza con la enseña, el caballo de Minaya, las cinchas flojas de los francos, los ciento treinta jinetes de Minaya, el riepto. | [Transcripción del manuscrito](https://miocid.wlu.edu/), folios 14 a 37 y 63 a 74. |

La misma lámina se vuelve a pintar con otra luz. Hay seis paletas (natural, noche, sangre, recuerdo, ocaso y destello) que sólo sustituyen los pares de color de `$C000`. Cada escena aparece primero como dibujo a tinta y se ilumina fila a fila. En los lances los ocho sprites cambian de coreografía: una lluvia de flechas o el polvo de una carga. `EFECTOS` quita los destellos y la sacudida.

## Decisiones de diseño

**Imagen.** Los mosaicos PETSCII clásicos ofrecen 80 × 20 posiciones. Un paisaje de Leyenda dispone de 320 × 128 puntos, 25,6 veces esa cantidad. La pantalla completa mide 320 × 200. Hay 16 filas de dibujo y nueve para la cartela, la respuesta, los rumbos, los objetos y la orden. La tipografía de 8 × 8 incluye vocales acentuadas, diéresis, eñe y signos de apertura. La orden `MIRA` recupera el texto del lugar. Veintisiete descripciones alternativas reflejan los cambios del mundo.

El [manual de gráficos de Commodore](https://www.commodore.ca/wp-content/uploads/2018/11/c64-programmers_reference_guide-03-programming_graphics.pdf#page=24) describe los dos modos bitmap. La [entrevista de 2018 sobre Eye of the Beholder](https://www.indieretronews.com/2018/07/eye-of-beholder-dungeon-crawling.html?m=0) cuenta cómo sus autores exploraron el multicolor con sprites. En la [entrevista de lanzamiento](https://fusionrgamer.com/eye-of-the-beholder-released-on-c64-c128/) detallan el tratamiento individual de los dibujos y el uso de EasyFlash. Para esta aventura se eligió alta resolución, que da precisión a ojos, manos y letras. Se trabajó con personajes y paisajes propios.

Cada [lámina binaria](../native/art) contiene 5.120 bytes de píxeles y 640 bytes de atributos. En cada celda de 8 × 8 hay dos tintas de las 16 del VIC-II. El [conversor](../native/tools/art.cjs) evalúa las 120 parejas posibles, da prioridad a la luminancia y regula el punteado según el contraste de cada píxel con sus cuatro vecinos. En cielos lisos, siluetas y detalles finos se reduce la trama. El VIC superpone hasta ocho sprites de detalle. Los reflejos, antorchas, aves, lluvia y partículas se animan sin escribir en el dibujo original. El [álbum](laminas.png) usa una paleta aproximada. Las imágenes del [manual](../README.md) salen del banco de pruebas con la paleta de VICE.

**Memoria y almacenamiento.** El juego recompone la imagen en RAM bajo las ROM. La [documentación de VIC-II](https://codebase64.c64.org/doku.php?id=base:built_in_screen_modes) explica la relación entre cada bit y los dos tonos de la matriz. El [mapa del C128 de Ottis Cowper](https://www.devili.iki.fi/pub/Commodore/docs/books/Mapping_the_Commodore_128.pdf#page=49) y el [arranque de cc65](https://github.com/cc65/cc65/blob/02647328e9d19ca765c3b209f619b0320335f2f0/libsrc/c128/crt0.s) guiaron la separación entre programas, editor y bancos.

| Rango | Función |
| --- | --- |
| `$0400–$07FF` | La pantalla de texto del BASIC, que aquí está libre. Línea descomprimida y copias para `DESHAZ` y el disco. |
| `$0801` en C64 o `$1C01` en C128 | Cargador y programa de la máquina correspondiente. |
| `$66E5–$B9FF`, solo C64 | Textos comprimidos, a continuación del programa. |
| `$C600–$DFFF`, solo C64 | El resto de los textos, en parte bajo los registros de E/S. |
| `$BA00–$BBFF` en C64 o `$A400–$A7FF` en C128 | Pila de software de cc65. |
| `$A800–$BEFF`, solo C128 | Lámina de entrada. En el C64 el disco carga directamente en la pantalla. |
| `$BC00–$BE7F` | Parejas de colores originales de la lámina. Las paletas parten de ellas. |
| `$BE80–$BEFF` | 48 bytes de movimiento y ocho siluetas de 8 × 10 puntos, 80 bytes en total para las siluetas. |
| `$C000–$C3FF` | Matriz de la pantalla y punteros a sprites. |
| `$C400–$C5FF` | Ocho formas de sprite rellenas hasta los 64 bytes de cada ranura. |
| `$E000–$F3FF` | Ilustración. |
| `$F400–$FEFF` | Texto. La última fila termina en la columna 31, con numeración desde cero. |
| `$0400–$8DFF` del banco 1, solo C128 | Seis ranuras de caché con reemplazo de la menos usada recientemente. |
| `$8E00–$FEFF` del banco 1, solo C128 | Todos los textos comprimidos. |

Las 40 imágenes ocupan 230.400 bytes. Con sus animaciones suman 235.520 bytes, en bloques de 5.888 bytes por escena. Un solo D64 no admite ese volumen. El D81 contiene toda la aventura. La cara A de los D64 llega hasta la frontera y la B empieza en Levante. Las dos llevan la derrota, el sueño de Gabriel y las láminas del epílogo que hacen falta para no cambiar de disco a media historia. La versión C64 en cartucho sigue la [referencia de EasyFlash](https://skoe.de/easyflash/files/devdocs/EasyFlash-ProgRef.pdf#page=6) y el [formato CRT de VICE](https://vice-emu.sourceforge.io/vice_17.html). Contiene un arranque en ROMH, siete bancos ROML de programa y 40 de ilustración. No se escribe en la memoria flash. El disco de datos de la unidad 8 sigue disponible.

**Texto y sonido.** Los 665 mensajes suman 45.832 bytes y ocupan 25.387 con la compresión de pares, incluidos el diccionario y las longitudes. Un [estante](../native/vault.s) los guarda fuera del programa, que pide cada mensaje por su número. Los tokens se expanden de forma iterativa. El generador verifica el ancho, las filas y la profundidad de expansión. El [SID](../native/sid.s) tiene doce secuencias, incluidas la versión con coda del final legendario y dos para los lances. La melodía alterna pulso y triángulo, con vibrato y notas ligadas. Una voz grave lleva el bordón. La tercera añade una respuesta a la octava o percusión y cede el sitio a 21 efectos de acción. La afinación usa tablas propias para PAL y NTSC. El reloj musical avanza a unos 50 Hz y los sprites se actualizan a unos 25 Hz, incluso al silenciar el sonido. Durante el acceso al disco el SID se silencia. Cuando la pieza continúa, conserva su posición.

**Adaptación.** Se conservan el destierro, las arcas, el león, la afrenta y las Cortes. Se ha tomado libertad con la cronología de Tizona, que aquí se encuentra antes de Búcar. Su batalla reúne golpes de las dos defensas de Valencia, la de Yúcef y la de Búcar. Los diálogos son recreaciones con ecos del [*Poema del Cid*, edición de Tomás Antonio Sánchez, 1779](https://es.wikisource.org/wiki/Colecci%C3%B3n_de_poes%C3%ADas_castellanas_anteriores_al_siglo_XV/Tomo_I/Poema_del_Cid). Los versos del poema son de dominio público.

## Pruebas y límites

- **Leyenda con lances.** Las siete imágenes publicadas se juegan completas en un [banco de pruebas propio](../native/tools/machine.mjs), que ejecuta cada instrucción del 6502 y modela el ráster del VIC-II, la MMU del C128 y los bancos de EasyFlash. Es más estricto que la máquina en lo que toca a la memoria: leer una ROM por error, escribir fuera de lo que pertenece al juego o agotar la pila detiene la prueba. Hay 40 partidas en C64, C128 y cartucho, PAL y NTSC, por D81 y por las dos caras. Cubren la [ruta de las doce gestas](../WALKTHROUGH-LEYENDA.txt), la victoria sin ninguna, todas las muertes, el plazo vencido, `DESHAZ` tras cada orden, partidas dañadas, la unidad abierta y doce sesiones de teclas al azar. Desde el estado en que termina cada una de esas doce, un jugador automático llega a la victoria. Se leen en pantalla 640 de los 665 mensajes. La pila de C conserva 491 bytes libres en el C64 y 1.003 en el C128.
- **Lo que falta en esta versión.** No se ha pasado todavía por VICE ni por equipos físicos. El banco de pruebas no emula la unidad de disco ni produce sonido. El arnés de VICE se ha adaptado a los lances y se ha ejecutado contra el banco con un monitor simulado, no contra el emulador. El programa del C64 pasa a ocupar 192 bloques. En una 1541 sin acelerador se estiman unos dos minutos de carga inicial.

Los resultados que siguen son de la versión anterior de Leyenda y de la edición clásica, que no ha cambiado.

- **Edición clásica.** Las 14 comprobaciones de `build/verify.py` pasaron. El recorrido de profundidad 3 de `build/playtest.py --deep` examinó 45.565 estados. Alcanzó las 32 salas y disparó 91 de 91 reglas. Hubo cero divergencias en 13.363 órdenes reproducidas sobre el modelo de BASIC. El ensayo aleatorio añadió 599.047 órdenes en 5.000 sesiones. De 935 desvíos del camino, 784 permitieron seguir, 11 provocaron un final y 140 se recuperaron. No se hallaron bloqueos en ese conjunto. El modelo no sustituye a la emulación.
- **Leyenda en VICE 3.10.** C64 y C128 nativo, PAL y NTSC. Se hicieron recorridos de 107 órdenes por los D81, por las dos caras D64 con cambio en la unidad 8 y por el CRT de C64. Se comprobaron los créditos en portada, durante la partida y en la victoria, la muerte en Burgos, el reintento, el guardado, la recuperación, 7/7, la leyenda y la vuelta al título. También se alcanzó el final normal con 0/7 en las dos máquinas y con 5/7 en el C128.
- **Fotogramas.** El arnés compara 5.760 bytes de RAM por ilustración y los 40.960 píxeles visibles. También se verifican los 128 bytes de la animación y las ocho formas expandidas en RAM. Con sprites se admiten hasta 100 píxeles distintos si hay punteros válidos y ambos planos en RAM coinciden exactamente. Burgos tiene además las comprobaciones de posición y movimiento. El recorrido completo muestra 39 láminas. La victoria normal comprueba la restante.
- **Pruebas dirigidas.** En C128 se observaron 23 aciertos y 33 reemplazos de caché en un recorrido con reintento y restauración. En las dos máquinas se comprobó la restitución de objetos e indicadores tras deshacer acciones y recuperar partidas. El checksum descarta datos dañados antes de sustituir el estado en memoria.
- **Límites.** Aquellas comprobaciones fueron en emulación. Queda por contrastar la experiencia en equipos físicos, especialmente el tiempo de lectura de una 1541 y el sonido de distintas revisiones SID. El C128 usa la salida VIC-II de 40 columnas. Las imágenes de disco deben poder escribirse para guardar. No se ha implementado migración de partidas antiguas.

## Reproducción

Las órdenes de compilación y prueba están en el [manual](../README.md#desarrollo). `c1541` ya no hace falta para Leyenda. [disk.py](../native/disk.py) reproduce sus imágenes byte a byte. La compilación parte de las 40 láminas VIC-II finales, sin depender de un servicio externo. Para importar otras ilustraciones, el conversor opcional usa Node con `pngjs` 7. Acepta un PNG con dos columnas y cuatro filas de panorámicas y una página de 1 a 5, por ejemplo `node native/tools/art.cjs 1 portada.png`. Escribe ocho archivos VIC de esa página. Crea antes una copia si quieres conservarlos. El comando `node native/tools/art.cjs gallery docs/laminas.png` reconstruye el álbum.

Para comprobar en VICE la victoria sin gestas se puede ejecutar `python build/vice_zero.py --target 64` y repetir con `--target 128`. El [arnés de VICE](../build/vice_smoke.py) trabaja con copias temporales de los discos y del CRT. Se desactiva la escritura de EasyFlash al cerrar VICE para que una sesión antigua no sobrescriba un cartucho recién compilado. Usa los monitores locales de VICE para enviar teclas, observar memoria, capturar fotogramas y cambiar de cara. Las ROM y las partidas personales quedan fuera del repositorio.
