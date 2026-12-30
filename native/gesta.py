"""El Cid Campeador. Lo que la Edición Leyenda añade al guion común.

build/cidspec.py sigue siendo la fuente de la edición clásica. Aquí están los
lances (batallas, duelos y pleito), las doce gestas, las voces de la mesnada
y el epílogo. build.py mezcla ambos y comprueba anchos, filas y referencias.

La historia la canta alguien en la plaza de Burgos. Esa voz comenta los
errores, corrige las muertes y sólo al final dice quién es. No le pongas
género ni la llames juglar antes del último cuadro.
"""

# ---------------------------------------------------------------- vocabulario
# Códigos libres en cidspec: 7, 10, 13-19 y 59-63.
AGUANTA, TORNA, SALTA, CALLA, RIE, VENDE, PARLAMENTA, LANZA, ESCUDO = 7, 10, 13, 14, 15, 16, 17, 18, 19
AVANZA, EFECTOS, CORTA = 60, 61, 62
ATACA, ESPERA, FINGE, CONVIDA, DA, ENVIA, DOMA, SOCORRE, VE, HABLA = 26, 39, 27, 28, 8, 40, 45, 33, 5, 1

VERBS = {
    AGUANTA: "aguanta resiste quieto quietos firmes alto cubre cubrete para detente",
    TORNA: "torna vuelve gira revuelve rodea tornad volved",
    SALTA: "salta brinca",
    CALLA: "calla silencio acalla",
    RIE: "rie burla burlate",
    VENDE: "vende",
    PARLAMENTA: "parlamenta negocia pacta",
    LANZA: "lanza",
    ESCUDO: "escudo escudos",
    AVANZA: "avanza acercate adelante",
    EFECTOS: "efectos destellos",
    CORTA: "corta ataja",
    ATACA: "hiere mata golpea derrota embiste remata acomete feridlos",
    CONVIDA: "suelta libra perdonad",
    DOMA: "acaricia calma",
    ENVIA: "encarga",
    DA: "regala devuelve abona reparte paga",
    HABLA: "pregunta escucha lee examinar",
    VE: "sigue galopa persigue",
    2: "saca arranca",
    53: "brinda cata",
}
# Palabras que cidspec ya usa y que conservan allí su significado.
KEEP = {"suelta", "lee"}

MUNO, FELEZ, DEUDA, CORPES, DOTE, GARCIA, TODO, SKIP = 126, 127, 128, 129, 130, 131, 99, 98
NOUNS = {
    MUNO: "muno gustioz",
    FELEZ: "felez munoz sobrino primo",
    DEUDA: "deuda raquel vidas prestamistas prestamo",
    CORPES: "corpes robledo rastro",
    DOTE: "dote ajuar",
    GARCIA: "garcia ordonez asur",
    TODO: "todo todos",
    116: "albar",
    3: "babiecas potro",
    SKIP: "el la los las lo le les a al con un una unos de del en y por para mi mis tu sus su que se",
}

# --------------------------------------------------------------------- gestas
(NINA, CAUTIVOS, MINAYA, DEBT, FELEZ_SENT, COUNT, PROUD, GRACE, SOLD, MERCY, LAUGH, DOWRY, PLEA,
 PERO_WON, MARTIN_WON, MUNO_WON, SPARED, LATE, CARD2, CARD3, KEYS, CROSSED) = (
    38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 62)

DEEDS = [(22, "Moneda"), (NINA, "Niña"), (26, "Reliquia"), (24, "Gabriel"),
         (CAUTIVOS, "Cautivos"), (MINAYA, "Minaya"), (29, "Piedad"), (28, "Vianda"),
         (27, "Corona"), (DEBT, "Deuda"), (30, "León"), (FELEZ_SENT, "Félez")]

# Hombres que se unen con cada hito. Sin errores se llega a los números del
# Cantar: 60, 115, 300, 600, 3600 y 3970 (vv. 16, 291, 419, 674, 1265, 1717).
GAINS = {4: 55, 6: 60, 7: 240, 10: 200, 29: 100, 12: 2700, 14: 370, SOLD: 50}
ON_TIME, TOO_LATE, DEADLINE = 185, 85, 27

# --------------------------------------------------------------------- reglas
# (sala o 99, verbo, nombre, necesita, impide, objeto, activa, da, da2, quita, tipo, texto)
# Tipos: 1 muerte, 2 victoria, 3 cuesta hombres, 4 a Corpes, 5 a Valencia, 16+n lance n.
ANY = 99
def r(room, v, o, text, need=(), no=(), has=0, set=0, give=0, give2=0, take=0, kind=0):
    return dict(room=room, v=v, o=o, need=list(need), forbid=list(no), needi=has, setf=[set] if set else [],
                give=give, give2=give2, take=take, kind=kind, msg=text)

