"""El Cid Campeador. Texto de la edición ilustrada para C64 y C128.

Las claves de MSG son las respuestas exactas de build/cidspec.py. Así cada
texto queda asociado a su acción aunque cambie el orden de las reglas.
"""

# Los diálogos recrean el Cantar de mio Cid con grafía adaptada. Los ecos
# más directos son la niña de Burgos (vv. 40-48), el juramento de la barba
# (v. 3186) y el verso de los burgaleses (v. 20).

NAMES = {
    1: 'Vivar, solar del Cid',
    2: 'Camino de Burgos',
    3: 'Establos de Vivar',
    4: 'Puerta de Burgos',
    5: 'Plaza de Burgos',
    6: 'Casa de Raquel e Vidas',
    7: 'Glera del Arlanzón',
    8: 'San Pedro de Cardeña',
    9: 'Capilla de Cardeña',
    10: 'Bodega de Cardeña',
    11: 'Vado del Duero',
    12: 'Tierras de frontera',
    13: 'Castejón de Henares',
    14: 'Botín de Castejón',
    15: 'Alcocer, junto al Jalón',
    16: 'Campo de Fariz y Galve',
    17: 'Pinar de Tévar',
    18: 'Senda de Levante',
    19: 'Huerta de Valencia',
    20: 'Murallas de Valencia',
    21: 'El real del Cid',
    22: 'Alcázar de Valencia',
    23: 'Playa de Valencia',
    24: 'Cámara de Elvira y Sol',
    25: 'Tesoro del alcázar',
    26: 'El desafío de Búcar',
    27: 'Vega del Tajo',
    28: 'Robledo de Corpes',
    29: 'Cortes de Toledo',
    30: 'Fuente de Corpes',
    31: 'Palenque de Carrión',
    32: 'Triunfo del Campeador',
}

DESC = {
    1: 'Dejas las puertas abiertas. ¿Quién ha de entrar? Las perchas sin halcones, el hogar frío. Una corneja grazna. Abajo relincha Babieca.',
    2: 'Sesenta pendones te siguen. A las ventanas sale gente llorando. "¡Dios, qué buen vassallo, si oviesse buen señor!"',
    3: 'Huele a paja y a cuero. Antes de que abras la puerta, Babieca ya conoce tu paso. Un casco golpea la madera.',
    4: 'Burgos te cierra las puertas. Bajo la enseña verde, una niña de nueve años se planta ante ti. Forzar la entrada te costará la honra.',
    5: 'A tu paso se pliegan los toldos. Sólo Martín Antolínez, el buen burgalés, sale a recibirte. Bajo la capa trae pan.',
    6: 'Raquel e Vidas cuentan marcos al candil. A sus pies, dos arcas de roble. Si rompes los sellos ante ellos, estás perdido.',
    7: 'Por posada, tu tienda junto al río. La crecida ha dejado un banco de arena blanda entre las raíces del sauce.',
    8: 'Tocan a maitines. Jimena te espera con Elvira y Sol. El abad don Sancho ha de darles techo y pan mientras dure el destierro.',
    9: 'Gotea la cera al pie del Cristo de marfil. Detrás del altar tiembla una luz. Aquí dentro ni el viento se atreve a entrar.',
    10: 'La piedra rezuma frío. Cada gota que cae en la tinaja da un eco. Aquí guardan los monjes las provisiones de la hueste.',
    11: 'El Duero se lleva un tronco como si fuera paja. Al este se acaba Castilla. Cruzar sin Babieca o sin la enseña es morir.',
    12: 'Tres sendas entre encinas. Al norte, Castejón. Al este, Alcocer. Al sur, Tévar. Desde aquí partirá Minaya con las parias.',
    13: 'Al alba se abre el portillo del mercado. Entre las cañas del Henares, Minaya acecha. Un gallo canta detrás del muro.',
    14: 'Los paños de seda se miden a varas. La plata, al peso. Al hacer las partes se aparta el quinto que ha de recibir el rey.',
    15: 'Sobre el Jalón, Alcocer. Sus muros aguantan un año de cerco. ¿Y si los de la villa creyeran que los tuyos se retiran?',
    16: 'Fariz y Galve traen tres mil hombres. Tú, seiscientos. Entre tantos pendones, Pero Bermúdez busca con la vista el tuyo.',
    17: 'En el pinar te corta el paso Berenguer, conde de Barcelona. Jura que jamás se sentará a la mesa de un desterrado.',
    18: 'Ya huele a azahar. Al oír los cascos de tu mesnada, los labradores moros dejan el arado en mitad del surco.',
    19: 'Agua en cada acequia y sed en el real. Nadie se fía del viejo pozo de mármol. Dicen que un trago basta para morir.',
    20: 'Las torres blancas de Valencia se ven desde la huerta. Para rendir la ciudad hará falta un cerco largo. ¿Qué beberá la hueste?',
    21: 'Humo de hogueras entre las tiendas. Aquí se cuentan los panes y se esperan nuevas de Castilla. Minaya conoce el camino.',
    22: 'Del mirador se ve la mar y el camino de Castilla. Bajo los arcos, junto al escaño, está la jaula del león.',
    23: 'Una vela negra. Otra. Donde al alba se juntaban la mar y el cielo, ahora asoma la flota del rey Búcar.',
    24: 'Hay dos nombres bordados en oro en el paño de gala. Elvira bordó el de Sol y Sol el de su hermana.',
    25: 'Huele a cedro. Esta es la cámara de Tizona. Al pie del atril de hierro se ve una raya en la losa.',
    26: 'Las olas lamen las tiendas de Búcar. El obispo don Jerónimo pide el primer lance. Si aceptas la lid sin ceñir Tizona, morirás.',
    27: 'Alfonso te recibe a orillas del Tajo. Los infantes de Carrión, Fernando y Diego, piden la mano de Elvira y Sol.',
    28: 'Las copas de los robles se juntan y se hace de noche en pleno día. Dos caballos salieron al galope. Un rastro baja a la fuente.',
    29: 'Alfonso preside las Cortes. Los infantes evitan tu mirada. Si los retas antes de recobrar las espadas, perderás pleito y honra.',
    30: 'Bajo los helechos mana una fuente. Aquí abandonaron a Elvira y a Sol, tan cerca del agua que les moja la orla del vestido.',
    31: 'Tres de los tuyos frente a tres de Carrión. El pregonero baja la voz. A lo largo de la cerca nadie se mueve.',
    32: 'Valencia cuelga sedas en los balcones. Dos mensajeros, uno de Navarra y otro de Aragón, vienen a pedir las manos de tus hijas.',
}

