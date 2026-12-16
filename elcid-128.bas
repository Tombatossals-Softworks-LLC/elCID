4 ri=0:t=0:j=0:cu=0:a$="":cx=0:sc=0:ka=0:ic=0:kc=0:co=0:ho=0:hp=0:he=0:z9=0:l8=0:sb=0:cb=0:dn$="":rt$="":bl$="":cl$="":s$="":dx=0:dy=0:w$="":fc=0:sp=0:c$=""
5 tt$="":dl=0:dz=0:p1=0:mg$="":rx=0:hd=0:va=0:ob=0:dv=0:dr=0:sq=0:w1$="":w2$="":w3$="":rm=0:nx=0:rn$="":rd$="":io$="":xt$="":kf=0:x=0:r=0:d=0:v=0:z$="":s=0:hs=0:t9=0:tk=0:en=0:ev=0:ew=0:em$=""
6 poke53280,0:poke53281,0:printchr$(147);chr$(154);
7 dn$="":for j=1 to 24:dn$=dn$+chr$(17):next:bl$=""
8 rt$="":for j=1 to 39:rt$=rt$+chr$(29):next:for j=1 to 40:bl$=bl$+" ":next
9 cl$=chr$(144)+chr$(5)+chr$(28)+chr$(159)+chr$(156)+chr$(30)+chr$(31)+chr$(158)+chr$(129)+chr$(149)+chr$(150)+chr$(151)+chr$(152)+chr$(153)+chr$(154)+chr$(155)
10 restore:read nr,ni,nu
11 dimvb$(137),vk%(137),vs%(26),no$(130),nk%(130),ns%(26),ru%(nu,7),rs%(nr),ex%(nr,2),il%(ni),fl%(37),in$(ni),nn$(nr),dd$(nr),ms$(ni+nu),ay$(nr)
12 for j=1 to nr:read nn$(j),dd$(j):next:for j=1 to ni+nu:read ms$(j):next
13 for j=1 to ni:read in$(j):next
14 for j=1 to nr:for d=0 to 2:read ex%(j,d):next d:next j
15 for j=1 to ni:read il%(j):next
16 for j=0 to nu-1:for d=0 to 7:read ru%(j,d):next d:next j
17 for j=1 to nr:read rs%(j):next
18 print"un momento, campeador...":fast
19 sb=1024:cb=55296:gw=0:l9=9:ic=sb+920:kc=cb+920:cx=2:poke54295,0:poke54296,15:poke54272,0:poke54279,0:poke54277,9:poke54278,0:poke54273,50
20 for j=0 to 512:read v:poke 4864+j,v:next
21 poke65530,183:poke65531,19
30 nv=0
31 read z$:if z$="*" then 34
32 read cd:nv=nv+1:vb$(nv)=z$:vk%(nv)=cd:goto 31
34 nw=0
35 read z$:if z$="*" then 37
36 read cd:nw=nw+1:no$(nw)=z$:nk%(nw)=cd:goto 35
37 for j=1 to nv:kf=asc(vb$(j))-64:if vs%(kf)=0 then vs%(kf)=j
38 next:for j=1 to nw:kf=asc(no$(j))-64:if ns%(kf)=0 then ns%(kf)=j
39 next:for j=1 to nr:read ay$(j):next
40 slow:gosub 995:gosub 970:rm=1
50 gosub 100
51 gosub 500
52 if gw=0 then 51
53 slow:dx=0:dy=23:co=7:s$=left$("    *  pulsa una tecla  *               ",39):gosub 200
54 get a$:if a$="" then 54
55 printchr$(147)
56 if gw=2 then gosub 84
57 if gw=1 then gosub 61
58 dx=12:dy=24:co=3:s$="pulsa una tecla":gosub 200
59 get a$:if a$="" then 59
60 goto 88
61 ho=-(fl%(24)=1)-(fl%(26)=1)-(fl%(27)=1)-(fl%(22)=1)-(fl%(28)=1)-(fl%(29)=1)-(fl%(30)=1)
68 rm=32:gosub 240
69 gosub 874:dx=15:dy=11:co=7:s$="victoria!":gosub 200
70 dx=7:dy=12:co=15:s$="valencia es del campeador":gosub 200
71 if ho>=6 then 76
72 dx=9:dy=15:co=15:s$="honra del cid: "+chr$(48+ho)+" de 7":gosub 200
73 dx=1:dy=17:co=11:s$="(restan secretos y gestas por hallar)":gosub 200
74 return
76 dx=9:dy=13:co=15:s$="honra del cid: "+chr$(48+ho)+" de 7":gosub 200
77 dx=8:dy=14:co=7:s$="la leyenda del campeador":gosub 200
78 dx=2:dy=16:co=15:s$="hallaste los tesoros de los godos y":gosub 200
79 dx=2:dy=17:co=15:s$="amparaste a moros y a cristianos.":gosub 200
80 dx=2:dy=19:co=7:s$="tus hijas, reinas; de su sangre, dice":gosub 200
81 dx=2:dy=20:co=7:s$="el cantar, naceran reyes de espanna:":gosub 200
82 dx=8:dy=22:co=13:s$="oy los reyes de espanna":gosub 200
83 dx=11:dy=23:co=13:s$="sos parientes son.":gosub 200:return
84 gosub 240:gosub 872:dx=9:dy=11:co=2:s$="has caido, campeador.":gosub 200
85 dx=1:dy=13:co=15:s$="mas tu leyenda no muere con tu cuerpo.":gosub 200
86 dx=3:dy=15:co=7:s$="el que en buen hora cinxo espada.":gosub 200:return
87 run
88 trap 87:if gw=2 then dload"cd"
89 if ho>=6 then dload"cl"
90 dload"cv"
100 printchr$(147);
101 gosub 240:gosub 870
102 gosub 950:gosub 920
103 gosub 106:gosub 210:gosub 280:gosub 104:return
104 dx=0:dy=24:co=11:s$="ayuda=verbos  i=objetos  graba/recupera":gosub 200:return
106 ho=fl%(22)+fl%(24)+fl%(26)+fl%(27)+fl%(28)+fl%(29)+fl%(30)
107 s$=left$(rn$+bl$,29)+"honra "+chr$(48+ho)+"/7"
108 dx=0:dy=10:co=7:s$=chr$(18)+s$:gosub 200:hp=ho:return
200 print chr$(19);left$(dn$,dy);left$(rt$,dx);mid$(cl$,co+1,1);s$;chr$(146);:return
210 tt$=rd$:dl=11:dz=14:co=15:gosub 320:l9=5:return
240 poke251,rm:sys4864:return
280 dx=1:dy=21:co=3:s$=left$("salidas: "+xt$+"                       ",38):gosub 200
281 gosub 930:dx=1:dy=22:co=13:s$=left$(io$+"                                     ",38):gosub 200:return
300 ho=fl%(22)+fl%(24)+fl%(26)+fl%(27)+fl%(28)+fl%(29)+fl%(30):he=(ho>hp)
301 tt$=mg$:dl=16:dz=20:gosub 315:dl=16:co=1:gosub 320:gosub 280
302 if ho=hp then return
303 if he then gosub 866
304 gosub 106:return
315 z9=dl+l9-1:if z9>dz then z9=dz
316 for r=dl to z9:print chr$(19);left$(dn$,r);left$(bl$,39);:next:return
320 p1=1:l8=dl
321 sp=0:for j=p1 to len(tt$):if mid$(tt$,j,1)="/" then sp=j:j=len(tt$)
322 next
323 if sp=0 then s$=mid$(tt$,p1)
324 if sp>0 then s$=mid$(tt$,p1,sp-p1)
325 dx=1:dy=dl:gosub 200:dl=dl+1
326 if sp=0 then l9=dl-l8:return
327 if dl>dz then l9=dl-l8:return
328 p1=sp+1:goto 321
396 if ti<t9 then return
397 t9=ti+12:tk=1-tk:if cu=1 then poke ic+cx,32+128*tk:poke kc+cx,co
398 poke251,rm:poke252,tk:sys5048:return
400 slow:cu=1:co=15:ic=sb+920:kc=cb+920:print chr$(19);left$(dn$,23);mid$(cl$,co+1,1);">";left$(bl$,38);:cx=2
402 get a$:if a$="" then gosub 396:goto 402
403 if a$=chr$(13) then 410
404 if a$=chr$(20) and cx>2 then poke ic+cx,32:cx=cx-1:poke ic+cx,32
405 if a$=chr$(20) then 402
406 if asc(a$)<32 or asc(a$)>95 or cx>35 then 402
407 ka=asc(a$):sc=ka:if ka>63 then sc=ka-64
408 poke ic+cx,sc:poke kc+cx,co:cx=cx+1:poke54276,17:poke54276,16:goto 402
410 poke ic+cx,32:c$="":if cx<3 then return
411 for j=2 to cx-1:sc=peek(ic+j):ka=sc:if sc<32 then ka=sc+64
412 c$=c$+chr$(ka):next:return
500 gosub 400:if c$="" then return
501 fast:c$=c$+" ":j=1:gosub 530:w1$=w$:gosub 530
502 if w$="el" or w$="la" or w$="los" or w$="las" or w$="a" or w$="al" or w$="con" or w$="un" or w$="una" or w$="de" or w$="del" then gosub 530:goto 502
503 w2$=w$
508 w$=w1$:gosub 910:va=fc
509 w$=w2$:gosub 940:ob=fc
510 dv=0:w$=w1$:gosub 900:dv=dr
511 if va=5 then w$=w2$:gosub 900:dv=dr
512 gosub 700:if hd=1 then return
513 if dv>0 then dr=dv:gosub 670:return
514 if va=1 then gosub 600:return
515 if va=2 then gosub 620:return
516 if va=3 then gosub 640:return
517 if va=4 then gosub 660:return
518 if va=12 then mg$=ha$+ay$(rm):gosub 300:return
519 if va=0 then mg$="ese verbo no lo conozco. di ayuda.":gosub 300:gosub 867:return
520 if va=46 then gosub 850:return
521 if va=47 then gosub 860:return
522 if va=48 then mg$="eso funcionaba en otra cueva./aqui se reza.":gosub 300:return
523 if va=49 then mg$="de los sos ojos tan fuertemientre/llorando... el juglar te escucha.":gosub 300:gosub 868:return
524 if va=50 then mg$="bailas. babieca marca el compas.":gosub 300:return
525 if va=51 then mg$="salve, campeador!":gosub 300:return
526 mg$="eso no puedes hacerlo aqui, cid.":gosub 300:gosub 867:return
530 w$="":if j>len(c$) then return
531 if mid$(c$,j,1)=" " then j=j+1:goto 530
532 sp=j
533 if mid$(c$,j,1)<>" " then j=j+1:goto 533
534 w$=mid$(c$,sp,j-sp):j=j+1:return
600 if ob=0 then gosub 100:return
601 if ob>=1 and ob<=ni then 605
602 mg$="nada de particular hay en ello.":gosub 300:gosub 867:return
605 if il%(ob)=rm or il%(ob)=-1 then rx=ob:gosub 960:gosub 300:return
606 mg$="eso no lo ves por aqui.":gosub 300:gosub 867:return
620 if ob<1 or ob>ni then mg$="coger, que cosa?":gosub 300:return
621 if il%(ob)=-1 then mg$="ya lo llevas contigo.":gosub 300:return
622 if il%(ob)<>rm then mg$="eso no lo ves por aqui.":gosub 300:gosub 867:return
623 if ob=3 or ob=8 or ob=10 then mg$="eso no has de llevarlo.":gosub 300:gosub 867:return
624 il%(ob)=-1:mg$="tomas "+in$(ob)+".":gosub 300:return
640 if ob<1 or ob>ni then mg$="dejar, que cosa?":gosub 300:return
641 if il%(ob)<>-1 then mg$="eso no lo llevas.":gosub 300:return
642 il%(ob)=rm:mg$="dejas "+in$(ob)+".":gosub 300:return
660 mg$="llevas":sq=6:for j=1 to ni:if il%(j)<>-1 then 664
661 w$=" ":if sq+len(in$(j))>37 then w$="/":sq=-1
662 mg$=mg$+w$+in$(j):sq=sq+1+len(in$(j))
664 next:if mg$="llevas" then mg$="nada llevas contigo."
665 gosub 300:return
670 if rm=8 and dr=2 then if fl%(4)=0 then mg$="el abad necesita oro para cuidar de/los tuyos.":gosub 300:return
671 if rm=11 and dr=3 then if fl%(5)=0 or il%(5)<>-1 then mg$="sin caballo o sin ensena, la hueste/se dispersa. el duero te arrastra./fin.":gw=2:gosub 300:return
672 if rm=12 and dr=4 then if il%(5)<>-1 then mg$="recoge la ensena antes de volver al/duero.":gosub 300:return
673 if rm=13 and dr=3 then if fl%(6)=0 then mg$="aun no has tomado castejon.":gosub 300:return
674 if rm=15 and dr=3 then if fl%(7)=0 then mg$="antes has de tomar alcocer.":gosub 300:return
675 if rm=17 and dr=3 then if fl%(9)=0 or fl%(10)=0 then mg$="para ir a levante, gana colada y/envia las parias al rey.":gosub 300:return
676 if rm=20 and dr=3 then if fl%(12)=0 then mg$="primero rinde valencia.":gosub 300:return
677 if rm=23 and dr=3 then if fl%(14)=0 then mg$="busca a los tuyos en el mirador.":gosub 300:return
678 if rm=26 and dr=3 then if fl%(15)=0 then mg$="bucar sigue en pie.":gosub 300:return
679 if rm=27 and dr=3 then if fl%(17)=0 then mg$="aun no se han celebrado las bodas.":gosub 300:return
680 if rm=29 and dr=5 then if fl%(35)=0 then mg$="sin reto no hay duelo.":gosub 300:return
681 if rm=31 and dr=3 then if fl%(20)=0 then mg$="la lid aun no se ha decidido.":gosub 300:return
682 t=ex%(rm,int((dr-1)/2)):nx=t and 63:if dr=2*int(dr/2) then nx=int(t/64)
683 if nx=0 then mg$="por ahi no hay camino, cid.":gosub 300:gosub 867:return
684 rm=nx:gosub 100:return
700 hd=0:for ri=rs%(rm) to nu-1
701 if ru%(ri,0)<>rm then 716
702 if ru%(ri,1)<>va then 720
703 if ru%(ri,2)<>0 and ru%(ri,2)<>ob then 720
704 t=ru%(ri,3)
705 if t>0 then if fl%(t and 63)=0 then 720
706 if t>63 then t=int(t/64):goto 705
707 t=ru%(ri,4) and 63:if t>0 then if fl%(t)=1 then 720
708 t=int(ru%(ri,6)/32):if t>0 then if il%(t)<>-1 then 720
709 t=int(ru%(ri,4)/64):if t>0 then fl%(t)=1
710 t=ru%(ri,5):if t>0 then il%(t and 31)=-1:if t>31 then il%(int(t/32))=-1
711 t=ru%(ri,6) and 31:if t>0 then il%(t)=0
713 rx=200+ri:gosub 960:gosub 300:hd=1
714 if ru%(ri,7)=1 then gw=2
715 if ru%(ri,7)=2 then gw=1
716 ri=nu
720 next ri:return
850 open15,8,15:open2,8,2,"@0:partida,s,w"
851 print#2,rm:for j=0 to 37:print#2,fl%(j):next:for j=1 to ni:print#2,il%(j):next
852 close2:input#15,en,em$,ev,ew:close15:mg$="partida grabada en disco."
853 if en>19 then mg$="no pude grabar. hay disco?"
854 gosub 300:return
860 open15,8,15:open2,8,2,"partida,s,r":input#15,en,em$,ev,ew
861 if en>19 then close2:close15:mg$="no hay partida grabada.":gosub 300:return
862 input#2,rm:for j=0 to 37:input#2,fl%(j):next:for j=1 to ni:input#2,il%(j):next
863 close2:close15:gosub 100:mg$="partida recuperada. adelante!":gosub 300:return
866 poke53280,7:for j=1 to 6:poke54273,28+j*11:poke54276,17:for x=1 to 22:next:poke54276,16:next:poke53280,0:return
867 poke54273,6:poke54276,33:for x=1 to 45:next:poke54276,32:return
868 for j=1 to 3:poke54273,18+j*13:poke54276,17:for x=1 to 45:next:poke54276,16:next:return
870 poke54273,10:poke54276,33:for x=1 to 12:next:poke54276,32:poke54273,7:poke54276,33:for x=1 to 12:next:poke54276,32:return
872 for j=30 to 4 step-2:poke53280,2:poke54273,j:poke54276,33:for x=1 to 15:next:poke53280,0:for x=1 to 15:next:next:poke54276,32:return
874 for j=1 to 6:poke53280,1:poke54273,asc(mid$("aeiror",j,1))-48:poke54280,7:poke54276,17:poke54283,33:for x=1 to 55:next:poke53280,0:poke54276,16:poke54283,32:next:return
878 if ti<t8 then return
879 t8=ti+10:mu=mu+1:if mu>24 then mu=1:gosub 883
880 poke54273,asc(mid$(tm$,mu,1))-48:poke54276,16:poke54276,17
881 if (mu and 3)=1 then poke54283,32:poke54283,33
882 return
883 a9=a9+1:if a9>7 then a9=0
884 rm=asc(mid$("148;?dfp",a9+1,1))-48:gosub 240:gosub 978:return
900 dr=0
901 if w$="n" or w$="norte" then dr=1
902 if w$="s" or w$="sur" then dr=2
903 if w$="e" or w$="este" then dr=3
904 if w$="o" or w$="oeste" then dr=4
905 if w$="sube" or w$="arriba" then dr=5
906 if w$="baja" or w$="abajo" then dr=6
907 return
910 fc=0:if w$="" then return
911 kf=asc(w$):if kf<65 or kf>90 then return
912 j=vs%(kf-64):if j=0 then return
913 if w$=vb$(j) then fc=vk%(j):return
914 j=j+1:if j<=nv then if asc(vb$(j))=kf then 913
915 return
920 xt$="":t=ex%(rm,0):if t and 63 then xt$="norte "
921 if t>63 then xt$=xt$+"sur "
922 t=ex%(rm,1):if t and 63 then xt$=xt$+"este "
923 if t>63 then xt$=xt$+"oeste "
924 t=ex%(rm,2):if t and 63 then xt$=xt$+"arriba "
925 if t>63 then xt$=xt$+"abajo "
927 if xt$="" then xt$="ninguna"
928 return
930 io$="":for j=1 to ni:if il%(j)=rm then io$=io$+in$(j)+" "
931 next
932 if io$<>"" then io$="ves: "+io$
934 return
940 fc=0:if w$="" then return
941 kf=asc(w$):if kf<65 or kf>90 then return
942 j=ns%(kf-64):if j=0 then return
943 if w$=no$(j) then fc=nk%(j):return
944 j=j+1:if j<=nw then if asc(no$(j))=kf then 943
945 return
950 rn$=nn$(rm):rd$=dd$(rm):return
960 if rx>=200 then mg$=ms$(ni+1+rx-200):return
961 mg$=ms$(rx):return
970 gosub 980:return
977 dx=0:co=0:dy=1:s$=chr$(18)+left$(bl$,40):gosub 200:dy=2:s$=chr$(18)+left$(bl$,40):gosub 200:return
978 gosub 977:dx=14:dy=1:co=7:s$="e l   c i d":gosub 200:dx=11:dy=2:co=7:s$="c a m p e a d o r":gosub 200:return
980 rm=1:gosub 240
981 gosub 978
982 dx=4:dy=11:co=1:s$="de los sos ojos tan fuertemientre":gosub 200
983 dx=4:dy=12:co=1:s$="llorando, tornava la cabeza e":gosub 200
984 dx=4:dy=13:co=1:s$="estabalos catando. dios, que buen":gosub 200
985 dx=4:dy=14:co=1:s$="vassallo, si oviesse buen sennor!":gosub 200
986 dx=3:dy=16:co=15:s$="rodrigo diaz, desterrado, ha de ganar":gosub 200
987 dx=3:dy=17:co=15:s$="valencia, casar sus hijas y vengar su":gosub 200
988 dx=3:dy=18:co=15:s$="honra. ordenes de dos palabras:":gosub 200
989 dx=3:dy=19:co=15:s$="coge espada, ve norte. (ayuda=verbos)":gosub 200
990 dx=6:dy=21:co=3:s$="(c) 2026 tombatossals softworks":gosub 200
991 dx=6:dy=23:co=7:s$="* pulsa una tecla, campeador *":gosub 200
992 cu=0:mu=0:t8=0:a9=0:poke54280,5:poke54284,9:poke54285,0
993 get a$:if a$="" then gosub 396:gosub 878:goto 993
994 poke54276,16:poke54283,16:return
995 ha$="mira habla coge deja da i inventario/ve n s e o arriba abajo/graba recupera. aqui puedes probar/"
997 tm$="eefhmhfehhmquqmhmuqmhfee":return
10000 data 32,30,91
10010 data "vivar, solar del cid","el hogar, frio. las perchas, vacias./grazna una corneja. abajo relincha/babieca. al este queda burgos.","camino de burgos","desde las ventanas te ven partir./dios, que buen vassallo!"
10011 data "establos de vivar","en la cuadra, babieca golpea el/suelo. conoce el paso de su amo.","puerta de burgos","burgos te cierra sus puertas. sale/una nina. si fuerzas la entrada,/pierdes la honra.","plaza de burgos"
10012 data "nadie te mira a los ojos. solo/martin antolinez se acerca con pan/y un ardid.","casa de raquel e vidas","raquel e vidas cuentan marcos./si abres las arcas selladas,/te perdera el engano.","glera del arlanzon"
10013 data "en la glera del arlanzon, un sauce/hunde las raices en arena suelta.","san pedro de cardena","el abad de cardena guarda a jimena/y a tus hijas. falta el oro.","capilla de cardena"
10014 data "la cera gotea en el altar. jimena/reza ante el cristo de marfil.","bodega de cardena","bodega de cardena. entre tinajas,/grano y aperos de la hueste.","vado del duero"
10015 data "la corriente del duero ruge./cruzar sin babieca o sin ensena/es morir.","tierras de frontera","al norte, castejon. al este,/alcocer. aqui espera minaya las/parias del botin para el rey.","castejon de henares"
10016 data "al alba un portillo de castejon/se abre al mercado.","botin de castejon","castejon es tuya. en el corral/piafan los caballos.","alcocer, ribera del jalon"
10017 data "alcocer se alza sobre el jalon./si pudieras atraer a sus hombres/fuera del muro...","campo de fariz y galve","fariz y galve forman en el llano./pero bermudez aguarda tu senal.","pinar de tevar"
10018 data "en el pinar de tevar, el conde/berenguer te corta el paso.","senda a levante","huele a azahar. labradores moros/huyen de tu mesnada.","huerta de valencia","la huerta. un pozo de marmol./dicen que su agua mata."
10019 data "murallas de valencia","valencia tras sus altos muros./un cerco largo rendira la plaza.","real del cid","tiendas al viento. minaya trae/nuevas del rey. la hueste pide pan.","alcazar de valencia"
10020 data "desde el mirador se ve la mar./junto al escano, la jaula del leon.","playa de valencia","la playa. velas en el horizonte./la flota de bucar.","camara de las hijas","camara de elvira y sol./entre risas se habla de bodas."
10021 data "tesoro del alcazar","el tesoro del alcazar. un atril,/arcas y un tahali en la pared.","batalla contra bucar","en la playa te reta bucar. el/obispo jeronimo pide lid. si luchas/sin cenir tizona, moriras."
10022 data "vega del tajo y bodas","el rey alfonso recibe a tu hueste./se habla de perdon y de bodas.","robledo de corpes","robledo de corpes. una huella de/sangre baja hasta la fuente.","cortes de toledo"
10023 data "cortes de toledo. los infantes/palidecen. retarlos sin recobrar/las espadas te costara la honra.","fuente de corpes","al pie de una fuente yacen tus/hijas, elvira y sol.","palenque de los duelos"
10024 data "los campeones te tienden las manos./enfrente, los de carrion.","triunfo del campeador","valencia en fiesta. navarra y/aragon piden la mano de tus hijas."
10025 data "tu manto de pieles, raido por los/caminos del destierro.","el bando del rey: destierro en nueve/dias. la injusticia quema.","babieca, tu bayo de ojos de fuego./ni el rey tuvo tal caballo."
10026 data "silla de guerra, de cuero y hierro./sin ella no hay jinete.","tu ensena verde, la que jamas fue/vencida en campo.","la hogaza que te fio antolinez/cuando burgos te cerro la puerta."
10027 data "un odre del buen vino de castilla,/para el largo camino.","dos arcas de roble. tras el sello,/abrirlas seria tu ruina.","arena del arlanzon. pesa como el/oro.","tu tienda de campanna, que ha visto/cien fronteras."
10028 data "reliquia de san pedro. purifica las/aguas.","vianda y grano para la hueste, que/ha de comer antes del cerco.","cuerda de canamo. sirve para escalar/un muro.","seiscientos marcos en un cofre,/prestados sobre las arcas."
10029 data "rico botin de castejon: oro, panos y/armas moras.","las parias para el rey alfonso.","colada, ganada al conde de barcelona/en el pinar de tevar.","el salvoconducto del rey para traer/a los tuyos a valencia."
10030 data "una cidra amarga. su zumo purga el/agua emponzonada.","el manto de bodas, todo de oro, para/elvira y sol.","tizona, que vale mas que mil marcos/de oro. su hoja arroja lumbre."
10031 data "rico alfanje, despojo de fariz en el/campo de alcocer.","la cimitarra del rey bucar, don/digno de un rey.","el pabellon de bucar, de oro y seda,/tomado en la playa."
10032 data "el manto roto en corpes: prueba de/la afrenta de los infantes.","las cinchas de los infantes./llevalas a las cortes.","agua de la fuente del robledo, para/volver en si a tus hijas."
10033 data "corona de navarra: tus hijas seran/reinas.","un rey godo en el anverso. su nombre/se ha borrado.","corona votiva visigoda, de oro y/esmeraldas. tesoro secreto."
10034 data "por orden del rey, en nueve dias/dejaras castilla. la cera lleva el/sello de alfonso.","a la diestra al salir de vivar. a la/siniestra al entrar en burgos. mal/aguero.","te santiguas. buen viento,/campeador."
10035 data "aprietas la cincha y montas. babieca/hoza la tierra. ahora, a burgos!","a pelo? coge la silla primero.","dar a babieca? ni a un rey!","babieca resopla, digno, y te perdona/la confianza."
10036 data "la nina tiene nueve anos. cid, el/rey nos veda acogerte so pena de los/ojos. id, y dios os valga.","la puerta cede. tras ella, la nina/llora. uno a uno tus hombres te/dejan. sin honra no hay cid. fin."
10037 data "antolinez murmura: llena de arena/las arcas, sellalas como oro y/empenalas a raquel e vidas.","llenas las arcas de arena. apenas/puedes levantar una.","un clavo. otro. derrites la cera y/sellas las arcas. no las abras!"
10038 data "seiscientos marcos de oro. raquel e/vidas juran no abrir las arcas en un/anno. rumbo a cardena!","aun no hay sello. antolinez conoce/el ardid."
10039 data "un hilo de arena cae al suelo. los/dos prestamistas te miran. nadie/volvera a fiarte un maravedi. fin.","cavas bajo el sauce. entre dos/raices asoma el perfil de un rey/godo. una moneda de oro!"
10040 data "la primera lluvia ha dejado la arena/blanda. buen sitio para cavar.","el abad recibe el oro. jimena y tus/hijas quedan a salvo en cardena."
10041 data "jimena llora: merced, cid, en buen/hora cinxiestes espada! os partis/como la una de la carne.","el abad baja la voz. el rey nos/vigila, rodrigo. sin oro, como dare/pan a vuestras hijas?"
10042 data "tras el altar hallas una reliquia de/san pedro. dicen que limpia hasta el/agua envenenada.","rezas de hinojos. la llama de un/cirio se endereza."
10043 data "el angel gabriel te habla en suenos:/cabalga, cid, que todo te ira bien./despiertas al alba.","minaya lleva a alfonso su parte del/botin. ya puedes partir al sur."
10044 data "lleva el botin de castejon y vence a/fariz y galve antes de enviar las/parias.","un carro de heno entra al mercado./los guardias miran al portillo./ahora!"
10045 data "echas la cuerda y escalas el muro/sin ser visto. castejon cae sin/perder un hombre. al botin!","necesitas cuerda de cardena y/esperar a que se abra el mercado."
10046 data "levantas el campo. salen tras de ti/hasta los guardias de la puerta...","vuelves grupas y entras a galope./alcocer es tuya. al este acuden/fariz y galve.","demasiados guardias. finge que te/retiras."
10047 data "das la ensena a pero bermudez. no la/metais en lid sin mi mandado!","tu ensena cruza el campo. tras ella,/seiscientos jinetes. fariz y galve/huyen! vuelve a la frontera y envia/las parias."
10048 data "da antes tu ensena a pero bermudez.","senor, confiadme el pendon. si/esperais mucho saldre solo!","el conde rehusa el pan del vencido./le ofreces el del hombre libre. come/y te entrega colada."
10049 data "vences al conde. tomas su espada/colada y lo dejas marchar.","compartes tu pan. quedad en paz, que/conmigo nada perdereis. los/labradores vuelven a sus campos."
10050 data "bebes. al anochecer te abrasa la/fiebre. al alba doblan las campanas./fin.","la reliquia se hunde. el agua vuelve/a ser clara y dulce.","exprimes la cidra. el zumo amarga el/agua, pero ya es segura."
10051 data "echa al pozo la cidra o la reliquia.","bebes a grandes tragos. el agua esta/sana.","un olor acre sube del fondo. no/bebas.","pasan los meses. una manana tu/pendon ondea sobre la torre./valencia es tuya, cid!"
10052 data "sin agua sana enferma la hueste./purga el pozo de la huerta.","minaya trae el sello de alfonso! con/este salvoconducto, jimena y tus/hijas podran venir."
10053 data "repartes la vianda. de tienda en/tienda se oye: en buen hora nascio!","desde aqui se ve el camino de/castilla. asomate.","minaya trae el salvoconducto al/real. buscalo al norte de la huerta."
10054 data "dos ninas corren por la calzada./tras ellas, jimena! a vos, mugier/ondrada, valencia por morada!","el leon duerme a tus pies.","ya esta manso."
10055 data "el leon anda suelto! fernando se/mete bajo el escano. diego se/esconde tras el lagar. la fiera te/mira."
10056 data "le tomas la melena. baja la cabeza y/te sigue hasta la jaula. todos rien/al ver salir a los infantes. ellos/no lo olvidaran.","entre dos barrotes asoma una garra/enorme.","duerme. por ahora..."
10057 data "guarda tizona. el cid no mata/leones. los doma.","dejalo dormir.","cincuenta mil vienen por valencia./ni un palmo de mar entre sus velas.","la espuma arrastra un remo partido./mas alla se ve la flota."
10058 data "el atril raspa la losa. detras/brilla una corona votiva de los/godos, de oro y esmeraldas!","un surco en la piedra. alguien ha/movido el atril.","don jeronimo pide el primer lance:/esta lid yo la quiero por mi alma!"
10059 data "cines tizona. la hoja arroja lumbre./que venga bucar!","tornate, bucar! lo alcanzas junto al/mar. ganas su cimitarra y su/pabellon. lleva los dones al rey."
10060 data "sin tizona cenida no detienes el/golpe. valencia cae con su senor./fin.","bucar te llama desde la orilla./tienes tizona cenida?","entregas la cimitarra. alfonso te/abre los brazos. te perdona!"
10061 data "besas la mano del rey. el te alza y/te perdona ante la corte.","alfonso rehusa: nadie montara ese/caballo mejor que vos.","antes, el perdon del rey. dale los/dones de bucar."
10062 data "elvira y sol se casan con los/infantes. en plena fiesta llega un/jinete: el leon del alcazar anda/suelto!","los infantes huyeron tras azotar a/tus hijas. lleva los jirones y las/cinchas a las cortes."
10063 data "la barba del cid nadie oso mesarla/jamas.","crecio en el destierro. atala antes/de hablar ante el rey.","atas tu barba con un cordon. por/aquesta barba que nadie no messo!"
10064 data "dejas las cinchas ante el rey. a tu/demanda, los infantes devuelven/tizona y colada.","socorre a tus hijas, trae las/cinchas y ata tu barba antes de/pedir justicia."
10065 data "alzas los jirones. ni una voz en la/sala. la afrenta queda probada.","retas a los infantes. dan un paso al/frente pero, martin y muno. al/palenque!","tus hijas yacen en corpes. baja a la/fuente y socorrelas."
10066 data "sin las espadas, los jueces te toman/por loco. pierdes pleito y honra./fin.","muestra antes los jirones del manto.","mojas sus labios. elvira abre los/ojos. sol te aprieta la mano./viviran, y veran justicia."
10067 data "das agua a tus hijas. abren los/ojos. estan a salvo.","pero bermudez recibe tizona y mira a/fernando.","das colada a martin antolinez. diego/retrocede un paso."
10068 data "pero vence a fernando, martin a/diego y muno a asur. los de carrion/quedan por traidores. tu honra/resplandece!","da tizona y colada a tus campeones.","aceptas las bodas. elvira y sol/seran reinas. victoria, campeador!"
10069 data "manto","carta","babieca","silla","ensena","pan","vino","arcas","arena","tienda","reliquia","vianda","cuerda","oro","botin","parias","colada","aval","cidra","gala","tizona","alfanje","cimitarra","pabellon","jirones"
10070 data "cinchas","agua","corona","moneda","joya"
10071 data 0,2,192,0,68,0,0,0,1,384,133,0,448,256,0,4,7,0,5,392,0,704,457,640,0,512,0,0,0,8,8,12,0,1101,719,0,768,14,0,0,832,0,0,784,0,0,960,0,12,18,0,0,1107,0,21,1172,0,0,1238,0,1216,0,0,24,1303,1600,0,1434,0,1408,0,0,0,0,22,0,1499,0
10072 data 0,1692,0,0,1757,1920,0,1792,31,0,0,28,0,32,1856,0,1984,0
10073 data 1,1,3,3,4,5,5,6,7,7,0,10,10,0,14,0,0,0,19,24,25,0,0,0,28,28,30,0,0,0
10074 data 1,20,2,0,0,0,0,0,1,1,101,0,0,0,0,0,1,25,0,0,0,0,0,0,3,21,3,0,325,0,128,0,3,21,3,0,5,0,0,0,3,8,3,0,0,0,0,0,3,42,3,0,0,0,0,0,4,1,102,0,0,0,0,0,4,41,119,0,0,0,0,1,5,1,103,0,64,0,0,0,6,22,8,1,130,0,297,0,6,23,8,2,195,0,0,0,6,24
10075 data 8,3,1625,14,0,0,6,6,8,0,3,0,0,0,6,6,8,0,0,0,0,1,7,44,0,0,1430,29,0,0,7,1,104,0,0,0,0,0,8,8,14,0,260,0,462,0,8,1,106,0,0,0,0,0,8,1,107,0,4,0,0,0,9,1,105,0,1690,11,0,0,9,25,0,0,0,0,0,0,11,25,0,0,1560,0,0,0,12,40,16,8,650,0
10076 data 495,0,12,40,16,0,10,0,0,0,13,39,0,0,2054,0,0,0,13,26,0,32,390,0,416,0,13,26,0,0,6,0,0,0,15,27,0,0,2119,0,0,0,15,26,0,33,455,0,0,0,15,26,0,0,7,0,0,0,16,8,5,0,1495,0,160,0,16,26,0,1477,520,22,0,0,16,26,0,0,23,0,0,0,16,1,117,0
10077 data 23,0,0,0,17,28,118,0,585,17,0,0,17,26,0,0,585,17,0,0,18,28,121,0,1885,0,0,0,19,53,109,0,11,0,0,1,19,29,11,0,715,0,363,0,19,29,19,0,715,0,627,0,19,29,109,0,11,0,0,0,19,53,109,11,0,0,0,0,19,1,109,0,11,0,0,0,20,26,0,11,780,0,0
10078 data 0,20,26,0,0,12,0,0,0,21,1,116,10,845,18,0,0,21,8,12,0,1820,0,396,0,22,1,108,0,0,0,0,0,22,30,108,0,13,0,0,0,22,30,108,844,910,0,0,0,22,1,120,30,0,0,0,0,22,45,120,30,0,0,0,0,22,1,120,17,30,0,0,0,22,45,120,17,1950,0,0,0,22,1
10079 data 120,0,17,0,0,0,22,45,120,0,17,0,0,0,22,26,120,17,30,0,0,0,22,26,120,30,0,0,0,0,23,1,122,0,0,0,0,0,23,1,110,0,0,0,0,0,25,43,111,0,1755,30,0,0,25,1,111,0,0,0,0,0,26,1,112,0,0,0,0,0,26,31,21,0,1999,0,672,0,26,26,0,31,975,791
10080 data 672,0,26,26,0,0,15,0,0,1,26,1,125,0,15,0,0,0,27,8,23,15,1040,0,759,0,27,42,115,15,1040,0,0,0,27,8,3,0,0,0,0,0,27,32,123,0,16,0,0,0,27,32,123,16,1105,0,660,0,28,1,114,17,0,0,0,0,29,52,113,0,0,0,0,0,29,1,113,0,0,0,0,0,29,34
10081 data 113,0,1365,0,0,0,29,35,124,1362,1235,565,832,0,29,35,124,0,19,0,0,0,29,36,25,19,2210,0,800,0,29,37,114,34,2275,0,0,0,29,37,114,0,18,0,0,0,29,37,114,18,19,0,0,1,29,37,114,19,34,0,0,0,30,33,123,17,1170,0,891,0,30,8,27,17,1170
10082 data 0,891,0,31,8,21,19,2340,0,693,0,31,8,17,19,2405,0,561,0,31,26,0,2404,1300,0,0,0,31,26,0,0,20,0,0,0,32,38,0,20,0,28,0,2
10083 data 0,3,3,7,9,10,15,17,20,22,22,23,25,28,28,31,35,37,38,44,46,48,59,61,61,63,68,73,74,84,86,90
10084 data 8,120,173,0,255,72,169,62,141,0,255,162,4,181,245,72,202,16,250,165,251,56,233,1,10,168,185,0,160,133,247,200,185,0,160,133,248,169,0,133,253,169,4,133,254,169,144,133,249,169,1,133,250,32,142,19,165,246,160,0,145,253,32
10085 data 176,19,198,245,208,243,165,249,5,250,208,234,169,0,133,253,169,216,133,254,169,200,133,249,169,0,133,250,32,142,19,165,246,74,74,74,74,160,0,145,253,32,176,19,165,246,41,15,160,0,145,253,32,176,19,198,245,208,228,165,249
10086 data 208,221,162,0,104,149,245,232,224,5,208,248,104,141,0,255,40,96,160,0,177,247,133,245,200,177,247,133,246,165,247,24,105,2,133,247,144,2,230,248,165,249,56,229,245,133,249,176,2,198,250,96,230,253,208,2,230,254,96,64,165
10087 data 251,56,233,1,133,250,10,10,24,101,250,170,189,97,20,133,250,232,189,97,20,232,32,13,20,189,97,20,133,250,232,189,97,20,232,32,13,20,189,97,20,133,250,201,255,240,36,169,0,32,48,20,165,252,133,250,160,0,165,250,41,1,208,4
10088 data 169,64,208,2,169,32,145,253,230,250,152,24,105,4,168,192,40,144,231,96,72,165,250,201,255,208,2,104,96,104,32,48,20,160,0,177,253,201,78,208,5,169,77,145,253,96,201,77,208,4,169,78,145,253,96,72,165,250,10,10,10,133,253,169
10089 data 0,133,254,6,253,38,254,6,253,38,254,165,250,10,10,10,24,101,253,133,253,165,254,105,0,133,254,104,24,101,253,133,253,165,254,105,4,133,254,96,255,255,255,255,255,2,26,255,255,255,255,255,255,255,255,0,6,255,255,255,255,255
10090 data 255,255,255,255,255,255,255,255,3,9,255,255,3,255,255,255,255,255,255,255,255,255,255,255,255,255,255,255,255,255,255,255,6,255,255,255,255,255,2,24,255,255,255,1,37,255,255,255,0,16,255,255,9,1,33,1,39,255,255,255,255,255
10091 data 255,255,255,255,255,255,255,255,255,255,255,255,255,255,255,9,2,21,255,255,255,255,255,255,255,7,255,255,255,255,6,255,255,255,255,255,255,255,255,255,255,2,19,2,29,255,4,8,4,36,255,255,255,255,255,255,255,255,255,255,255
10092 data 255,255,255,255,255,3,4,3,38,255,255,255,255,255,9
10093 data "abracadabra",48,"abre",6,"abrir",6,"acepta",38,"aceptar",38,"aguarda",39,"alza",30,"asoma",30,"amansa",45,"aparta",43,"arroja",29,"asalta",26,"asedia",26,"ataca",26,"atacar",26,"ata",34,"atar",34,"ayuda",12,"baila",50
10094 data "bailar",50,"bebe",53,"beber",53,"besa",42,"besar",42,"consiente",38,"coge",2,"coger",2,"cabalga",5,"conquista",26,"cabalgar",21,"canta",49,"cantar",49,"casa",32,"casar",32,"cava",44,"cavar",44,"cennir",31,"cina",31,"cine"
10095 data 31,"cierra",23,"clava",23,"convida",28,"destapa",6,"doma",45,"domar",45,"danza",50,"desposa",32,"da",8,"deja",3,"dejar",3,"duerme",25,"espera",39,"esperar",39,"entra",5,"empuja",43,"echa",29,"excava",44,"entrega",8,"exige"
10096 data 35,"exigir",35,"envia",40,"enviar",40,"empena",24,"emplea",9,"esgrime",36,"examina",1,"forzar",41,"fuerza",41,"fia",24,"finge",27,"fingir",27,"graba",46,"grabar",46,"guarda",46,"help",12,"habla",1,"hablar",1,"hola",51,"i",4
10097 data "inv",4,"inventario",4,"invita",28,"lidia",26,"lucha",26,"lee",20,"leer",20,"llena",22,"llenar",22,"mueve",43,"monta",21,"montar",21,"manda",40,"mostrar",36,"muestra",36,"mira",1,"mirar",1,"mete",11,"meter",11,"mesa",52
10098 data "mesar",52,"otea",30,"ofrece",8,"ora",25,"plugh",48,"purga",29,"pista",12,"perdona",28,"pide",35,"prenda",24,"pon",11,"rescata",33,"recita",49,"rompe",41,"reta",37,"retar",37,"riepta",37,"reza",25,"retira",27,"rellena",22
10099 data "recupera",47,"recuperar",47,"restaura",47,"salva",33,"socorre",33,"sorbe",53,"sella",23,"saluda",51,"salve",51,"toma",2,"traba",34,"tira",3,"usa",9,"usar",9,"ve",5,"vete",5,"vence",26,"xyzzy",48
10100 data "*"
10101 data "arnes",4,"arcas",8,"arena",9,"aval",18,"alfanje",22,"agua",27,"ave",101,"antolinez",103,"arenal",104,"altar",105,"abad",107,"atril",111,"alfonso",115,"alvar",116,"aldea",121,"bando",2,"babieca",3,"bayo",3,"bandera",5
10102 data "botin",15,"bodas",20,"boda",20,"burgales",103,"brocal",109,"barba",113,"bermudez",117,"bermuez",117,"berenguer",118,"bucar",125,"capa",1,"carta",2,"caballo",3,"cofres",8,"cajas",8,"comida",12,"cuerda",13,"cofre",14
10103 data "colada",17,"cidra",19,"cimitarra",23,"cinchas",26,"correas",26,"corona",28,"corneja",101,"cristo",105,"conde",118,"dinero",14,"despojos",15,"despojo",22,"dones",23,"dona",106,"diego",114,"ensena",5,"espada",21,"esposa",106
10104 data "elvira",123,"espadas",124,"fruta",19,"facistol",111,"fernando",114,"fanez",116,"fiera",120,"flota",122,"gala",20,"glera",104,"hogaza",6,"hueso",11,"hijas",123,"infantes",114,"jaima",10,"jirones",25,"jiron",25,"joya",30
10105 data "jimena",106,"jeronimo",112,"limon",19,"leon",120,"labradores",121,"manto",1,"montura",4,"maroma",13,"moneda",29,"martin",103,"monje",107,"mirador",108,"mar",110,"minaya",116,"melena",120,"moros",121,"nina",102,"ninna",102
10106 data "naves",122,"odre",7,"oro",14,"olas",110,"obispo",112,"pergamino",2,"pan",6,"provision",12,"parias",16,"presente",23,"pabellon",24,"pajaro",101,"pozo",109,"playa",110,"pero",117,"puerta",119,"puertas",119,"reliquia",11
10107 data "roto",25,"rey",115,"silla",4,"sena",5,"soga",13,"salvoconducto",18,"salvo",18,"seda",24,"sauce",104,"sancho",107,"sol",123,"tierra",9,"tienda",10,"tributo",16,"tizona",21,"torre",108,"vino",7,"vianda",12,"votiva",30
10108 data "ventana",108,"velas",122
10109 data "*"
10110 data "lee el bando. baja a la cuadra.","al este, burgos. al oeste, vivar.","con la silla ya puedes montar.","habla con la nina. lleva tu pendon.","habla con el burgales.","antolinez sabe que meter dentro./llena, sella y empena."
10111 data "cava junto al sauce.","da oro al abad. mira en la bodega.","mira el altar de cerca.","lleva cuerda y vianda.","duerme antes de cruzar.","vence en ambas villas./envia las parias desde aqui."
10112 data "espera. con cuerda podras asaltar.","minaya espera tu botin al sur/de castejon.","finge la retirada. luego asalta.","da tu ensena. luego ataca.","convida al conde o vence en lid.","convida a quienes huyen."
10113 data "echa cidra o una reliquia al pozo.","asalta cuando tengas agua sana.","habla con minaya. da vianda.","asoma al mirador. si la fiera sale,/domala sin armas.","mira la flota. al este, bucar.","lleva la gala a las bodas."
10114 data "mueve el atril.","cine tizona. vence a bucar.","da dones o besa al rey. con la gala/casa a tus hijas.","lleva ambas pruebas. baja al agua.","ata tu barba. exige tus espadas./muestra los jirones. reta."
10115 data "coge agua. socorre a tus hijas.","da cada espada. luego lidia.","acepta las nuevas bodas."