# Se consultan antes que las comunes.
FIRST = [
    r(4, DA, 1, 'Le echas tu manto por los hombros. Le llega hasta los pies. "Dios vos salve, Campeador." Corre a cerrar antes de que alguien la vea.',
      no=[NINA], has=1, set=NINA, take=1),
    r(4, DA, 6, 'Partes con ella el pan de Martín. Come sin quitarte los ojos de encima. "No os olvidaré, Cid." Y la puerta vuelve a cerrarse.',
      no=[NINA], has=6, set=NINA, take=6),
    r(4, HABLA, 102, 'La niña asoma los ojos por una rendija. Te mira como quien aprende algo de memoria.', need=[NINA]),
    r(5, 53, 7, 'Bebéis los dos del mismo odre. "Por las arcas", dice Martín. "Por quien no las abra", dices tú.', has=7),
    r(13, ATACA, 0, 'Con la cuerda salvas el muro. Minaya oye tu voz desde lo alto. ¡Castejón es tuya y todos los tuyos viven! Al este os espera el botín.',
      need=[32], no=[6], has=13, set=6),
    r(13, ATACA, 0, 'Sin cuerda no hay más entrada que el portillo. Pasáis de uno en uno, a espada. Castejón es tuya. Quince de los tuyos ya no lo verán.',
      need=[32], no=[6], set=6, kind=3),
    r(15, CONVIDA, 121, '"¿Descabezarlos? Nada ganaríamos." Mandas abrir los cepos. Un herrero te besa el hombro. "Señor, en mi casa se dirá vuestro nombre."',
      need=[7], no=[CAUTIVOS, SOLD], set=CAUTIVOS),
    r(15, VENDE, 121, 'Los mercaderes pagan bien. Con esa plata armas cincuenta lanzas más. Esta noche en Alcocer no canta nadie.',
      need=[7], no=[CAUTIVOS, SOLD], set=SOLD),
    r(15, HABLA, 121, 'Hombres, mujeres, un herrero con las manos quemadas. "¿Qué haréis con nosotros?" Puedes LIBERARLOS o VENDERLOS.',
      need=[7], no=[CAUTIVOS, SOLD]),
    r(17, CONVIDA, 118, 'Le ofreces paz. "¿Con un desterrado? ¡Ahora sabrá a quién deshonra!" Se cala el yelmo. Habrá que vencerlo antes de sentarlo a la mesa.',
      no=[COUNT]),
    r(17, CONVIDA, 118, '"Comed, conde, deste pan e beved deste vino." Un día. Dos. Ni lo mira, pero le suenan las tripas. Convídalo otra vez y ofrécele algo mejor que pan.',
      need=[COUNT], no=[PROUD], set=PROUD),
    r(17, ATACA, 0, 'Ya está preso. Ahora toca darle de comer. CONVIDA CONDE.', need=[COUNT], no=[9]),
    r(22, CALLA, 0, '"¡No haya burlas en mi casa!" Las risas se cortan. Los infantes no te dan las gracias. Te miran como se mira una deuda.',
      need=[30], no=[MERCY, LAUGH], set=MERCY),
    r(22, RIE, 0, 'Ríes, y contigo la corte entera. Fernando se sacude las rodillas sin alzar la vista. Esa risa se la cobrarán a otras.',
      need=[30], no=[MERCY, LAUGH], set=LAUGH),
    r(29, 35, DOTE, '"Tres mil marcos les di en Valencia." Palidecen. Ya no los tienen. Pagan en mulas, en caballos y en espadas prestadas. La sala empieza a mirarlos de otro modo.',
      need=[19], no=[DOWRY], set=DOWRY),
    r(29, HABLA, GARCIA, 'García Ordóñez habla alto para que lo oigas. "¡Qué barba tan luenga! Da miedo a la corte." No recuerda que en Cabra le mesaste la suya.'),
    r(30, SOCORRE, 123, 'Félez les ha dado ya de beber en su sombrero nuevo. "¡Primas, primas!" Elvira abre los ojos. Sol te busca la mano. Vivirán. Y verán justicia.',
      need=[17, FELEZ_SENT], no=[18], set=18),
    r(30, DA, 123, 'Das de beber a tus hijas. La primera palabra de Elvira es "Sol". Su hermana le responde. Están a salvo.',
      need=[17], no=[18], has=27, set=18, take=27),
]
# Después de las comunes. La primera que encaja gana.
LAST = [
    r(ANY, DA, DEUDA, 'Cargas una mula con seiscientos marcos, y cien más por la espera. Martín parte a Burgos. "¿Y las arcas, Cid?" "Que no las abran nunca."',
      need=[12], no=[DEBT], set=DEBT),
    r(ANY, ENVIA, DEUDA, 'Cargas una mula con seiscientos marcos, y cien más por la espera. Martín parte a Burgos. "¿Y las arcas, Cid?" "Que no las abran nunca."',
      need=[12], no=[DEBT], set=DEBT),
    r(ANY, DA, DEUDA, 'La deuda está pagada. Duermes algo mejor.', need=[DEBT]),
    r(ANY, DA, DEUDA, 'Aún no tienes con qué pagar. Valencia y su tesoro quedan lejos.', need=[25]),
    r(ANY, ENVIA, FELEZ, '"Id tras ellas, sobrino, y que nadie os vea." Félez Muñoz no pregunta. Ya tenía ensillado el caballo.',
      need=[17], no=[FELEZ_SENT, 18], set=FELEZ_SENT),
    r(ANY, VE, CORPES, '"¡A Corpes!" Babieca sale antes de que acabes de decirlo. Dos días sin quitarle la silla. Al fondo, un monte de robles que tapan el cielo.',
      need=[17], no=[18], kind=4),
    # Conversación. Lo que cuentan aquí decide el pleito de Toledo.
    r(ANY, HABLA, 117, 'Pero mira a los lados. "Fernando huyó de un moro en la playa. Lo maté yo y le di el caballo. Que quede entre nos."', need=[15]),
    r(ANY, HABLA, 117, 'Pero Bermúdez abre la boca, la cierra, señala el pendón y asiente. Pero Mudo, le llaman. No por falta de cosas que decir.', need=[CROSSED]),
    r(ANY, HABLA, 103, '"¿Diego? Tras la viga del lagar lo hallé yo, con el brial perdido", ríe Martín. "Y aún jura que buscaba al león."', need=[30]),
    r(ANY, HABLA, 103, '"Si vuelvo a Burgos me cuelgan", dice Martín Antolínez. "Así que habrá que ganar, Cid."', need=[CROSSED]),
    r(ANY, HABLA, MUNO, '"Ese Asur González almuerza antes de rezar", dice Muño Gustioz. "Y luego va dando la paz con el aliento."', need=[17]),
    r(ANY, HABLA, MUNO, 'Muño Gustioz se crió en tu casa. Habla poco, oye todo y no se le olvida nada.', need=[CROSSED]),
    r(ANY, HABLA, 116, '"Vuestro brazo derecho sigue pegado al hombro", dice Minaya, y te enseña la cicatriz. "Gracias a vos."', need=[MINAYA]),
    r(ANY, HABLA, 116, '"Aún todos estos duelos en gozo se tornarán", dice Minaya. Lo dice cada mañana. Alguna acertará.', need=[CROSSED]),
    r(ANY, HABLA, FELEZ, 'Félez Muñoz no aparta la vista del camino. "No me gusta cómo miran a mis primas. Mandadme tras ellas."', need=[17], no=[FELEZ_SENT]),
    r(ANY, HABLA, 106, 'Jimena te toma la mano. "Cuando pase todo esto, Rodrigo, quiero un huerto. Sólo eso."', need=[14]),
    r(ANY, HABLA, 123, '"Padre, contadnos otra vez lo del ángel." Elvira se sabe el cuento. Sol, además, los gestos.', need=[14], no=[17]),
    r(ANY, HABLA, 112, 'Don Jerónimo afila la espada con el salterio abierto. "Lo uno no quita lo otro, hijo."', need=[12]),
    r(ANY, HABLA, 3, 'Babieca resopla. Si supiera hablar no diría más.', need=[5]),
]
# Cambios sobre las reglas comunes, por su texto clásico (basta el principio).
CHANGES = {
    'echas la cuerda y escalas': None,
    'vences al conde. tomas': dict(kind=18, setf=[], give=0),
    'el conde rehusa el pan': dict(need=[PROUD]),
    'tu ensena cruza el campo': dict(kind=17, setf=[], give=0),
    'pasan los meses': dict(kind=19, setf=[]),
    'tornate, bucar!': dict(kind=20, setf=[], give=0, give2=0),
    'le tomas la melena': dict(kind=22, setf=[]),
    'retas a los infantes': dict(kind=23, setf=[]),
    'pero vence a fernando': dict(kind=24, setf=[]),
    'elvira y sol se casan': dict(kind=5),
    'demasiados guardias': dict(kind=3),
}