HINTS = {
    1: 'LEE CARTA. Antes de ir a Burgos, BAJA a la cuadra por Babieca.',
    2: 'Al este está Burgos. Si vas a pie, vuelve al oeste y baja a la cuadra de Vivar.',
    3: 'COGE SILLA y luego MONTA BABIECA. SUBE para volver a la casa y ve al este.',
    4: 'HABLA NIÑA y COGE ENSEÑA. Ve al este por la plaza. Deja en paz la puerta.',
    5: 'HABLA ANTOLÍNEZ. Para su ardid hará falta algo de la orilla del río, al sur.',
    6: 'Escucha antes a Antolínez en la plaza. Con la arena, LLENA ARCAS, SELLA ARCAS y EMPEÑA ARCAS.',
    7: 'COGE ARENA para las arcas del oeste. Si te intriga el sauce, CAVA.',
    8: 'DA ORO al abad. BAJA a la bodega y visita la capilla del este antes de partir al sur.',
    9: 'MIRA ALTAR. Ni siquiera el sacristán sabe qué hay detrás.',
    10: 'COGE CUERDA para Castejón y COGE VIANDA para la hueste. Luego SUBE al claustro.',
    11: 'Aquí puedes descansar. DUERME. Para ir al este debes haber montado a Babieca y llevar tu enseña.',
    12: 'Gana el botín al norte y vence a Fariz y Galve al este. Vuelve aquí y ENVÍA PARIAS antes de ir al sur.',
    13: 'Trae la cuerda de la bodega de Cardeña. ESPERA a que abra el mercado y luego ASALTA.',
    14: 'COGE BOTÍN. Regresa por el oeste y ve al sur. En la frontera te espera Minaya.',
    15: 'FINGE que levantas el cerco. Cuando los guardias salgan a perseguirte, ASALTA.',
    16: 'DA ENSEÑA a Pero Bermúdez. Cuando el pendón esté al frente, ATACA.',
    17: 'CONVIDA CONDE o vence en lid. Para ir al este, envía también las parias desde la frontera.',
    18: 'Los labradores temen perder su pan. CONVIDA MOROS y podrán volver a sembrar en paz.',
    19: 'ECHA RELIQUIA. Si no la llevas, COGE CIDRA y ECHA CIDRA. Hay que sanear el pozo.',
    20: 'Con el pozo de la huerta ya limpio, ASALTA. Después ve al este para entrar en el alcázar.',
    21: 'HABLA MINAYA para obtener el aval del rey. Si traes comida de Cardeña, DA VIANDA.',
    22: 'Con el aval de Minaya, ASOMA MIRADOR. Visita la cámara y el tesoro. Tras las bodas, DOMA LEÓN.',
    23: 'MIRA FLOTA. Reúne a tu familia en el mirador antes de salir al encuentro de Búcar.',
    24: 'COGE GALA para las bodas. El tesoro se halla bajo el alcázar.',
    25: 'COGE TIZONA. Para descubrir qué dejó esa marca en la piedra, MUEVE ATRIL.',
    26: 'HABLA JERÓNIMO. Trae Tizona del tesoro y CIÑE TIZONA antes de dar la orden VENCE BÚCAR.',
    27: 'DA DONES o BESA REY. Con la gala en tu poder, CASA HIJAS. Ojo a las noticias del alcázar.',
    28: 'COGE JIRONES y COGE CINCHAS. Sigue el rastro de tus hijas. BAJA a la fuente.',
    29: 'Lleva las cinchas. ATA BARBA, EXIGE ESPADAS y MUESTRA JIRONES. Solo entonces RETA INFANTES.',
    30: 'COGE AGUA y SOCORRE HIJAS. Luego SUBE y lleva las dos pruebas al este, a Toledo.',
    31: 'DA TIZONA a Pero y DA COLADA a Martín. A tu voz de LIDIA comenzarán los duelos.',
    32: 'ACEPTA las bodas. Seis de las siete gestas bastan para que tu nombre se haga leyenda.',
}

