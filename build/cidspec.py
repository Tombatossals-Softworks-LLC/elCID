#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""EL CID CAMPEADOR - single source of truth.
Rooms/items/vocab/rules -> (a) Python reference engine + critical-path autotest
(proves winnability & lose conditions), (b) C64 BASIC v2 DATA (build_bas.py).
Flags are integer indices 1..63. Items 1..NI. Scenery nouns = 100+."""

# ----- verb codes (synonyms share a code) -----
VERB = {}
def vset(code, *ws):
    for w in ws: VERB[w] = code
vset(1,"mira","habla","hablar","examina","ex","observa","ver","mirar","registra","inspecciona")
vset(2,"coge","toma","tomar","agarra","recoge","coger")
vset(3,"deja","suelta","soltar","tira","dejar")
vset(4,"inventario","inv","i","objetos","bolsa")
vset(5,"ve","ir","anda","camina","cabalga","vete","cruza","cruzar","entra","sal")
vset(6,"abre","abrir","destapa")
vset(8,"da","entrega","ofrece","dar","paga")
vset(9,"usa","usar","emplea")
vset(11,"mete","meter","pon","poner","introduce")
vset(12,"ayuda","help","pista")
# specials
vset(20,"lee","leer")
vset(21,"monta","cabalgar","ensilla","montar")
vset(22,"llena","llenar","rellena")
vset(23,"sella","sellar","cierra","clava")
vset(24,"empena","empenna","empenia","fia","prenda")
vset(25,"reza","rezar","ora","duerme","duermes","suena")
vset(26,"ataca","asalta","asedia","cerca","sitia","lidia","vence","conquista","lucha","combate","carga","atacar")
vset(27,"finge","fingir","simula","retira")
vset(28,"convida","invita","libera","perdona")  # courtesy to Berenguer
vset(29,"echa","purga","purgar","vierte","arroja")
vset(30,"asoma","otea","alza")  # subir al mirador (asoma to avoid dir clash)
vset(31,"cine","cinne","cina","cennir")  # cenir tizona
vset(32,"casa","casar","desposa")
vset(33,"rescata","auxilia")  # socorrer (socorre maps below too)
vset(33,"socorre","socorrer","salva","salvar")
vset(34,"ata","atar","traba")  # atar barba
vset(35,"exige","exigir","reclama","pide","demanda")
vset(36,"muestra","mostrar","presenta","esgrime")
vset(37,"reta","retar","riepta","desafia")
vset(38,"acepta","aceptar","consiente")
vset(39,"espera","esperar","aguarda")
vset(40,"envia","enviar","manda","despacha")
vset(41,"fuerza","forzar","derriba","rompe")
vset(42,"besa","besar")
vset(43,"mueve","mover","aparta","empuja")
vset(44,"cava","cavar","escarba","excava")
vset(45,"doma","domar","amansa","sujeta")   # el leon del alcazar
vset(46,"graba","grabar","guarda")          # save game (BASIC file I/O special)
vset(47,"recupera","recuperar","restaura")  # load game (BASIC file I/O special)
# --- easter-egg verbs (state-neutral; global jokes live in the BASIC dispatch,
#     contextual ones in the rule table below) ---
vset(48,"xyzzy","plugh","abracadabra")
vset(49,"canta","cantar","recita")
vset(50,"baila","bailar","danza")
vset(51,"saluda","hola","salve")
vset(52,"mesa","mesar")
vset(53,"bebe","beber","sorbe")   # beber (era codigo 45: chocaba con doma)

# ----- items: id: (name, [syn], start_room, takeable, exam) -----
ITEMS = {
 1:("manto",["capa"],1,1,"tu manto de pieles, raido por los caminos del destierro."),
 2:("carta",["bando","pergamino","edicto"],1,1,"el bando del rey: destierro en nueve dias. la injusticia quema."),
 3:("babieca",["caballo","corcel","bayo"],3,0,"babieca, tu bayo de ojos de fuego. ni el rey tuvo tal caballo."),
 4:("silla",["montura","arnes"],3,1,"silla de guerra, de cuero y hierro. sin ella no hay jinete."),
 5:("ensena",["pendon","bandera","sena"],4,1,"tu ensena verde, la que jamas fue vencida en campo."),
 6:("pan",["hogaza"],5,1,"la hogaza que te fio antolinez cuando burgos te cerro la puerta."),
 7:("vino",["odre"],5,1,"un odre del buen vino de castilla, para el largo camino."),
 8:("arcas",["arcas","cofres","cajas"],6,0,"dos arcas de roble. tras el sello, abrirlas seria tu ruina."),
 9:("arena",["arena","tierra"],7,1,"arena del arlanzon. pesa como el oro."),
 10:("tienda",["tienda","jaima"],7,0,"tu tienda de campanna, que ha visto cien fronteras."),
 11:("reliquia",["reliquia","hueso"],0,1,"reliquia de san pedro. purifica las aguas."),
 12:("vianda",["comida","provision"],10,1,"vianda y grano para la hueste, que ha de comer antes del cerco."),
 13:("cuerda",["soga","maroma"],10,1,"cuerda de canamo. sirve para escalar un muro."),
 14:("oro",["cofre","marcos","dinero","seiscientos"],0,1,"seiscientos marcos en un cofre, prestados sobre las arcas."),
 15:("botin",["botin","despojos"],14,1,"rico botin de castejon: oro, panos y armas moras."),
 16:("parias",["parias","tributo"],0,1,"las parias para el rey alfonso."),
 17:("colada",["colada"],0,1,"colada, ganada al conde de barcelona en el pinar de tevar."),
 18:("aval",["salvoconducto","salvo"],0,1,"el salvoconducto del rey para traer a los tuyos a valencia."),
 19:("cidra",["cidra","fruta","limon"],19,1,"una cidra amarga. su zumo purga el agua emponzonada."),
 20:("gala",["bodas","boda"],24,1,"el manto de bodas, todo de oro, para elvira y sol."),
 21:("tizona",["tizona","espada"],25,1,"tizona, que vale mas que mil marcos de oro. su hoja arroja lumbre."),
 22:("alfanje",["despojo"],0,1,"rico alfanje, despojo de fariz en el campo de alcocer."),
 23:("cimitarra",["dones","presente"],0,1,"la cimitarra del rey bucar, don digno de un rey."),
 24:("pabellon",["seda"],0,1,"el pabellon de bucar, de oro y seda, tomado en la playa."),
 25:("jirones",["jiron","roto"],28,1,"el manto roto en corpes: prueba de la afrenta de los infantes."),
 26:("cinchas",["cinchas","correas"],28,1,"las cinchas de los infantes. llevalas a las cortes."),
 27:("agua",["agua"],30,1,"agua de la fuente del robledo, para volver en si a tus hijas."),
 28:("corona",["corona"],0,1,"corona de navarra: tus hijas seran reinas."),
 29:("moneda",["moneda"],0,1,"un rey godo en el anverso. su nombre se ha borrado."),
 30:("joya",["votiva"],0,1,"corona votiva visigoda, de oro y esmeraldas. tesoro secreto."),
}
NI = max(ITEMS)
INAME = {i: ITEMS[i][0] for i in ITEMS}

# scenery nouns (code 100+) -> just examinable / rule targets
SCEN = {}
def sset(code,*ws):
    for w in ws: SCEN[w]=code
sset(101,"corneja","ave","pajaro")
sset(102,"nina","ninna")
sset(103,"antolinez","martin","burgales")
sset(104,"sauce","arenal","glera")
sset(105,"altar","cristo")
sset(106,"jimena","esposa","dona")
sset(107,"abad","sancho","monje")
sset(108,"mirador","torre","ventana")
sset(109,"pozo","brocal")
sset(110,"mar","playa","olas")
sset(111,"atril","facistol")
sset(112,"jeronimo","obispo")
sset(113,"barba")
sset(114,"infantes","carrion","fernando","diego")
sset(115,"rey","alfonso")
sset(116,"minaya","fanez","alvar")
sset(117,"pero","bermudez","bermuez")
sset(118,"berenguer","conde")
sset(119,"puerta","puertas")
sset(120,"leon","fiera","melena","jaula")
sset(121,"moros","cautivos","labradores","aldea")  # senda a levante (r18)
sset(122,"flota","velas","naves","armada")          # playa, flota de bucar (r23)

sset(123,"hijas","elvira","sol")
sset(124,"espadas")
sset(125,"bucar")

# ----- room descriptions (tight, '/'-separated lines, no accents) -----
# (name, desc, exits dict, start items list, scene-key)
import json, os
_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, "canon.json")) as _f:
    RM = json.load(_f)["rooms"]
DESC = {}
def setdesc(rid, d): DESC[rid]=d
# The description stays on screen after an action. Avoid naming an item as
# present when the player may already be carrying it.
setdesc(1,"el hogar, frio. las perchas, vacias./grazna una corneja. abajo relincha/babieca. al este queda burgos.")
setdesc(2,"desde las ventanas te ven partir./dios, que buen vassallo!")
setdesc(3,"en la cuadra, babieca golpea el/suelo. conoce el paso de su amo.")
setdesc(4,"burgos te cierra sus puertas. sale/una nina. si fuerzas la entrada,/pierdes la honra.")
setdesc(5,"nadie te mira a los ojos. solo/martin antolinez se acerca con pan/y un ardid.")
setdesc(6,"raquel e vidas cuentan marcos./si abres las arcas selladas,/te perdera el engano.")
setdesc(7,"en la glera del arlanzon, un sauce/hunde las raices en arena suelta.")
setdesc(8,"el abad de cardena guarda a jimena/y a tus hijas. falta el oro.")
setdesc(9,"la cera gotea en el altar. jimena/reza ante el cristo de marfil.")
setdesc(10,"bodega de cardena. entre tinajas,/grano y aperos de la hueste.")
setdesc(11,"la corriente del duero ruge./cruzar sin babieca o sin ensena/es morir.")
setdesc(12,"al norte, castejon. al este,/alcocer. aqui espera minaya las/parias del botin para el rey.")
setdesc(13,"al alba un portillo de castejon/se abre al mercado.")
setdesc(14,"castejon es tuya. en el corral/piafan los caballos.")
setdesc(15,"alcocer se alza sobre el jalon./si pudieras atraer a sus hombres/fuera del muro...")
setdesc(16,"fariz y galve forman en el llano./pero bermudez aguarda tu senal.")
setdesc(17,"en el pinar de tevar, el conde/berenguer te corta el paso.")
setdesc(18,"huele a azahar. labradores moros/huyen de tu mesnada.")
setdesc(19,"la huerta. un pozo de marmol./dicen que su agua mata.")
setdesc(20,"valencia tras sus altos muros./un cerco largo rendira la plaza.")
setdesc(21,"tiendas al viento. minaya trae/nuevas del rey. la hueste pide pan.")
setdesc(22,"desde el mirador se ve la mar./junto al escano, la jaula del leon.")
setdesc(23,"la playa. velas en el horizonte./la flota de bucar.")
setdesc(24,"camara de elvira y sol./entre risas se habla de bodas.")
setdesc(25,"el tesoro del alcazar. un atril,/arcas y un tahali en la pared.")
setdesc(26,"en la playa te reta bucar. el/obispo jeronimo pide lid. si luchas/sin cenir tizona, moriras.")
setdesc(27,"el rey alfonso recibe a tu hueste./se habla de perdon y de bodas.")
setdesc(28,"robledo de corpes. una huella de/sangre baja hasta la fuente.")
setdesc(29,"cortes de toledo. los infantes/palidecen. retarlos sin recobrar/las espadas te costara la honra.")
setdesc(30,"al pie de una fuente yacen tus/hijas, elvira y sol.")
setdesc(31,"los campeones te tienden las manos./enfrente, los de carrion.")
setdesc(32,"valencia en fiesta. navarra y/aragon piden la mano de tus hijas.")

# AYUDA / PISTA adds local clues to the three lines of general controls.
# A slash is a hard line break. Keep each clue within two 36-column lines.
HINTS = {
    1: "lee el bando. baja a la cuadra.",
    2: "al este, burgos. al oeste, vivar.",
    3: "con la silla ya puedes montar.",
    4: "habla con la nina. lleva tu pendon.",
    5: "habla con el burgales.",
    6: "antolinez sabe que meter dentro./llena, sella y empena.",
    7: "cava junto al sauce.",
    8: "da oro al abad. mira en la bodega.",
    9: "mira el altar de cerca.",
    10: "lleva cuerda y vianda.",
    11: "duerme antes de cruzar.",
    12: "vence en ambas villas./envia las parias desde aqui.",
    13: "espera. con cuerda podras asaltar.",
    14: "minaya espera tu botin al sur/de castejon.",
    15: "finge la retirada. luego asalta.",
    16: "da tu ensena. luego ataca.",
    17: "convida al conde o vence en lid.",
    18: "convida a quienes huyen.",
    19: "echa cidra o una reliquia al pozo.",
    20: "asalta cuando tengas agua sana.",
    21: "habla con minaya. da vianda.",
    22: "asoma al mirador. si la fiera sale,/domala sin armas.",
    23: "mira la flota. al este, bucar.",
    24: "lleva la gala a las bodas.",
    25: "mueve el atril.",
    26: "cine tizona. vence a bucar.",
    27: "da dones o besa al rey. con la gala/casa a tus hijas.",
    28: "lleva ambas pruebas. baja al agua.",
    29: "ata tu barba. exige tus espadas./muestra los jirones. reta.",
    30: "coge agua. socorre a tus hijas.",
    31: "da cada espada. luego lidia.",
    32: "acepta las nuevas bodas.",
}

SCENE = {r["id"]: r.get("scene","") for r in RM}
EXITS = {r["id"]: r.get("exits",{}) for r in RM}
ROOMITEMS = {i: [] for i in range(1,33)}
for i in ITEMS:
    s=ITEMS[i][2]
    if isinstance(s,int) and s>0: ROOMITEMS[s].append(i)
NR=32

# ----- RULES (data-driven; same logic runs in Python ref-engine and C64 BASIC) -----
# 1 antolinez 2 arcas_llenas 3 arcas_selladas 4 familia_segura 5 babieca 6 castejon
# 7 alcocer 8 fariz 9 colada 10 parias 11 pozo 12 valencia 13 salvo 14 familia_val
# 15 bucar 16 perdon 17 bodas 18 hijas_salvadas 19 espadas 20 honra 21 barba
# 22 moneda 23 ensena 24 angel 25 oro 26 reliquia 27 joya 28 vianda 29 clemencia
# 30 leon 31 tizona cenida 32 alba 33 retirada 34 prueba 35 riepto
# 36 tizona entregada 37 colada entregada
MAXFLAG = 37
R=[]
def rule(room,v,o,need=(),forbid=(),setf=(),give=0,give2=0,take=0,msg="",kind=0,needi=0):
    R.append(dict(room=room,v=v,o=o,need=list(need),forbid=list(forbid),setf=list(setf),
                  give=give,give2=give2,take=take,msg=msg,kind=kind,needi=needi))
# movement gates: (room,dir) -> dict(needf, needi, lose, msg)
GATE = {}
def gate(room, direction, flags, msg, item=0, lose=False):
    assert direction in EXITS[room] and (room, direction) not in GATE
    GATE[room, direction] = dict(needf=flags, needi=item, lose=lose, msg=msg)

gate(8, "s", [4], "el abad necesita oro para cuidar de los tuyos.")
gate(11,"e", [5], "sin caballo o sin ensena, la hueste se dispersa. el duero te arrastra. fin.", item=5, lose=True)
# Do not let someone who dropped the banner on the far bank strand it
# behind the lethal crossing by walking back to Cardena.
gate(12,"o", [], "recoge la ensena antes de volver al duero.", item=5)
gate(13,"e", [6], "aun no has tomado castejon.")
gate(15,"e", [7], "antes has de tomar alcocer.")
gate(17,"e", [9,10], "para ir a levante, gana colada y envia las parias al rey.")
gate(20,"e", [12], "primero rinde valencia.")
gate(23,"e", [14], "busca a los tuyos en el mirador.")
gate(26,"e", [15], "bucar sigue en pie.")
gate(27,"e", [17], "aun no se han celebrado las bodas.")
gate(29,"u", [35], "sin reto no hay duelo.")
gate(31,"e", [20], "la lid aun no se ha decidido.")

# --- cantar 1: el destierro ---
rule(1,20,2,msg="por orden del rey, en nueve dias dejaras castilla. la cera lleva el sello de alfonso.")
rule(1,1,101,msg="a la diestra al salir de vivar. a la siniestra al entrar en burgos. mal aguero.")
rule(3,21,3,forbid=[5],setf=[5],needi=4,msg="aprietas la cincha y montas. babieca hoza la tierra. ahora, a burgos!")
rule(3,21,3,forbid=[5],msg="a pelo? coge la silla primero.")
rule(3,8,3,msg="dar a babieca? ni a un rey!")
rule(4,1,102,msg="la nina tiene nueve anos. cid, el rey nos veda acogerte so pena de los ojos. id, y dios os valga.")
rule(4,41,119,kind=1,msg="la puerta cede. tras ella, la nina llora. uno a uno tus hombres te dejan. sin honra no hay cid. fin.")
rule(5,1,103,setf=[1],msg="antolinez murmura: llena de arena las arcas, sellalas como oro y empenalas a raquel e vidas.")
rule(7,44,0,forbid=[22],give=29,setf=[22],msg="cavas bajo el sauce. entre dos raices asoma el perfil de un rey godo. una moneda de oro!")
rule(7,1,104,msg="la primera lluvia ha dejado la arena blanda. buen sitio para cavar.")
rule(6,22,8,need=[1],forbid=[2],setf=[2],take=9,needi=9,msg="llenas las arcas de arena. apenas puedes levantar una.")
rule(6,23,8,need=[2],forbid=[3],setf=[3],msg="un clavo. otro. derrites la cera y sellas las arcas. no las abras!")
rule(6,24,8,need=[3],forbid=[25],setf=[25],give=14,msg="seiscientos marcos de oro. raquel e vidas juran no abrir las arcas en un anno. rumbo a cardena!")
rule(6,6,8,forbid=[3],msg="aun no hay sello. antolinez conoce el ardid.")
rule(6,6,8,kind=1,msg="un hilo de arena cae al suelo. los dos prestamistas te miran. nadie volvera a fiarte un maravedi. fin.")
rule(8,8,14,forbid=[4],setf=[4],take=14,needi=14,msg="el abad recibe el oro. jimena y tus hijas quedan a salvo en cardena.")
rule(8,1,106,msg="jimena llora: merced, cid, en buen hora cinxiestes espada! os partis como la una de la carne.")
rule(9,1,105,forbid=[26],setf=[26],give=11,msg="tras el altar hallas una reliquia de san pedro. dicen que limpia hasta el agua envenenada.")
rule(9,25,0,msg="rezas de hinojos. la llama de un cirio se endereza.")
rule(11,25,0,forbid=[24],setf=[24],msg="el angel gabriel te habla en suenos: cabalga, cid, que todo te ira bien. despiertas al alba.")
rule(13,39,0,forbid=[6],setf=[32],msg="un carro de heno entra al mercado. los guardias miran al portillo. ahora!")
rule(13,26,0,need=[32],forbid=[6],setf=[6],needi=13,msg="echas la cuerda y escalas el muro sin ser visto. castejon cae sin perder un hombre. al botin!")
rule(13,26,0,forbid=[6],msg="necesitas cuerda de cardena y esperar a que se abra el mercado.")
rule(15,27,0,forbid=[7],setf=[33],msg="levantas el campo. salen tras de ti hasta los guardias de la puerta...")
rule(15,26,0,need=[33],forbid=[7],setf=[7],msg="vuelves grupas y entras a galope. alcocer es tuya. al este acuden fariz y galve.")
rule(15,26,0,forbid=[7],msg="demasiados guardias. finge que te retiras.")
rule(16,8,5,forbid=[23],setf=[23],needi=5,msg="das la ensena a pero bermudez. no la metais en lid sin mi mandado!")
rule(16,26,0,need=[5,23],forbid=[8],setf=[8],give=22,msg="tu ensena cruza el campo. tras ella, seiscientos jinetes. fariz y galve huyen! vuelve a la frontera y envia las parias.")
rule(16,26,0,forbid=[23],msg="da antes tu ensena a pero bermudez.")
rule(17,28,118,forbid=[9],setf=[9],give=17,msg="el conde rehusa el pan del vencido. le ofreces el del hombre libre. come y te entrega colada.")
rule(17,26,0,forbid=[9],setf=[9],give=17,msg="vences al conde. tomas su espada colada y lo dejas marchar.")
rule(12,40,16,need=[8],forbid=[10],setf=[10],take=15,needi=15,msg="minaya lleva a alfonso su parte del botin. ya puedes partir al sur.")
rule(12,40,16,forbid=[10],msg="lleva el botin de castejon y vence a fariz y galve antes de enviar las parias.")

# --- cantar 2: valencia ---
rule(18,28,121,forbid=[29],setf=[29],msg="compartes tu pan. quedad en paz, que conmigo nada perdereis. los labradores vuelven a sus campos.")
rule(21,1,116,need=[10],forbid=[13],setf=[13],give=18,msg="minaya trae el sello de alfonso! con este salvoconducto, jimena y tus hijas podran venir.")
rule(21,8,12,forbid=[28],setf=[28],take=12,needi=12,msg="repartes la vianda. de tienda en tienda se oye: en buen hora nascio!")
rule(19,53,109,forbid=[11],kind=1,msg="bebes. al anochecer te abrasa la fiebre. al alba doblan las campanas. fin.")
rule(19,29,11,forbid=[11],setf=[11],take=11,needi=11,msg="la reliquia se hunde. el agua vuelve a ser clara y dulce.")
rule(19,29,19,forbid=[11],setf=[11],take=19,needi=19,msg="exprimes la cidra. el zumo amarga el agua, pero ya es segura.")
rule(19,29,109,forbid=[11],msg="echa al pozo la cidra o la reliquia.")
rule(19,53,109,need=[11],msg="bebes a grandes tragos. el agua esta sana.")
rule(20,26,0,need=[11],forbid=[12],setf=[12],msg="pasan los meses. una manana tu pendon ondea sobre la torre. valencia es tuya, cid!")
rule(20,26,0,forbid=[12],msg="sin agua sana enferma la hueste. purga el pozo de la huerta.")
rule(22,1,108,msg="desde aqui se ve el camino de castilla. asomate.")
rule(22,30,108,forbid=[13],msg="minaya trae el salvoconducto al real. buscalo al norte de la huerta.")
rule(22,30,108,need=[12,13],forbid=[14],setf=[14],msg="dos ninas corren por la calzada. tras ellas, jimena! a vos, mugier ondrada, valencia por morada!")
rule(22,1,120,need=[30],msg="el leon duerme a tus pies.")
rule(22,45,120,need=[30],msg="ya esta manso.")
rule(22,1,120,need=[17],forbid=[30],msg="el leon anda suelto! fernando se mete bajo el escano. diego se esconde tras el lagar. la fiera te mira.")
rule(22,45,120,need=[17],forbid=[30],setf=[30],msg="le tomas la melena. baja la cabeza y te sigue hasta la jaula. todos rien al ver salir a los infantes. ellos no lo olvidaran.")
rule(22,1,120,forbid=[17],msg="entre dos barrotes asoma una garra enorme.")
rule(22,45,120,forbid=[17],msg="duerme. por ahora...")
rule(22,26,120,need=[17],forbid=[30],msg="guarda tizona. el cid no mata leones. los doma.")
rule(22,26,120,need=[30],msg="dejalo dormir.")
rule(3,42,3,msg="babieca resopla, digno, y te perdona la confianza.")
rule(29,52,113,msg="la barba del cid nadie oso mesarla jamas.")
rule(1,25,0,msg="te santiguas. buen viento, campeador.")
rule(25,43,111,forbid=[27],setf=[27],give=30,msg="el atril raspa la losa. detras brilla una corona votiva de los godos, de oro y esmeraldas!")
rule(23,1,122,msg="cincuenta mil vienen por valencia. ni un palmo de mar entre sus velas.")
rule(26,1,112,msg="don jeronimo pide el primer lance: esta lid yo la quiero por mi alma!")
rule(26,31,21,forbid=[15],setf=[31],needi=21,msg="cines tizona. la hoja arroja lumbre. que venga bucar!")
rule(26,26,0,need=[31],forbid=[15],setf=[15],give=23,give2=24,needi=21,msg="tornate, bucar! lo alcanzas junto al mar. ganas su cimitarra y su pabellon. lleva los dones al rey.")
rule(26,26,0,forbid=[15],kind=1,msg="sin tizona cenida no detienes el golpe. valencia cae con su senor. fin.")
rule(27,8,23,need=[15],forbid=[16],setf=[16],take=23,needi=23,msg="entregas la cimitarra. alfonso te abre los brazos. te perdona!")
rule(27,42,115,need=[15],forbid=[16],setf=[16],msg="besas la mano del rey. el te alza y te perdona ante la corte.")
rule(27,8,3,msg="alfonso rehusa: nadie montara ese caballo mejor que vos.")
rule(27,32,123,forbid=[16],msg="antes, el perdon del rey. dale los dones de bucar.")
rule(27,32,123,need=[16],forbid=[17],setf=[17],take=20,needi=20,msg="elvira y sol se casan con los infantes. en plena fiesta llega un jinete: el leon del alcazar anda suelto!")
# --- cantar 3: corpes y cortes ---
rule(28,1,114,need=[17],msg="los infantes huyeron tras azotar a tus hijas. lleva los jirones y las cinchas a las cortes.")
rule(30,33,123,need=[17],forbid=[18],setf=[18],take=27,needi=27,msg="mojas sus labios. elvira abre los ojos. sol te aprieta la mano. viviran, y veran justicia.")
rule(30,8,27,need=[17],forbid=[18],setf=[18],take=27,needi=27,msg="das agua a tus hijas. abren los ojos. estan a salvo.")
rule(29,1,113,msg="crecio en el destierro. atala antes de hablar ante el rey.")
rule(29,34,113,forbid=[21],setf=[21],msg="atas tu barba con un cordon. por aquesta barba que nadie no messo!")
rule(29,35,124,need=[18,21],forbid=[19],setf=[19],needi=26,give=21,give2=17,msg="dejas las cinchas ante el rey. a tu demanda, los infantes devuelven tizona y colada.")
rule(29,35,124,forbid=[19],msg="socorre a tus hijas, trae las cinchas y ata tu barba antes de pedir justicia.")
rule(29,36,25,need=[19],forbid=[34],setf=[34],needi=25,msg="alzas los jirones. ni una voz en la sala. la afrenta queda probada.")
rule(29,37,114,need=[34],forbid=[35],setf=[35],msg="retas a los infantes. dan un paso al frente pero, martin y muno. al palenque!")
rule(29,37,114,forbid=[18],msg="tus hijas yacen en corpes. baja a la fuente y socorrelas.")
rule(29,37,114,need=[18],forbid=[19],kind=1,msg="sin las espadas, los jueces te toman por loco. pierdes pleito y honra. fin.")
rule(29,37,114,need=[19],forbid=[34],msg="muestra antes los jirones del manto.")
rule(31,8,21,need=[19],forbid=[36],setf=[36],needi=21,take=21,msg="pero bermudez recibe tizona y mira a fernando.")
rule(31,8,17,need=[19],forbid=[37],setf=[37],needi=17,take=17,msg="das colada a martin antolinez. diego retrocede un paso.")
rule(31,26,0,need=[36,37],forbid=[20],setf=[20],msg="pero vence a fernando, martin a diego y muno a asur. los de carrion quedan por traidores. tu honra resplandece!")
rule(31,26,0,forbid=[20],msg="da tizona y colada a tus campeones.")
rule(32,38,0,need=[20],give=28,kind=2,msg="aceptas las bodas. elvira y sol seran reinas. victoria, campeador!")
rule(19,1,109,forbid=[11],msg="un olor acre sube del fondo. no bebas.")
rule(25,1,111,msg="un surco en la piedra. alguien ha movido el atril.")

rule(8,1,107,forbid=[4],msg="el abad baja la voz. el rey nos vigila, rodrigo. sin oro, como dare pan a vuestras hijas?")
rule(23,1,110,msg="la espuma arrastra un remo partido. mas alla se ve la flota.")
rule(16,1,117,forbid=[23],msg="senor, confiadme el pendon. si esperais mucho saldre solo!")
rule(26,1,125,forbid=[15],msg="bucar te llama desde la orilla. tienes tizona cenida?")

print("spec loaded: rooms=%d items=%d verbs=%d rules=%d gates=%d"%(NR,NI,len(set(VERB.values())),len(R),len(GATE)))