# --------------------------------------------------------------------- lances
# Cada orden acepta dos códigos además de su número. Un golpe tiene una o dos
# versiones: (lo que se ve, orden acertada, si aciertas, si fallas).
# Cada fallo gasta ánimo (nerve, más uno por cada gesta de bonus) y sólo se
# pierde al agotarlo. last dice qué pasa si se falla el último golpe con ánimo
# de sobra: SEGUIR adelante, REPETIR el golpe o elegir LIBRE, sin castigo.
SEGUIR, REPETIR, LIBRE = 0, 1, 2
# Lo que no diga cada lance. sounds: acierto y fallo. on: pase lo que pase,
# sigue el lance next. moods: tinte de la lámina en cada golpe (MOODS, cid.c).
LANCE = dict(last=SEGUIR, bonus=(0, 0), show=0, sounds=(19, 20), blood=0, win=0, always=0,
             give=0, give2=0, next=0, on=0, moods=(0,))
def key(code):
    """En un lance un objeto se numera a partir de 160 para no chocar con un verbo."""
    return code + 160 if isinstance(code, Item) else code
class Item(int): pass
BATTLE = (("CARGA", ATACA, AVANZA), ("AGUANTA", AGUANTA, ESPERA), ("TORNA", TORNA, FINGE))
DUEL = (("LANZA", LANZA, 0), ("ESCUDO", ESCUDO, AGUANTA), ("ESPADA", Item(21), Item(17)))
LANCES = [
  dict(name="Lid contra Fariz y Galve", last=REPETIR, orders=BATTLE, nerve=3, bonus=(24, 0), song=11, show=1, blood=1,
    win=8, give=22, moods=(0, 0, 2, 2, 4),
    intro='Suenan los atambores. Tres mil lanzas contra seiscientas. Los tuyos te miran a ti. Lee el campo y da la orden que pide cada lance.',
    beats=[
      [('Vienen al paso, muy lejos aún. Si picáis ahora llegaréis con los caballos sin aliento.', 1,
        '"¡Quedas sed, mesnadas!" Nadie se mueve. El miedo cambia de bando.',
        'Salís antes de tiempo. Los caballos llegan rotos a las lanzas.'),
       ('El cielo silba. Una nube de flechas sube de las filas de Galve y empieza a caer.', 1,
        'Seiscientos escudos se cierran sobre seiscientas cabezas. Llueve hierro.',
        'Os coge al descubierto. Las flechas no entienden de pendones.')],
      [('¡Pero Bermúdez no puede más! Pica espuelas y se hunde solo, con tu enseña, entre tres mil lanzas.', 0,
        '"¡Feridlos, cavalleros! ¡Yo so Ruy Díaz, el Cid Campeador de Bivar!"',
        'Dudas. El pendón verde se inclina y el corazón de los tuyos con él.')],
      [('Habéis roto la haz de parte a parte. A vuestra espalda las filas empiezan a cerrarse.', 2,
        'Volvéis grupas por donde entrasteis. Otros trescientos caen a la tornada.',
        'Seguís de frente. Al mirar atrás ya no hay por dónde volver.'),
       ('Galve huye demasiado despacio. Os mira, os llama. Entre las jaras relumbran arcos tensos.', 1,
        'No muerdes el anzuelo. Los arqueros de la jara se quedan sin caza.',
        'Lo seguís hasta la jara. Allí se levantan cien arcos a la vez.')],
      [('A Minaya le han matado el caballo. Pelea a pie, rota la lanza, roja la espada hasta el codo. Lo están cercando.', 0,
        'Abrís el cerco a golpes. Minaya sale por su pie. Cojeará siempre.',
        'Llegáis tarde. Minaya vive, pero ese brazo no volverá a ser el mismo.')],
      [('Dos golpes yerras a Fariz. El tercero le corre loriga abajo. Vuelve la rienda. Su gente duda.', 0,
        '¡En alcance! Legua tras legua de polvo, hasta las puertas de Calatayud.',
        'Les das un respiro. Se rehacen y romperlos otra vez cuesta sangre.')],
    ],
    won='Se posa el polvo. Tantos buenos caballos sin sus dueños andar. Ganas el alfanje de Fariz. Vuelve a la frontera y envía las parias al rey.',
    lost='Tocan a recoger. Volvéis a Alcocer con los heridos en los arzones. Fariz y Galve siguen en el llano. Cuando los tuyos te sigan, ATACA.'),

  dict(name="Lid en el pinar de Tévar", last=REPETIR, orders=BATTLE, nerve=3, bonus=(MINAYA, 0), song=11, show=2, blood=1,
    win=COUNT, moods=(0, 0, 4),
    intro='"Nada vuestro llevo, conde. Dejadme ir en paz." "¡Ahora sabrá el salido a quién deshonra!" Los francos de Berenguer bajan ya la cuesta.',
    beats=[
      [('Bajan en calzas, en sillas de carrera con las cinchas flojas. Aún van cuesta abajo, sin orden.', 0,
        'Los topáis en la ladera. Por uno que herís, tres sillas quedan vacías.',
        'Los dejáis llegar al llano. Allí tanto vale un caballo como otro.'),
       ('Se frenan en el último repecho. Un silencio. Arriba, entre los pinos, crujen ballestas.', 1,
        'Os pegáis a los troncos. Los virotes se clavan en la resina.',
        'Subís de frente contra las ballestas. El pinar huele a sangre.')],
      [('El conde parte su gente en dos. Una mitad rodea el pinar y os busca la espalda.', 2,
        'Cuando salen de entre los pinos, ya los estáis mirando a la cara.',
        'Os entran por la zaga. Peleáis en redondo, a codazos.')],
      [('Berenguer se queda solo con su seña. Colada le brilla en la mano, pero mira hacia Barcelona.', 0,
        'Le coges la rienda antes que la espada. "Preso sois, don conde."',
        'Se escurre entre los pinos. Cercarlo otra vez cuesta media mañana.')],
    ],
    won='Lo sientas en tu tienda y mandas poner manteles. El conde se cruza de brazos. "No comeré un bocado por cuanto hay en toda España." CONVIDA CONDE.',
    lost='Os echan del pinar. La hueste se junta en el arroyo, escupiendo polvo. El conde sigue ahí arriba. ATACA cuando quieras.'),

  dict(name="Cerco de Valencia", orders=(("ESPERA", ESPERA, AGUANTA), ("ASALTA", ATACA, AVANZA), ("PARLAMENTA", PARLAMENTA, CONVIDA)),
    nerve=2, bonus=(28, CAUTIVOS), song=11, blood=1, moods=(0, 2, 1, 4), win=12, sounds=(12, 20),
    intro='Cortas las huertas y cierras los caminos. Nadie entra, nadie sale. Aquí no manda la prisa. Cada luna, una orden.',
    beats=[
      [('Primera luna. Las torres rebosan de arqueros. Desde arriba se ríen y os tiran pan duro.', 0,
        'Si tiran el pan es que aún les sobra. Ya dejarán de tirarlo.',
        'Las escalas son cortas y las torres altas. Bajan menos de los que suben.'),
       ('Primera luna. Un desertor jura que esta noche dejarán abierta una puerta. No te mira a los ojos.', 0,
        'No vas. Al alba, tras la puerta abierta, se ven doscientas lanzas.',
        'Era celada. La puerta se cierra con muchos de los tuyos dentro.')],
      [('Quinta luna. El rey de Sevilla trae treinta mil a romper el cerco. Planta sus tiendas de espaldas al Júcar.', 1,
        'Caéis sobre ellos con las tiendas a medio plantar. Beben Júcar sin sed.',
        'Les dejáis fortificarse. Cuesta tres días lo que costaba una mañana.')],
      [('Séptima luna. Barro y fiebre. Los tuyos murmuran. Hace días que nadie canta en las torres.', 0,
        'Repartes tu propia ración, tienda por tienda. Nadie vuelve a murmurar.',
        'Es cansancio, no ocasión, y el muro lo sabe. Volvéis en parihuelas.')],
      [('Novena luna. Se abre un postigo. Sale un anciano solo, descalzo, con las llaves sobre un cojín.', 2,
        '"Quedaréis en vuestras casas, con vuestra ley." Tarda en creerlo.',
        'El viejo vuelve dentro con las llaves. Entráis a espada en lo que se os daba.')],
    ],
    won='Una mañana amanece tu enseña verde en la torre más alta. Abajo empieza a oler a pan. ¡Valencia es tuya, Campeador! El alcázar está al este.',
    lost='El hambre ha entrado antes en tu real que en la ciudad. Levantáis las tiendas y las plantáis una legua más atrás. ATACA para volver al cerco.'),

  dict(name="Lid contra Búcar", orders=BATTLE, nerve=2, bonus=(28, MINAYA), song=11, show=1, blood=1, next=5, moods=(0, 0, 0, 2),
    intro='Cincuenta mil tiendas. Jimena y tus hijas miran desde el alcázar. "¡Que vean con los ojos cómo se gana el pan!" El obispo pide el primer golpe.',
    beats=[
      [('Don Jerónimo sale solo. Dos con la lanza, cinco con la espada. Ya no se le ve entre tanto turbante.', 0,
        'Babieca entra en la haz como la reja en tierra blanda. ¡El obispo ríe!',
        'Miráis cómo se cierra el corro. Lo sacáis vivo. Él dirá que fue Dios.')],
      [('Minaya ha salido de noche con ciento treinta y ya está a la espalda de Búcar. Falta que Búcar os mire sólo a vosotros.', 1,
        'Se os echan encima todos a una. Entonces les entra Minaya por la zaga.',
        'Os movéis demasiado pronto. Minaya tiene que abrirse camino solo.')],
      [('Por el palmeral asoman jinetes frescos. Han dado la vuelta y os buscan la espalda.', 2,
        'Los recibís de cara. "Yo los conté dos veces", dice Minaya.',
        'Os parten por la mitad. Cada mitad pelea sin ver a la otra.'),
       ('Delante de las tiendas la arena está removida y cubierta de cañas. No canta ni un pájaro.', 1,
        'Frenáis al borde del foso. Son los suyos quienes caen al salir a buscaros.',
        'La primera fila desaparece en el foso. Lo peor es oírlo.')],
      [('Fernando de Carrión, venido a ver la guerra, huye de un solo moro. Saltan las cuerdas de las tiendas. El real se hunde.', 0,
        'Pero mata al moro y da el caballo a Fernando. "Decid que fuisteis vos."',
        'El desorden os alcanza también a vosotros. Fernando cuenta ya su hazaña.')],
    ],
    won='El real se viene abajo como una vela rota. Un jinete solo rompe hacia las barcas en un caballo que vuela. ¡Es Búcar!',
    lost='La marea os echa contra las murallas. Valencia abre, os traga y vuelve a cerrar. Búcar sigue en la playa. Al alba, VENCE BÚCAR.'),

  dict(name="En alcance de Búcar", last=REPETIR, orders=(("CORTA", CORTA, TORNA), ("SALTA", SALTA, 0), ("HIERE", ATACA, 0)),
    nerve=2, song=12, show=2, always=15, give=23, give2=24, sounds=(21, 20), moods=(4, 4, 4),
    intro='"¡Acá torna, Búcar! ¡Saludarnos hemos los dos y tajaremos amistad!" "¡Confonda Dios tal amistad! ¡No me alcanzarás hasta dentro en la mar!"',
    beats=[
      [('Una tienda caída cruza el camino. Búcar la rodea. Babieca endereza las orejas.', 1,
        'Un latido entero sin oír cascos. Ya le ves lo blanco de los ojos.',
        'Rodeas tú también. La ventaja sigue siendo suya.'),
       ('Una acequia abierta de lado a lado. El caballo de Búcar la pasa volando.', 1,
        'Babieca ni la mira. Cae al otro lado y sigue como si nada.',
        'Buscas el vado. Búcar no lo ha necesitado.')],
      [('Tuerce hacia las barcas siguiendo la orilla. La playa hace allí un gran recodo.', 0,
        'Cruzas por la arena mojada. Al enderezar, te encuentra a su lado.',
        'Le sigues las huellas una por una. Él elige el camino.')],
      [('Tres brazas de agua. Su caballo tropieza en la espuma. Búcar levanta el brazo para cubrirse.', 2,
        'Un solo golpe. Las piedras del yelmo saltan al mar una a una.',
        'El golpe se pierde en una ola. La sal te ciega.')],
    ],
    won='Cae Búcar a tres brazas del mar. Tuyos son su cimitarra y su pabellón. ¡Valencia está a salvo! Llévale los dones a Alfonso.',
    lost='Una barca recoge a Búcar con el agua al pecho. Se va sin reino y sin hueste. Valencia está a salvo. No tienes dones para Alfonso, pero sí rodillas. BESA REY.'),

  dict(name="El león anda suelto", last=REPETIR, orders=(("DOMA", DOMA, 2), ("QUIETO", AGUANTA, ESPERA), ("AVANZA", AVANZA, VE)),
    nerve=2, song=12, win=30, sounds=(6, 11), moods=(4, 4, 0),
    intro='Despiertas en el escaño. Los tuyos te rodean con los mantos al brazo. Por debajo asoman las botas de Fernando. El león te mira.',
    beats=[
      [('Azota las losas con la cola y enseña los dientes. Está a un paso de saltar.', 1,
        'Ni respiras. La cola deja de golpear.',
        'Te mueves. El rugido apaga las velas. Tienes que echarte atrás.'),
       ('Diego huye al lagar gritando "¡No veré Carrión!". El león se tensa con cada grito.', 1,
        'Nadie más corre. La fiera se aburre del ruido.',
        'Te mueves a la vez que Diego. Un zarpazo te abre la manga.')],
      [('Bosteza. Vuelve la cabeza hacia la luz del mirador y te da el costado.', 2,
        'Manto al cuello, manos vacías, cruzas la sala. Sólo se oyen tus pasos.',
        'Dejas pasar el momento. Vuelve a clavarte los ojos.')],
      [('Lo tienes a un brazo. Te huele la mano. Muy despacio, baja la cabeza.', 0,
        'Hundes los dedos en la melena. Debajo late algo como un tambor.',
        'Se te queda la mano en el aire. Gruñe por lo bajo.')],
    ],
    won='El león te sigue hasta la jaula como un perro viejo. Los infantes salen de sus escondites, blancos de cal y de miedo. La corte rompe a reír. ¿RÍES o mandas CALLAR?',
    lost='Los tuyos te cubren con sus mantos. El león vuelve a pasear entre las columnas. Cuando recobres el aliento, DOMA LEÓN.'),

  dict(name="Riepto en las Cortes", orders=(("MUÑO", MUNO, 0), ("PERO", 117, 0), ("MARTÍN", 103, 0)),
    nerve=2, bonus=(DOWRY, 0), song=12, win=PLEA, always=35, sounds=(12, 4),
    intro='Se ponen en pie los de Carrión. Aquí no se pelea con hierro. A cada mentira, una verdad. ¿Quién de los tuyos la vio con sus ojos?',
    beats=[
      [('Fernando: "De condes venimos. ¡Más valemos sin ellas! Y yo maté a un moro en la playa, ante todos."', 1,
        'Pero, el mudo, habla: "¡El moro era mío! ¡Lengua sin manos! ¿Cuémo osas fablar?"',
        'Tu hombre no estaba allí, y se le nota. Fernando sonríe a la corte.')],
      [('Diego: "Honra nos da dejarlas. ¿Quién ha visto nunca el miedo en un infante de Carrión?"', 2,
        '"El león lo vio. Tras la viga del lagar te metiste. Aquel brial no lo vistes más."',
        'Nadie contesta a tiempo. Diego se quita una mota del manto.')],
      [('Entra Asur González, colorado, arrastrando el armiño: "¡Vuelva el Cid a Ubierna a picar sus molinos!"', 0,
        '"¡Calla, alevoso! Antes almuerzas que rezas, y a quien das la paz lo tumbas."',
        'Ríen los bancos de Carrión. El insulto se queda flotando en la sala.')],
    ],
    won='Callan los de Carrión. Alfonso se levanta. "¡Oídlo todos! Lidiarán tres por tres, y la verdad va con vos, Rodrigo." El palenque está arriba. SUBE.',
    lost='"Basta", dice el rey. "Que hablen las lanzas." Tendrás tu lid, pero los de Carrión salen con la cabeza alta. El palenque está arriba. SUBE.'),

  dict(name="Pero contra Fernando", last=REPETIR, orders=DUEL, nerve=1, bonus=(PLEA, 26), song=11, show=2, win=PERO_WON, next=9, on=1,
    intro='Los fieles señalan los mojones y parten el sol. Quien salga del cerco pierde. Pero Bermúdez embraza el escudo y te mira. Tú mandas.',
    beats=[
      [('Fernando pica primero. Trae la lanza baja, derecha al corazón de Pero.', 1,
        'La punta pasa el escudo y no halla carne. El asta se parte por dos sitios.',
        'Pero encaja el golpe en el hombro. Sigue en la silla, no sabes cómo.')],
      [('Fernando se queda con medio palo en la mano y el pecho descubierto.', 0,
        'Dos mallas ceden, la tercera aguanta. Escupe sangre y se agarra a las crines.',
        'Le das tiempo a tirar el palo roto y a cubrirse.')],
      [('Otro encontronazo. Fernando da en tierra y busca a gatas su espada. Pero se apea sin prisa.', 2,
        'Sale Tizona. Fernando la conoce. Antes del golpe grita: "¡Vencido soy!"',
        'La lanza se clava en el suelo. Fernando ya está de pie.')],
    ],
    won='Primera lid, tuya. Los fieles se llevan a Fernando. Pero Bermúdez, que ya dijo cuanto tenía que decir, vuelve a callar.',
    lost='Pero cae y no se levanta. Respira. La primera lid es de Carrión. Alfonso aparta la vista.'),

  dict(name="Martín contra Diego", orders=DUEL, nerve=1, bonus=(PLEA, 0), song=11, show=2, win=MARTIN_WON, next=10, on=1,
    intro='Martín Antolínez besa el pomo de Colada. "Podréis oír de muertos, Cid, mas de vencidos no."',
    beats=[
      [('Chocan. Se quiebran las dos lanzas a la vez. Llueven astillas. Los caballos se cruzan.', 2,
        'Colada alumbra el campo. Vuelan el yelmo, la cofia y medio pelo de Diego.',
        'Te quedas mirando los pedazos. Diego gana un aliento que no merece.')],
      [('Diego lleva la espada en la mano y no la usa. De pronto la deja caer a ciegas, con los ojos cerrados.', 1,
        'Resbala en el escudo. Martín le contesta de plano, como a un crío.',
        'También a ciegas se corta. A Martín le sangra una ceja.')],
    ],
    won='"¡Valme, Dios, líbrame desta espada!" Diego vuelve riendas y sale solo de los mojones. Martín saluda a una tribuna que se ha puesto en pie.',
    lost='Martín pierde un estribo y su caballo pisa fuera del mojón. Los fieles bajan la vara. Lid para Carrión.'),

  dict(name="Muño contra Asur", last=LIBRE, orders=(DUEL[0], DUEL[1], ("PERDONA", CONVIDA, 0)), nerve=1, bonus=(PLEA, 0), song=11, show=2,
    win=MUNO_WON,
    intro='Asur González no es como los otros. Es fuerte, es bravo y ha almorzado bien. Muño Gustioz se santigua despacio.',
    beats=[
      [('Asur carga como un toro. El suelo lo nota antes que tú.', 1,
        'Le pasa escudo y loriga, pero la carne no. Muño ni parpadea.',
        'El choque levanta a Muño de la silla. Se agarra a las crines.')],
      [('Tras el golpe, Asur se va de bruces sobre el cuello del caballo. El escudo le cuelga.', 0,
        'La lanza entra por la bloca y asoma por la espalda, con pendón y todo.',
        'El caballo de Asur os aparta a empellones. Pasó la ocasión.')],
      [('Asur, en tierra. Muño tiene la lanza sobre su cara. Desde la tribuna, un padre: "¡No lo firáis, por Dios!"', 2,
        'Muño levanta la lanza. En la tribuna, un viejo se deja caer en el banco.',
        'Baja la lanza. En la tribuna, un viejo se cubre la cara con el manto.')],
    ],
    won='"Vencido es Asur", dicen los fieles.', lost='Muño rueda por el polvo. Asur levanta los dos brazos y busca aplausos.'),
]
# Órdenes que no se anuncian, o que además dejan huella: lance, golpe, clave, señal, texto.
# Clave 200+n es la orden n de la lista. Las demás son verbos o nombres.
_rescue = 'De un tajo partes a un alguacil y das su caballo a Minaya. "¡Cavalgad! ¡Vos sodes el mio diestro brazo!"'
SECRETS = [
    (1, 4, SOCORRE, MINAYA, _rescue), (1, 4, 116, MINAYA, _rescue), (1, 4, Item(3), MINAYA, _rescue),
    (3, 4, 202, KEYS, None), (10, 3, 202, SPARED, None),
]
TALLY = ['¡Tres lides, tres victorias! El pregonero llama traidores a los de Carrión y nadie en las gradas lo discute. ¡Justicia para Elvira y Sol! Al este está Valencia.',
         'Dos lides de tres. Basta. El pregonero llama traidores a los de Carrión. ¡Justicia para Elvira y Sol! Al este está Valencia.',
         'Dos lides son de Carrión. Los traidores salen libres y saludando. En Valencia dos hermanas apagan la luz sin decirse nada. Fin.']