EXAM = {
    1: 'Tu manto de pieles. El forro aún huele al humo del hogar de Vivar.',
    2: 'En la cera roja reconoces el sello de Alfonso. Lee lo que manda el rey.',
    3: 'Babieca vuelve una oreja al oír su nombre. Tienes tierra en el manto y él te la quita con el hocico.',
    4: 'Cuero oscuro, gastado a la altura de las rodillas. Con esta silla puedes montar a Babieca.',
    5: 'Una tira de seda verde. En el polvo de la batalla y en la niebla del vado, tus hombres buscarán ese color.',
    6: 'El pan de Martín Antolínez. Cuando todo Burgos te negó posada, él partió su hogaza contigo.',
    7: 'Vino de Castilla en odre de piel. Lo guardas para cuando dejes de ver las torres de Burgos.',
    8: 'Dos arcas de roble con herrajes. Una vez selladas, abrirlas ante los prestamistas sería tu ruina.',
    9: 'Se escurre entre los dedos. Puñado a puñado apenas pesa. Piensa en dos arcas llenas hasta el borde.',
    10: 'El viento del río hincha la lona. Esta noche dormirás a la vista de Burgos, como si estuvieras en el monte.',
    11: 'Una reliquia de San Pedro envuelta en lino. En Cardeña cuentan que vuelve dulce hasta el agua de un pozo maldito.',
    12: 'Grano, cecina y pan de camino. Alcanzarán para dar de comer a los del real de Valencia.',
    13: 'Cáñamo trenzado, áspero en la palma. Es tan larga que llegaría al pie del muro de Castejón.',
    14: 'Seiscientos marcos a cambio de dos arcas. El abad de Cardeña sabrá dar buen uso a este oro.',
    15: 'Plata y paños de Castejón. Aparta la parte de Alfonso. Minaya puede llevarle las parias desde la frontera.',
    16: 'El tributo del rey. Quien te ha echado de Castilla verá que aún le guardas lealtad.',
    17: 'Colada, la espada que ganaste al conde de Barcelona. Aún tiene resina del pinar de Tévar.',
    18: 'El salvoconducto lleva el sello del rey. La misma mano que te mandó partir autoriza ahora el viaje de los tuyos.',
    19: 'Cidra de gruesa corteza. Según los viejos de la huerta, su zumo amargo deshace el mal del pozo.',
    20: 'El manto de gala que lucirán tus hijas el día de sus bodas. El hilo de oro dibuja dos aves en vuelo.',
    21: 'Tizona vale mil marcos de oro. Búcar conoce su fama. Para la lid de la playa tendrás que ceñírtela.',
    22: 'El alfanje de Fariz. En la empuñadura se refleja el verde de tu pendón.',
    23: 'La cimitarra de Búcar. De todos los dones que ganaste junto a la mar, este es digno de Alfonso.',
    24: 'El pabellón de Búcar. La seda está bordada de oro. Quedan granos de arena en los pliegues.',
    25: 'Jirones del manto de bodas. Reconoces un ala bordada en oro. Muéstralos en las Cortes de Toledo.',
    26: 'Las cinchas con que los infantes maltrataron a tus hijas. Llévalas ante el rey para reclamar las espadas.',
    27: 'Agua fría de la fuente de Corpes. Corre a socorrer a Elvira y a Sol.',
    28: 'La corona de Navarra. En la sala hay sitio para dos tronos. Tus hijas serán reinas.',
    29: 'Una moneda de oro visigoda. El río borró las letras del nombre del rey y le dejó la cara intacta.',
    30: 'Corona votiva de los godos. Unas cadenillas de oro sostienen las esmeraldas. Colgó en su día sobre un altar.',
}

