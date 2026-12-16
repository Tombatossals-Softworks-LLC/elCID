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

## Decisiones de diseño

**Imagen.** Los mosaicos PETSCII clásicos ofrecen 80 × 20 posiciones. Un paisaje de Leyenda dispone de 320 × 128 puntos, 25,6 veces esa cantidad. La pantalla completa mide 320 × 200. Hay 16 filas de dibujo y nueve para la cartela, la respuesta, los rumbos, los objetos y la orden. La tipografía de 8 × 8 incluye vocales acentuadas, diéresis, eñe y signos de apertura. La orden `MIRA` recupera el texto del lugar. Veinte descripciones alternativas reflejan los cambios del mundo.

El [manual de gráficos de Commodore](https://www.commodore.ca/wp-content/uploads/2018/11/c64-programmers_reference_guide-03-programming_graphics.pdf#page=24) describe los dos modos bitmap. La [entrevista de 2018 sobre Eye of the Beholder](https://www.indieretronews.com/2018/07/eye-of-beholder-dungeon-crawling.html?m=0) cuenta cómo sus autores exploraron el multicolor con sprites. En la [entrevista de lanzamiento](https://fusionrgamer.com/eye-of-the-beholder-released-on-c64-c128/) detallan el tratamiento individual de los dibujos y el uso de EasyFlash. Para esta aventura se eligió alta resolución, que da precisión a ojos, manos y letras. Se trabajó con personajes y paisajes propios.

Cada [lámina binaria](../native/art) contiene 5.120 bytes de píxeles y 640 bytes de atributos. En cada celda de 8 × 8 hay dos tintas de las 16 del VIC-II. El [conversor](../native/tools/art.cjs) evalúa las 120 parejas posibles, da prioridad a la luminancia y regula el punteado según el contraste de cada píxel con sus cuatro vecinos. En cielos lisos, siluetas y detalles finos se reduce la trama. El VIC superpone hasta ocho sprites de detalle. Los reflejos, antorchas, aves, lluvia y partículas se animan sin escribir en el dibujo original. El [álbum](laminas.png) usa una paleta aproximada. Las imágenes del [manual](../README.md) salen de los fotogramas de VICE con su propia paleta.

**Memoria y almacenamiento.** El juego recompone la imagen en RAM bajo las ROM. La [documentación de VIC-II](https://codebase64.c64.org/doku.php?id=base:built_in_screen_modes) explica la relación entre cada bit y los dos tonos de la matriz. El [mapa del C128 de Ottis Cowper](https://www.devili.iki.fi/pub/Commodore/docs/books/Mapping_the_Commodore_128.pdf#page=49) y el [arranque de cc65](https://github.com/cc65/cc65/blob/02647328e9d19ca765c3b209f619b0320335f2f0/libsrc/c128/crt0.s) guiaron la separación entre programas, editor y bancos.

| Rango | Función |
| --- | --- |
| `$0801` en C64 o `$1C01` en C128 | Cargador y programa de la máquina correspondiente. |
| `$A400–$A7FF` | Pila de software de cc65. |
| `$A800–$BE7F` | Lámina de entrada, incluidas las parejas de colores. |
| `$BE80–$BEFF` | 48 bytes de movimiento y ocho siluetas de 8 × 10 puntos, 80 bytes en total para las siluetas. |
| `$C000–$C3FF` | Matriz de la pantalla y punteros a sprites. |
| `$C400–$C5FF` | Ocho formas de sprite rellenas hasta los 64 bytes de cada ranura. |
| `$E000–$F3FF` | Ilustración. |
| `$F400–$FEFF` | Texto. La última fila termina en la columna 31, con numeración desde cero. |
| `$1C00–$BCFF` del banco 1, solo C128 | Siete ranuras de caché con reemplazo de la menos usada recientemente. |

Las 40 imágenes ocupan 230.400 bytes. Con sus animaciones suman 235.520 bytes, en bloques de 5.888 bytes por escena. Un solo D64 no admite ese volumen. El D81 contiene toda la aventura. Las caras de D64 comparten el punto de paso en Levante, el título y la derrota. La versión C64 en cartucho sigue la [referencia de EasyFlash](https://skoe.de/easyflash/files/devdocs/EasyFlash-ProgRef.pdf#page=6) y el [formato CRT de VICE](https://vice-emu.sourceforge.io/vice_17.html). Contiene un arranque en ROMH, cinco bancos ROML de programa y 40 de ilustración. No se escribe en la memoria flash. El disco de datos de la unidad 8 sigue disponible.

**Texto y sonido.** La compresión de pares reduce el bloque narrativo de 21.764 a 12.574 bytes, incluido el diccionario y sin contar los punteros. Los tokens se expanden de forma iterativa. El generador verifica el ancho, las filas y la profundidad de expansión. El [SID](../native/sid.s) tiene diez secuencias, incluida la versión con coda del final legendario. La melodía alterna pulso y triángulo, con vibrato y notas ligadas. Una voz grave lleva el bordón. La tercera añade una respuesta a la octava o percusión y cede el sitio a 15 efectos de acción. La afinación usa tablas propias para PAL y NTSC. El reloj musical avanza a unos 50 Hz y los sprites se actualizan a unos 25 Hz, incluso al silenciar el sonido. Durante el acceso al disco el SID se silencia. Cuando la pieza continúa, conserva su posición.

**Adaptación.** Se conservan el destierro, las arcas, el león, la afrenta y las Cortes. Se ha tomado libertad con la cronología de Tizona, que aquí se encuentra antes de Búcar. Los diálogos son recreaciones con ecos del [*Poema del Cid*, edición de Tomás Antonio Sánchez, 1779](https://es.wikisource.org/wiki/Colecci%C3%B3n_de_poes%C3%ADas_castellanas_anteriores_al_siglo_XV/Tomo_I/Poema_del_Cid). Los versos del poema son de dominio público.

## Pruebas y límites

- **Edición clásica.** Las 14 comprobaciones de `build/verify.py` pasaron. El recorrido de profundidad 3 de `build/playtest.py --deep` examinó 45.565 estados. Alcanzó las 32 salas y disparó 91 de 91 reglas. Hubo cero divergencias en 13.363 órdenes reproducidas sobre el modelo de BASIC. El ensayo aleatorio añadió 599.047 órdenes en 5.000 sesiones. De 935 desvíos del camino, 784 permitieron seguir, 11 provocaron un final y 140 se recuperaron. No se hallaron bloqueos en ese conjunto. El modelo no sustituye a la emulación.
- **Leyenda en VICE 3.10.** C64 y C128 nativo, PAL y NTSC. Se hicieron recorridos de 107 órdenes por los D81, por las dos caras D64 con cambio en la unidad 8 y por el CRT de C64. Se comprobaron los créditos en portada, durante la partida y en la victoria, la muerte en Burgos, el reintento, el guardado, la recuperación, 7/7, la leyenda y la vuelta al título. También se alcanzó el final normal con 0/7 en las dos máquinas y con 5/7 en el C128.
- **Fotogramas.** El arnés compara 5.760 bytes de RAM por ilustración y los 40.960 píxeles visibles. También se verifican los 128 bytes de la animación y las ocho formas expandidas en RAM. Con sprites se admiten hasta 100 píxeles distintos si hay punteros válidos y ambos planos en RAM coinciden exactamente. Burgos tiene además las comprobaciones de posición y movimiento. El recorrido completo muestra 39 láminas. La victoria normal comprueba la restante.
- **Pruebas dirigidas.** En C128 se observaron 23 aciertos y 33 reemplazos de caché en un recorrido con reintento y restauración. En las dos máquinas se comprobó la restitución de objetos e indicadores tras deshacer acciones y recuperar partidas. El checksum descarta datos dañados antes de sustituir el estado en memoria.
- **Límites.** Las comprobaciones son en emulación. Queda por contrastar la experiencia en equipos físicos, especialmente el tiempo de lectura de una 1541 y el sonido de distintas revisiones SID. El C128 usa la salida VIC-II de 40 columnas. Las imágenes de disco deben poder escribirse para guardar. No se ha implementado migración de partidas antiguas.

## Reproducción

Las órdenes de compilación y prueba están en el [manual](../README.md#desarrollo). La compilación parte de las 40 láminas VIC-II finales, sin depender de un servicio externo. Para importar otras ilustraciones, el conversor opcional usa Node con `pngjs` 7. Acepta un PNG con dos columnas y cuatro filas de panorámicas y una página de 1 a 5, por ejemplo `node native/tools/art.cjs 1 portada.png`. Escribe ocho archivos VIC de esa página. Crea antes una copia si quieres conservarlos. El comando `node native/tools/art.cjs gallery docs/laminas.png` reconstruye el álbum.

Para comprobar la ruta de gloria ordinaria se puede ejecutar `python build/vice_zero.py --target 64` y repetir con `--target 128`. El [arnés de VICE](../build/vice_smoke.py) trabaja con copias temporales de los discos y del CRT. Se desactiva la escritura de EasyFlash al cerrar VICE para que una sesión antigua no sobrescriba un cartucho recién compilado. Usa los monitores locales de VICE para enviar teclas, observar memoria, capturar fotogramas y cambiar de cara. Las ROM y las partidas personales quedan fuera del repositorio.