# ------------------------------------------------------- voces de la mesnada
# Una línea al llegar, una sola vez: sala, necesita, impide, texto (38 columnas).
BARKS = [
    (ANY, LATE, CROSSED, "¡Se cumplió el plazo! Veinte te dejan."),
    (2, 5, 0, "Babieca vuelve la cabeza hacia Vivar."),
    (2, 0, 5, "Los sesenta te ven ir a pie. Callan."),
    (3, 0, 5, "Resopla. Lleva horas esperándote."),
    (4, NINA, 0, "Tras la puerta, alguien canturrea."),
    (4, 0, NINA, "La niña está descalza. Le castañetean."),
    (5, NINA, 0, 'Martín: "Hoy os han visto, Cid."'),
    (6, 25, 0, "Vidas palpa un arca. Tú no respiras."),
    (7, 25, 0, "Ya hay más hogueras. Corre la voz."),
    (8, 4, 0, "Ciento quince caballeros en el atrio."),
    (8, 0, 4, "Apriessa cantan los gallos."),
    (11, 0, 24, "Se te cierran los ojos junto al agua."),
    (12, LATE, 0, "Fuera de plazo. Doscientos te siguen."),
    (12, CROSSED, 6, "Trescientas lanzas. ¡Ya no hay vuelta!"),
    (12, 6, 10, 'Minaya: "El quinto del rey, a punto."'),
    (13, 0, 6, 'Minaya: "En celada. Dadme la seña."'),
    (14, 6, 0, "Alguien ríe por primera vez en días."),
    (15, 0, 7, "Quince semanas de cerco. Toca fingir."),
    (15, CAUTIVOS, 0, "El herrero de Alcocer te alza la mano."),
    (16, 23, 8, "El caballo de Pero no para quieto."),
    (16, 8, 0, "Un moro y un cristiano beben juntos."),
    (17, 0, COUNT, '"¡Malcalzados!", gritan los francos.'),
    (18, 9, 0, 'Muño: "Tras esa sierra está la mar."'),
    (19, 0, 11, "Babieca huele el pozo y recula."),
    (20, 0, 12, "Un vigía cuenta tus tiendas. Calla."),
    (21, 28, 0, "Aún se habla del día de la cecina."),
    (21, 0, 28, "Las ollas suenan a hueco."),
    (22, 14, 17, "Sol ha puesto nombre al león: Ramiro."),
    (22, FELEZ_SENT, 18, "En el patio falta el caballo de Félez."),
    (23, 14, 15, 'Jimena: "¿Qué es eso, Cid, por Dios?"'),
    (24, 14, 17, "Las dos callan cuando entras. Ríen."),
    (24, 17, 18, "Dos camas hechas. Un hilo de oro."),
    (25, 12, DEBT, "Con esto se pagan deudas antiguas."),
    (26, 0, 15, "Don Jerónimo, mitra y yelmo, ríe."),
    (27, 15, 16, "Muerdes hierba del prado, a sus pies."),
    (27, 16, 17, "Los infantes cuentan tus mulas."),
    (28, 17, 18, "No canta ni un pájaro."),
    (28, 18, 0, "Félez no ha dicho palabra en dos días."),
    (29, 0, 21, "García Ordóñez mira tu barba y ríe."),
    (29, 21, 19, "La corte entera se ha puesto en pie."),
    (30, 17, 18, "El agua sigue sonando como si nada."),
    (31, 0, 20, "Muño reza. Martín silba. Pero, nada."),
    (32, NINA, 0, "Entre la gente, un manto que conoces."),
    (32, 0, 0, "Huele a azahar y a pan."),
]