GATES = {
    (8, 's'): 'El abad no puede mantener a los tuyos sin oro. Busca a Martín Antolínez en la plaza de Burgos.',
    (11, 'e'): 'El río os separa. Ni ves el pendón entre la espuma ni oyes las voces de los tuyos. El Duero te arrastra. Fin.',
    (12, 'o'): '¿Y la enseña de Burgos? Antes de volver al Duero recógela donde la dejaste.',
    (13, 'e'): 'Aún ondea el pendón de la villa. Primero has de tomar Castejón.',
    (15, 'e'): 'Mientras Alcocer resista, el camino del este seguirá cerrado.',
    (17, 'e'): 'Antes de ir a Levante, gana Colada al conde y envía las parias a Alfonso desde la frontera, al norte de aquí.',
    (20, 'e'): 'El portero te ve llegar y echa la tranca. Primero has de rendir Valencia.',
    (23, 'e'): 'Antes de ir al encuentro de Búcar, vuelve al mirador del alcázar. ¿Han llegado ya Jimena y tus hijas?',
    (26, 'e'): 'Búcar sigue en la playa. Si le dejas el camino libre, entrará en Valencia.',
    (27, 'e'): 'Los infantes aguardan tu respuesta. Primero han de celebrarse las bodas.',
    (29, 'u'): 'El rey aún no ha oído el reto. Acusa a los infantes después de recobrar tus espadas y mostrar los jirones.',
    (31, 'e'): 'Aún no se ha decidido la lid. Tus tres campeones esperan tu voz.',
}