# Revisitas. Van antes que prosa.AFTER, que sigue valiendo.
AFTER = [
    (15, 8, "Un cuervo picotea el campo vacío. Desde la frontera, al oeste, puedes enviar las parias al rey."),
    (15, CAUTIVOS, "Las puertas de Alcocer están abiertas, y no por la fuerza. Al este, Fariz y Galve vienen a recobrar la villa."),
    (15, SOLD, "Alcocer está en silencio. Al este, Fariz y Galve vienen a recobrar la villa."),
    (15, 7, "Alcocer es tuya. En la plaza, cien cautivos aguardan tu palabra. ¿LIBERAR o VENDER? Al este ya se oyen Fariz y Galve."),
    (17, 9, "Berenguer se fue volviendo la cabeza, por si te arrepentías. Al este se abre la senda de Levante."),
    (17, COUNT, "El conde está sentado a tu mesa y no toca el pan. Los tuyos hacen apuestas."),
    (22, LAUGH, "Los infantes se han llevado a tus hijas camino de Carrión. En el patio, tu sobrino Félez no suelta la brida. Nadie se ríe ya."),
    (22, MERCY, "Los infantes se han llevado a tus hijas camino de Carrión. En el patio, tu sobrino Félez no suelta la brida. No le gusta nada."),
    (22, 30, "La corte ríe. Los infantes, blancos de cal, esperan a ver qué haces. ¿RÍES con todos o los mandas CALLAR?"),
    (26, 15, "Del real de Búcar quedan estacas y arena. Al este, en la vega del Tajo, espera el rey Alfonso."),
    (30, FELEZ_SENT, "Félez Muñoz las halló primero. Las ha cubierto con su manto y les moja la frente. Al oírte, levanta la cabeza."),
]
# La segunda visita a la fuente, ya con las hijas a salvo, manda sobre Félez.
AFTER_FIRST = {30: 18}