MSG = {
    'por orden del rey, en nueve dias dejaras castilla. la cera lleva el sello de alfonso.':
        '"En nueve días saldréis de Castilla. Quien os dé posada caerá en mi ira." Vuelves a leer la carta. Es el sello de Alfonso. Nueve días.',
    'a la diestra al salir de vivar. a la siniestra al entrar en burgos. mal aguero.':
        'A la diestra al salir de Vivar. A la siniestra al entrar en Burgos. Mal agüero, dicen los viejos. El ave te mira de lado.',
    'aprietas la cincha y montas. babieca hoza la tierra. ahora, a burgos!':
        'Aprietas la cincha y montas. Conocías el camino a Burgos a oscuras. Babieca también. Ya tira hacia la puerta.',
    'a pelo? coge la silla primero.':
        '¿A pelo hasta el Duero? Coge primero la silla.',
    'dar a babieca? ni a un rey!':
        '¿Dar a Babieca? ¡Ni al mismísimo rey!',
    'la nina tiene nueve anos. cid, el rey nos veda acogerte so pena de los ojos. id, y dios os valga.':
        'La niña alza la cara. "Si os abrimos, el rey nos quitará las casas y los ojos de la cara. Cid, en el nuestro mal vos non ganades nada."',
    'la puerta cede. tras ella, la nina llora. uno a uno tus hombres te dejan. sin honra no hay cid. fin.':
        'La puerta cede. A tu espalda se apagan los cascos uno a uno. Cuando te vuelves para llamar a los tuyos, ya vas solo. Fin.',
    'antolinez murmura: llena de arena las arcas, sellalas como oro y empenalas a raquel e vidas.':
        'Martín baja la voz. "Llenad de arena las dos arcas. Selladlas como si llevaran oro y empeñadlas a Raquel e Vidas. Yo os daré fe."',
    'cavas bajo el sauce. entre dos raices asoma el perfil de un rey godo. una moneda de oro!':
        'Cavas bajo el sauce. En la palma te queda un puñado de barro y una cara diminuta que reluce. ¡Una moneda de oro de los godos!',
    'la primera lluvia ha dejado la arena blanda. buen sitio para cavar.':
        'El agua ha dejado al aire las raíces del sauce. Aquí se podría cavar con las manos.',
    'llenas las arcas de arena. apenas puedes levantar una.':
        'Repartes la arena entre las dos arcas. Sólo de levantar una te crujen los huesos. Ya tienen el peso del oro.',
    'un clavo. otro. derrites la cera y sellas las arcas. no las abras!':
        'Clavas las tapas. En la cera blanda queda tu sello. Ahora puedes empeñar las arcas. ¡No las abras!',
    'seiscientos marcos de oro. raquel e vidas juran no abrir las arcas en un anno. rumbo a cardena!':
        'Seiscientos marcos de oro. Raquel e Vidas juran guardar las arcas cerradas un año. ¡Ya puedes ir a Cardeña!',
    'aun no hay sello. antolinez conoce el ardid.':
        'Aún no tienen sello. Antes de dar las arcas en prenda, habla con Martín Antolínez en la plaza.',
    'un hilo de arena cae al suelo. los dos prestamistas te miran. nadie volvera a fiarte un maravedi. fin.':
        'Cae un hilo de arena sobre la mesa. Raquel e Vidas se miran. Al caer la noche, en todo Burgos nadie te fía ni una hogaza. Fin.',
    'el abad recibe el oro. jimena y tus hijas quedan a salvo en cardena.':
        'Don Sancho recoge los marcos y llama al portero. "A estas tres señoras nunca les cerraréis la puerta." Tu familia queda a salvo.',
    'jimena llora: merced, cid, en buen hora cinxiestes espada! os partis como la una de la carne.':
        '"¡Merced, Cid, en buen ora cinxiestes espada!" Jimena tarda en soltar tu mano. Os separáis como la uña de la carne.',
    'tras el altar hallas una reliquia de san pedro. dicen que limpia hasta el agua envenenada.':
        'Tras el altar, envuelta en lino, hallas una reliquia de San Pedro. Dicen los monjes que purifica hasta las aguas de un pozo maldito.',
    'rezas de hinojos. la llama de un cirio se endereza.':
        'Te arrodillas. Una a una se aquietan las llamas de los cirios. Por primera vez desde Vivar te oyes respirar.',
    'el angel gabriel te habla en suenos: cabalga, cid, que todo te ira bien. despiertas al alba.':
        'Sueñas con el ángel Gabriel. "¡Cavalgad, Cid! En buen punto salisteis de Castilla." Al despertar, todavía ves su luz sobre el agua.',
    'un carro de heno entra al mercado. los guardias miran al portillo. ahora!':
        'Amanece. Entra un carro de heno por el portillo del mercado. El eje chirría. Todos los guardias vuelven la cabeza. ¡Ahora!',
    'echas la cuerda y escalas el muro sin ser visto. castejon cae sin perder un hombre. al botin!':
        'Con la cuerda salvas el muro. Minaya oye tu voz desde lo alto. ¡Castejón es tuya y todos los tuyos viven! Al este os espera el botín.',
    'necesitas cuerda de cardena y esperar a que se abra el mercado.':
        'Necesitas la cuerda de la bodega de Cardeña. Luego espera a que se abra el mercado.',
    'levantas el campo. salen tras de ti hasta los guardias de la puerta...':
        'Levantas las tiendas y les vuelves la espalda. A tu zaga oyes risas, gritos y al fin el tropel. ¡Han dejado la puerta sin guarda!',
    'vuelves grupas y entras a galope. alcocer es tuya. al este acuden fariz y galve.':
        'Vuelves grupas. Cuando los de Alcocer dan la vuelta, ya ondea tu pendón sobre la villa. Por el este se acercan Fariz y Galve.',
    'demasiados guardias. finge que te retiras.':
        'Demasiados ojos en las almenas. Finge que te retiras y verás quién sale a cobrar el despojo.',
    'das la ensena a pero bermudez. no la metais en lid sin mi mandado!':
        'Entregas la enseña a Pero Bermúdez. "¡No la metáis en lid sin mi mandado!" Pero asiente. El caballo ya se le va de las manos.',
    'tu ensena cruza el campo. tras ella, seiscientos jinetes. fariz y galve huyen! vuelve a la frontera y envia las parias.':
        'El pendón verde cruza el campo. Detrás vais seiscientos. ¡Huyen Fariz y Galve! Ganas el alfanje de Fariz. Vuelve a la frontera a enviar las parias.',
    'da antes tu ensena a pero bermudez.':
        'En el polvo nadie verá tu seña. Da antes el pendón a Pero Bermúdez.',
    'el conde rehusa el pan del vencido. le ofreces el del hombre libre. come y te entrega colada.':
        '"Un preso no come", dice el conde. "Pues sois libre, don Berenguer." Se queda mirando el pan. Come por dos y al partir te deja Colada.',
    'vences al conde. tomas su espada colada y lo dejas marchar.':
        'El conde de Barcelona se da por vencido. Le concedes la libertad. Su espada Colada se queda contigo.',
    'minaya lleva a alfonso su parte del botin. ya puedes partir al sur.':
        'Minaya parte para Castilla con la parte del botín que toca a Alfonso. Tu camino sigue al sur, hacia los pinos de Tévar.',
    'lleva el botin de castejon y vence a fariz y galve antes de enviar las parias.':
        'Minaya espera el botín de Castejón y la noticia de que has vencido a Fariz y Galve. Después llevará las parias al rey.',
    'compartes tu pan. quedad en paz, que conmigo nada perdereis. los labradores vuelven a sus campos.':
        '"Quedad en paz. Conmigo nada perderéis." Partes el pan con los labradores. Cuando te alejas oyes a un hombre cantar detrás del arado.',
    'minaya trae el sello de alfonso! con este salvoconducto, jimena y tus hijas podran venir.':
        'Minaya salta del caballo y te tiende un pliego. ¡El sello de Alfonso! Con este salvoconducto pueden venir a Valencia Jimena y tus hijas.',
    'repartes la vianda. de tienda en tienda se oye: en buen hora nascio!':
        'La vianda pasa de mano en mano hasta la última tienda. Alguien alza la voz. "¡Viva el que en buen hora nació!" Retumba el real entero.',
    'bebes. al anochecer te abrasa la fiebre. al alba doblan las campanas. fin.':
        'Al anochecer te abrasa la fiebre. Al alba doblan las campanas. En el brocal del pozo aún está tu copa. Fin.',
    'la reliquia se hunde. el agua vuelve a ser clara y dulce.':
        'La reliquia se hunde. Cesa el hedor. Cuando sube el cubo, el agua es clara y dulce. Hay de beber para todo el real.',
    'exprimes la cidra. el zumo amarga el agua, pero ya es segura.':
        'Exprimes la cidra y la echas al pozo. El agua conserva un punto de amargor, pero el mal se ha ido. ¡Ya puede beber la hueste!',
    'echa al pozo la cidra o la reliquia.':
        'Echa al pozo la cidra de la huerta o la reliquia de San Pedro.',
    'bebes a grandes tragos. el agua esta sana.':
        'Bebes hasta saciarte. El agua está fresca y sana.',
    'pasan los meses. una manana tu pendon ondea sobre la torre. valencia es tuya, cid!':
        'Nueve meses dura el cerco. Una mañana oyes abrirse las puertas. Sobre la torre más alta ondea al fin tu enseña verde. ¡Valencia es tuya!',
    'sin agua sana enferma la hueste. purga el pozo de la huerta.':
        'Los odres están vacíos. La hueste no aguantará el cerco sin agua sana. Vuelve al oeste y limpia el pozo de la huerta.',
    'desde aqui se ve el camino de castilla. asomate.':
        'Desde aquí se ven las dos cosas que esperas, la vela en la mar y el polvo en el camino de Castilla. Asómate al mirador.',
    'minaya trae el salvoconducto al real. buscalo al norte de la huerta.':
        'A los tuyos les falta el aval del rey. Minaya lo trae al real, al norte de la huerta.',
    'dos ninas corren por la calzada. tras ellas, jimena! a vos, mugier ondrada, valencia por morada!':
        '¡Por la calzada vienen tres! Sales a su encuentro. "¡A vos, mugier ondrada, Valencia por morada!" Jimena te abraza. Las niñas sólo tienen ojos para el mar.',
    'el leon duerme a tus pies.':
        'El león duerme a tus pies. De tarde en tarde abre un ojo para ver si sigues ahí.',
    'ya esta manso.':
        'Con una vez basta, Campeador. Ahora es manso como un cordero.',
    'el leon anda suelto! fernando se mete bajo el escano. diego se esconde tras el lagar. la fiera te mira.':
        '¡El león anda suelto! Fernando asoma las botas por debajo del escaño. Diego se ha metido en el lagar. La fiera te mira.',
    'le tomas la melena. baja la cabeza y te sigue hasta la jaula. todos rien al ver salir a los infantes. ellos no lo olvidaran.':
        'El león inclina la cabeza. Lo tomas por la melena y te sigue hasta la jaula. Al salir los infantes de su escondite, la corte ríe. Ellos no lo olvidarán.',
    'entre dos barrotes asoma una garra enorme.':
        'Entre dos barrotes asoma una garra del tamaño de tu mano. El león duerme.',
    'duerme. por ahora...':
        'Deja dormir al león. Tiempo habrá de domarlo.',
    'guarda tizona. el cid no mata leones. los doma.':
        'Guarda Tizona. Aquí valen más las manos vacías. Doma al león.',
    'dejalo dormir.':
        'Ya está manso. Deja dormir a la fiera.',
    'babieca resopla, digno, y te perdona la confianza.':
        'Besas a Babieca en la frente. Resopla con dignidad. Por esta vez te perdona la confianza.',
    'la barba del cid nadie oso mesarla jamas.':
        'En toda Castilla nadie se ha atrevido a mesar la barba del Cid. ¿Vas a ser tú el primero?',
    'te santiguas. buen viento, campeador.':
        'Te santiguas. La corneja ladea la cabeza. Sopla viento del oeste, bueno para el camino que te espera.',
    'el atril raspa la losa. detras brilla una corona votiva de los godos, de oro y esmeraldas!':
        'El hierro raspa la losa. En el hueco hay una corona votiva de los godos. ¡Oro y esmeraldas! La tomas con ambas manos.',
    'cincuenta mil vienen por valencia. ni un palmo de mar entre sus velas.':
        'Cincuenta mil hombres trae Búcar, dicen los vigías. Entre vela y vela ya no cabe ni una gaviota.',
    'don jeronimo pide el primer lance: esta lid yo la quiero por mi alma!':
        'Don Jerónimo bendice a la hueste y luego te ruega el primer lance. "¡Esta lid yo la quiero por mi alma!"',
    'cines tizona. la hoja arroja lumbre. que venga bucar!':
        'Te ciñes Tizona. De la hoja salta un rayo de sol que enciende por un instante toda la playa. ¡Que venga Búcar!',
    'tornate, bucar! lo alcanzas junto al mar. ganas su cimitarra y su pabellon. lleva los dones al rey.':
        '"¡Tórnate, Búcar!" Babieca lo alcanza a tres brazas del mar. Ganas la cimitarra y el pabellón del rey vencido. Lleva los dones a Alfonso.',
    'sin tizona cenida no detienes el golpe. valencia cae con su senor. fin.':
        'Buscas a Tizona en el cinto. Tarde. Al retirarse la marea, Babieca vuelve solo. Valencia cae con su señor. Fin.',
    'entregas la cimitarra. alfonso te abre los brazos. te perdona!':
        'Alfonso recibe la cimitarra de Búcar. Te alza del suelo y te estrecha en sus brazos. "De todo corazón os perdono, Rodrigo."',
    'besas la mano del rey. el te alza y te perdona ante la corte.':
        'Besas la mano de Alfonso. El rey se inclina para levantarte. "Ante todos mis vasallos os doy mi perdón." Se acabó el destierro.',
    'alfonso rehusa: nadie montara ese caballo mejor que vos.':
        'Alfonso acaricia la frente de Babieca. "Mal haría en tomarlo, Cid. ¿Dónde hallaría otro jinete como vos?"',
    'antes, el perdon del rey. dale los dones de bucar.':
        'Primero has de lograr el perdón de Alfonso. Ofrécele los dones que ganaste a Búcar.',
    'elvira y sol se casan con los infantes. en plena fiesta llega un jinete: el leon del alcazar anda suelto!':
        'Elvira y Sol se casan con los infantes de Carrión. Aún suenan las vihuelas cuando llega un jinete. "¡El león anda suelto en el alcázar!"',
    'los infantes huyeron tras azotar a tus hijas. lleva los jirones y las cinchas a las cortes.':
        'Los infantes huyeron tras azotar y abandonar a tus hijas. Guarda los jirones y las cinchas para las Cortes. ¡Corre a la fuente!',
    'mojas sus labios. elvira abre los ojos. sol te aprieta la mano. viviran, y veran justicia.':
        'Mojas sus labios con agua de la fuente. Elvira abre los ojos. Sol te aprieta un dedo como cuando era niña. Vivirán. Y verán justicia.',
    'das agua a tus hijas. abren los ojos. estan a salvo.':
        'Das de beber a tus hijas. La primera palabra de Elvira es "Sol". Su hermana le responde. Están a salvo.',
    'crecio en el destierro. atala antes de hablar ante el rey.':
        'La dejaste crecer al salir de Vivar. Antes de pedir justicia al rey, ata tu barba. Ninguna mano ajena ha de tocarla.',
    'atas tu barba con un cordon. por aquesta barba que nadie no messo!':
        'Te atas la barba con un cordón. "¡Par aquesta barba que nadi non messó!" Vuelven los ojos hacia ti los hombres de Carrión.',
    'dejas las cinchas ante el rey. a tu demanda, los infantes devuelven tizona y colada.':
        'Dejas las cinchas a los pies del rey. Exiges que te devuelvan tus espadas. A una orden de Alfonso, Tizona y Colada vuelven a tus manos.',
    'socorre a tus hijas, trae las cinchas y ata tu barba antes de pedir justicia.':
        'Antes de pedir las espadas, socorre a tus hijas en la fuente de Corpes, trae las cinchas y ata tu barba.',
    'alzas los jirones. ni una voz en la sala. la afrenta queda probada.':
        'Despliegas los jirones del manto. En el silencio se oye caer la punta de una pluma sobre el pergamino. La afrenta queda probada.',
    'retas a los infantes. dan un paso al frente pero, martin y muno. al palenque!':
        'Retas a los infantes en plena corte. Dan un paso al frente Pero Bermúdez, Martín Antolínez y Muño Gustioz. ¡Al palenque!',
    'tus hijas yacen en corpes. baja a la fuente y socorrelas.':
        'Tus hijas te necesitan. Vuelve al oeste, al robledo de Corpes, y baja a la fuente a socorrerlas.',
    'sin las espadas, los jueces te toman por loco. pierdes pleito y honra. fin.':
        'Te precipitas al reto. Los infantes aún tienen tus espadas. Alfonso cierra las Cortes. Has perdido el pleito y la honra. Fin.',
    'muestra antes los jirones del manto.':
        'Te falta la prueba. Muestra a las Cortes los jirones del manto de bodas.',
    'pero bermudez recibe tizona y mira a fernando.':
        'Pero Bermúdez recibe Tizona. Al otro lado de la cerca, Fernando deja de sonreír.',
    'das colada a martin antolinez. diego retrocede un paso.':
        'Colada pasa a manos de Martín Antolínez. "¿Os acordáis de Burgos, Cid?" El buen burgalés te guiña un ojo.',
    'pero vence a fernando, martin a diego y muno a asur. los de carrion quedan por traidores. tu honra resplandece!':
        'Pero vence a Fernando, Martín a Diego y Muño a Asur. El pregonero llama traidores a los de Carrión. ¡Justicia para Elvira y Sol!',
    'da tizona y colada a tus campeones.':
        'Tus campeones esperan. Entrega Tizona a Pero Bermúdez y Colada a Martín Antolínez antes de la lid.',
    'aceptas las bodas. elvira y sol seran reinas. victoria, campeador!':
        'Aceptas las bodas con los hijos de los reyes de Navarra y Aragón. Elvira y Sol serán reinas. ¡Quién os lo dijera a las puertas de Burgos!',
    'un olor acre sube del fondo. no bebas.':
        'Del fondo sube un olor acre. Hasta las bestias vuelven la cabeza. No bebas del pozo.',
    'un surco en la piedra. alguien ha movido el atril.':
        'En la losa hay un surco reciente. Quien arrastró el atril volvió a ponerlo en su sitio.',
    'el abad baja la voz. el rey nos vigila, rodrigo. sin oro, como dare pan a vuestras hijas?':
        'Don Sancho habla en voz baja. "El rey tiene ojos hasta en el claustro. Y sin oro, Rodrigo, ¿cómo daré pan a vuestras hijas?"',
    'la espuma arrastra un remo partido. mas alla se ve la flota.':
        'La espuma deja un remo partido a tus pies. Mar adentro, la flota de Búcar se acerca a la costa.',
    'senor, confiadme el pendon. si esperais mucho saldre solo!':
        '"Señor, confiadme la enseña. Si esperáis mucho, ¡juro a Dios que saldré solo!" Pero Bermúdez apenas contiene su caballo.',
    'bucar te llama desde la orilla. tienes tizona cenida?':
        'Búcar grita tu nombre a la orilla del mar. ¿Llevas a Tizona ceñida?',
}