# ------------------------------------------------------ verbos fuera de lugar
IDLE = {
    ATACA: "¿Contra quién? Los que hay aquí son de los tuyos.",
    AGUANTA: "Aguantas. Nadie te ataca. Aguantas muy bien.",
    TORNA: "Das media vuelta. Y otra media.",
    SALTA: "Con loriga puesta, saltas poco y suenas mucho.",
    RIE: "Ríes solo. Babieca te mira.",
    CALLA: "Callas. La voz que canta aprovecha para beber agua.",
    VENDE: "Aún no has caído tan bajo.",
    PARLAMENTA: "Nadie pide tregua aquí.",
    25: "Murmuras un paternóster. No estorba nunca.",
    39: "Esperas. Una mosca recorre entera la visera de tu yelmo.",
    44: "La tierra está dura y tú tienes un reino que ganar.",
    42: "No es momento de besos, Campeador.",
    53: "Aquí no hay qué beber.",
    ESPERA: "Esperas. El tiempo pasa por encima sin saludarte.",
    FINGE: "Finges tan bien que nadie se entera.",
    43: "Empujas. No cede ni cruje.",
    41: "No todo se abre a golpes. Tú lo sabes mejor que nadie.",
    6: "No hay nada que abrir.",
    9: "Di cómo: da, ciñe, echa, muestra, lleva...",
    52: "Esa barba, ni tocarla.",
    45: "Aquí no hay más fiera que tú.",
    LANZA: "Bajas la lanza. Falsa alarma.", ESCUDO: "Alzas el escudo. Un gorrión sale volando.",
}
IDLE[39] = IDLE[ESPERA]

UNKNOWN = ["no cabe en este verso.", "¿cómo?, pregunta la voz que canta.",
           "no rima con Campeador.", "eso no lo entienden ni en Carrión."]

# ------------------------------------------------------------------- escenas
SCENES = dict(
    frame='Burgos, muchos años después. Cae la tarde en la plaza. Alguien templa un laúd, pide silencio y empieza a cantar.',
    grace='La niebla se abre. Conoces esas alas. "Aún no, Rodrigo", dice Gabriel, y te devuelve al instante de antes. No lo hará dos veces.',
    help='MIRA, COGE, DA, HABLA. COGE TODO.\nN S E O, SUBE, BAJA. Escribe N por Ñ.\nEn los lances, 1, 2 o 3.\nGRABA, RECUPERA, DESHAZ, MUSICA,\nEFECTOS, GESTAS, PISTA, CREDITOS.',
    sing='"De los sos ojos tan fuertemientre llorando..." La voz se calla para oírte.',
    dance='Bailas una estampida. Babieca lleva el compás con un casco.',
    hail='¡Salve, Campeador! Castilla responde.',
    cave='Eso funcionaba en otra cueva, amigo.',
    rush='¡No hay tiempo! Elige 1, 2 o 3.',
    nothing='Nada que decir de eso. Todavía.',
    wine='Un trago corto. Sabe a la casa que dejaste.',
)
# Tarjetas de cantar: título, nombre, verso.
CARDS = [
    ("CANTAR PRIMERO", "El destierro", '"¡Dios, qué buen vassallo...!"'),
    ("CANTAR SEGUNDO", "Las bodas", "Dejado ha Castilla. Entra por Valencia."),
    ("CANTAR TERCERO", "La afrenta de Corpes", '"¡Si assomasse agora el Campeador!"'),
]