# On revisiting a place, use the first milestone reached in this list.
# This is pure presentation. Undo and saved games need no extra state.
AFTER = [
    (3, 5, "Babieca reconoce la puerta. Ahora lleva tu silla. Un tirón de las riendas y estaréis de nuevo en camino."),
    (6, 25, "Raquel e Vidas vigilan las arcas. Un año han de durar esos sellos. Si los rompes, estarás perdido."),
    (6, 3, "Brilla la cera de los sellos. Ya puedes empeñar las arcas. Abrirlas te costaría la honra."),
    (8, 4, "Los marcos están en buenas manos. Jimena te sigue con los ojos hasta el recodo del camino."),
    (12, 10, "Ya va Minaya camino de la corte. A ti te espera el conde en el pinar de Tévar, al sur."),
    (13, 6, "En la puerta de Castejón monta guardia uno de los tuyos. El botín se reparte en el patio, al este."),
    (15, 8, "Un cuervo picotea el campo vacío. Desde la frontera, al oeste, puedes enviar las parias al rey."),
    (15, 7, "Alcocer es tuya. Por el este llega un rumor de cascos. Fariz y Galve vienen a recobrar la villa."),
    (16, 8, "Se ha posado el polvo. Entre los pendones caídos sigue en pie la enseña de Pero Bermúdez."),
    (19, 11, "De mano en mano sube el cántaro. La hueste bebe por fin del pozo sin miedo."),
    (20, 12, "Las puertas de Valencia siguen abiertas. Un niño ensaya con una caña el saludo que te hace la guardia."),
    (22, 30, "El león ronca a la sombra del mirador. Nadie ha vuelto a sentarse en el escaño de los infantes."),
    (22, 17, "¡La jaula está abierta! El león avanza por el salón. Un infante se ha metido bajo el escaño. El otro ni se ve."),
    (23, 15, "De la flota de Búcar quedan tablas y velas en la arena. El mar ya no trae más que espuma."),
    (26, 15, "El pabellón de Búcar ha caído. Al este, en la vega del Tajo, espera el rey Alfonso."),
    (27, 17, "De los festejos sólo quedan las mesas vacías. Tus hijas tomaron el camino de Corpes. ¿Qué habrá sido de ellas?"),
    (28, 18, "Tus hijas están a salvo. En Toledo te pedirán pruebas. ¿Llevas las cinchas y los jirones?"),
    (29, 35, "El rey ha aceptado el riepto. Arriba, tus campeones aguardan sus espadas."),
    (30, 18, "De nuevo mana la fuente en silencio. Elvira y Sol van camino de Valencia con Félez Muñoz."),
    (31, 20, "Se acallan los gritos. Los de Carrión se van sin mirar atrás. Tus hijas esperan al este."),
]