# Años después: lámina, señal, texto, otra señal, su texto, texto si no hay ninguna.
EPILOGUE = [
    (6, DEBT, 'Raquel e Vidas reciben setecientos marcos y una mula. Guardan las arcas toda la vida, sin abrirlas. "Fue un hombre de palabra", dicen a sus nietos.',
     0, '', 'Pasa el año. Raquel e Vidas llaman al herrero. En todo Burgos se oye primero un crujido, luego un silencio, y luego la palabra "arena".'),
    (15, CAUTIVOS, 'En Alcocer hay un herrero que marca sus rejas con una enseña verde. Cuando le preguntan, cuenta que un día le abrieron el cepo.',
     SOLD, 'De los vendidos en Alcocer no quedó escrito ningún nombre. El Cid, a veces, se despierta a la hora en que se los llevaron.',
     'En Alcocer los cautivos siguieron esperando una palabra. Una mañana se la dieron otros.'),
    (21, MINAYA, 'Minaya llega a viejo. En cada mesa cuenta la misma historia, la del caballo que le dieron en mitad de tres mil lanzas. Cada año son más.',
     0, '', 'Minaya cojea al andar. Nunca dijo quién tardó en llegar aquel día. Nunca se le preguntó.'),
    (22, MERCY, 'El león vive once años más. Sol le lleva la cena. Del día en que se soltó, en esta casa nadie hace bromas.',
     LAUGH, 'El león vive once años más. Cuando alguien ríe demasiado alto en la sala, el Cid mira a sus hijas y pide que callen.',
     'Al león lo encerraron entre doce, a lanzazos. Desde entonces, cuando pasa el Cid, vuelve la cara.'),
    (31, SPARED, 'Asur González vive. Cojea, reza antes de almorzar y todos los años, por la misma fecha, llega de Carrión un caballo sin carta.',
     20, 'A Asur González lo entierra su padre. Los de Carrión no vuelven a levantar la voz en las Cortes, ni la vista.', ''),
]
# El título que da la última estrofa: gestas, tratamiento y dos versos.
RANKS = [
    (11, "El Cantar entero", "A todos alcanza honra", "por el que en buen ora nació."),
    (9, "Mio Cid Campeador", "Hoy los reyes de España", "sus parientes son."),
    (6, "Leyenda del Campeador", "¡Ved cuál honra crece", "al que en buen ora nació!"),
    (3, "Victoria del Campeador", "Por tierras y por mares", "correrá tu nombre."),
    (0, "Un buen vassallo", "Te cantarán en Burgos.", "En voz baja, pero te cantarán."),
]
# El último cuadro. Quién canta.
SINGER = (4,
    '"¿Y cómo sabéis todo eso?", pregunta un niño. La juglaresa guarda el laúd. "Yo tenía nueve años. Hacía frío, él llevaba prisa, y se detuvo."',
    '"¿Y cómo sabéis todo eso?", pregunta un niño. La juglaresa guarda el laúd. "Yo tenía nueve años. Le dije que se fuera. Y se fue sin decir nada."')

# ------------------------------------------------- cambios en prosa y pistas
DESC = {
    4: 'Burgos te cierra las puertas. Bajo la enseña verde, una niña de nueve años, descalza, se planta ante ti. Forzar la entrada te costará la honra.',
    16: 'Fariz y Galve traen tres mil hombres. Tú, seiscientos. El agua, cortada. Pero Bermúdez no le quita ojo a tu pendón.',
}
HINTS = {
    4: 'HABLA NIÑA y COGE ENSEÑA. La niña tiene frío y hambre. Deja en paz la puerta y ve al este.',
    13: 'ESPERA a que abra el mercado y luego ASALTA. Con la cuerda de Cardeña no perderás a nadie.',
    15: 'FINGE que levantas el cerco y luego ASALTA. Después decide si LIBERAS o VENDES a los cautivos.',
    16: 'DA ENSEÑA a Pero Bermúdez y ATACA. Si uno de los tuyos cae, olvida las tres órdenes y SOCÓRRELO.',
    17: 'ATACA. Con el conde preso, CONVIDA CONDE, y no te rindas a la primera.',
    20: 'Con el pozo de la huerta ya limpio, ASALTA. El hambre rinde más plazas que las escalas.',
    21: 'HABLA MINAYA para obtener el aval del rey. Si traes comida de Cardeña, DA VIANDA.',
    22: 'Con el aval, ASOMA MIRADOR. Tras las bodas, DOMA LEÓN, ENVÍA FÉLEZ con tus hijas y CABALGA A CORPES.',
    25: 'COGE TIZONA. MUEVE ATRIL. Y si alguien en Burgos te fió, PAGA DEUDA.',
    26: 'HABLA JERÓNIMO. CIÑE TIZONA antes de dar la orden VENCE BÚCAR.',
    27: 'DA DONES o BESA REY. Con la gala en tu poder, CASA HIJAS.',
    28: 'COGE JIRONES y COGE CINCHAS. Sigue el rastro de tus hijas. BAJA a la fuente.',
    29: 'ATA BARBA, EXIGE ESPADAS, EXIGE DOTE, MUESTRA JIRONES y RETA. HABLA antes con Pero, Martín y Muño.',
    31: 'DA TIZONA a Pero y DA COLADA a Martín. LIDIA. Mira qué hace el otro y manda lo contrario.',
    32: 'ACEPTA las bodas. Con seis gestas serás leyenda. Con once, algo más.',
}
MSG = {
    'elvira y sol se casan': 'Quince días duran las bodas de Elvira y Sol con los infantes, en el alcázar de Valencia. Aún suenan las vihuelas cuando alguien grita: "¡El león anda suelto!"',
    'das la ensena a pero': '"¡No la metáis en lid sin mi mandado!" Pero Bermúdez asiente. El caballo ya se le va de las manos. Cuando quieras, ATACA.',
    'el leon anda suelto!': '¡El león anda suelto! Fernando asoma las botas por debajo del escaño. Diego se ha metido en el lagar. La fiera te mira. DOMA LEÓN.',
    'la barba del cid nadie': 'Nadie ha mesado nunca la barba del Cid. García Ordóñez no puede decir lo mismo. Se la mesaste tú en Cabra.',
    'dejas las cinchas ante': 'Dejas las cinchas a los pies del rey. Alfonso se pone en pie. Tizona y Colada vuelven a tus manos. Los infantes respiran: creen que no pedirás más.',
    'atas tu barba': 'Te atas la barba con un cordón. "¡Par aquesta barba que nadi non messó!" García Ordóñez deja de reír.',
    'entregas la cimitarra': 'Alfonso recibe la cimitarra de Búcar. Te alza del suelo y te estrecha en sus brazos. "De todo corazón os perdono, Rodrigo."',
    'el conde rehusa el pan': '"Si coméis, sois libre, vos y dos de los vuestros." El conde mira el pan. Mira la puerta. Pide agua para las manos y come por tres. Colada se queda contigo.',
    'necesitas cuerda de cardena': 'Aún está cerrado el portillo y hay ojos en el muro. Espera a que se abra el mercado.',
    'sin las espadas, los jueces': 'Te precipitas al reto. Los infantes aún tienen tus espadas y tú nada en las manos. Alfonso cierra las Cortes. Pierdes el pleito y la honra. Fin.',
}
