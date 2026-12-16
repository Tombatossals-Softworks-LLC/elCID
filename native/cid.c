/* EL CID CAMPEADOR - Edición Leyenda. cc65, C64 and native 40-column C128. */
#include <cbm.h>
#include <string.h>
#include <ascii_charmap.h>
typedef unsigned char u8;
typedef unsigned int u16;
#include "data.h"

#define RAM(addr) (*(volatile u8 *)(addr))
#define PAGE ((u8 *)0xa800)
#define READY RAM(0x3f0)
#define ROOM RAM(0x3f1)
#define SCORE RAM(0x3f2)
#define END RAM(0x3f3)
#define SERIAL RAM(0x3f4)
#define PICTURE RAM(0x3f5)

#define GOLD 0x70
#define WHITE 0x10
#define SILVER 0xf0
#define AQUA 0x30
#define GREEN 0xd0
#define RED 0xa0
#define BAND 0x79
#define INK 0x07
#define CARRY 255
#define CR 13

/* Never read display RAM through the overlying ROMs. */
u16 mark;
u8 hue;
const u8 *pixels;
#ifdef __C64__
extern const u8 cartridge;
void __fastcall__ fetch(u8 id);
#else
u8 __fastcall__ cached(u8 id);
void __fastcall__ retain(u8 id);
#endif
void stamp(void);
void present(void);
void erase(void);
void video(void);
u8 is_pal(void);
void __fastcall__ music_init(u8 palmode);
void __fastcall__ music_mode(u8 mode);
void __fastcall__ music_fx(u8 effect);
u8 music_tick(void);
void __fastcall__ animate(u8 frame);

typedef struct {
    u8 version, rm, flags[64], loc[31], check;
} State;
static State g, prior, saved;
static u8 undo, sound=1, mode, verb, noun, finish, frames, len;
static char input[30], line[208], last[30];
static const char * const dirName[]={"Norte","Sur","Este","Oeste","Sube","Baja"};
static const u8 deeds[]={22,24,26,27,28,29,30};
static const char * const deedsText[]={"Moneda","Gabriel","Reliquia","Corona","Vianda","Piedad","León"};

static void song(u8 m) {
    mode=m;
    music_mode(sound?m:0);
}
static void effect(u8 n) {
    if(sound) music_fx(n);
}
static u8 honour(void) {
    u8 i,n=0;
    for(i=0;i<7;i++) n+=g.flags[deeds[i]];
    return n;
}
static void announce(u8 status) {
    ROOM=g.rm;
    SCORE=honour();
    END=finish;
    READY=status;
}

/* UI positions are in 8 x 8 cells. Every string is either pre-wrapped by
   build.py or checked against the remaining width at the point of use. */
static void at(u8 x,u8 y,u8 color) {
    mark=(u16)y*40+x;
    hue=color;
}
static void glyph(u8 ch) {
    pixels=font+(u16)ch*8;
    stamp();
    ++mark;
}
static void repeat(u8 n,u8 ch) {
    while(n--) glyph(ch);
}
static void print(const char *s) {
    while(*s) glyph(*s++);
}
static void center(u8 y,u8 color,const char *s) {
    at((40-strlen(s))/2,y,color);
    print(s);
}
static void clear(u8 row,u8 count) {
    at(0,row,0);
    while(count--) repeat(40,32);
}
static void paragraph(const char *s,u8 color) {
    u8 y=17;
    clear(y,5);
    at(1,y,color);
    while(*s) {
        if(*s==10) at(1,++y,color);
        else glyph(*s);
        ++s;
    }
}

/* Unpack a message in natural reading order. The generator proves the
   maximum expansion depth. No recursive cc65 calls on the tiny CPU stack. */
static void tell(u8 index,u8 color) {
    const u8 *s=(const u8*)book[index];
    u8 stack[16],sp=0,i=0,c;
    while(*s || sp) {
        c=sp?stack[--sp]:*s++;
        while(c>=144) {
            c=(c-144)<<1;
            stack[sp++]=pairs[c+1];
            c=pairs[c];
        }
        line[i++]=c;
    }
    line[i]=0;
    paragraph(line,color);
}
static void ribbon(const char *title) {
    at(0,16,BAND);
    repeat(40,32);
    at(1,16,BAND);
    glyph(1);
    glyph(32);
    print(title);
    at(28,16,INK);
    glyph(7);
    print(" Honra ");
    glyph('0'+honour());
    print("/7 ");
}
static void status(void) {
    u8 i,x=1,any=0;
    const u8 *road=routes+6*g.rm;
    clear(22,2);
    at(0,22,AQUA);
    glyph(6);
    print("Rumbos ");
    hue=WHITE;
    for(i=0;i<6;i++) if(road[i]) {
        print(dirName[i]);
        glyph(32);
    }
    at(1,23,GREEN);
    for(i=1;i<=30;i++) if(g.loc[i]==g.rm) {
        if(!any) { print("Ves "); x+=4; any=1; }
        if(x+strlen(objects[i])>37) { print("+"); break; }
        print(objects[i]);
        glyph(32);
        x+=strlen(objects[i])+1;
    }
    if(!any) {
        hue=SILVER;
        print("F1 Ayuda  F3 Bolsa  F5 Pista  F7 Honra");
    }
}
/* The musicians change with the landscape, including after DESHAZ
   or RECUPERA. A room change within a region keeps the phrase going. */
static const u8 songs[]={
    0, 2,2,2,2,2,2,2, 6,6,6,6, 7,7,7,7,7,7,
    8,8,8,8,8,8,8,8, 7,9,10,6,10,7,9
};
static void describe(void) {
    const u8 *p;
    u8 text=desc[g.rm];
    for(p=changes;*p;p+=3) {
        if(p[0]==g.rm && g.flags[p[1]]) {text=p[2];break;}
    }
    song(songs[g.rm]);
    ribbon(names[g.rm]);
    tell(text,WHITE);
    status();
}

/* A frame clock instead of delay loops keeps the lute and cursor in time.
   The KERNAL IRQ continues to poll the keyboard on both machines. */
static u8 key(u8 cursor) {
    u8 c=0;
    do {
        while(RAM(0xd012)!=196) {}
        while(RAM(0xd012)==196) {}
        if(!music_tick()) continue;
        ++frames;
        if(PICTURE && !(frames&1)) animate(frames);
        if(cursor && !(frames&15)) {
            at(2+len,24,GOLD);
            glyph((frames&16)?'_':' ');
        }
        c=cbm_k_getin();
    } while(!c);
    return c;
}
static void blankPrompt(void) {
    clear(24,1);
    at(0,24,GOLD);
    glyph(2);
    glyph('>');
    at(30,24,0x90);
    glyph(4); glyph(2);
}
static void readLine(void) {
    u8 c;
    len=0;
    blankPrompt();
    announce(0xac);
    for(;;) {
        c=key(1);
        if(c==CR) {
            if(!len) continue;
            input[len]=0;
            strcpy(last,input);
            break;
        }
        if(c==133 || c==134 || c==135 || c==136) {
            strcpy(input,c==133?"AYUDA":c==134?"I":c==135?"PISTA":"GESTAS");
            break;
        }
        if(c==145 || c==17) {
            blankPrompt();
            strcpy(input,last);
            len=strlen(last);
            at(2,24,WHITE);
            print(last);
        } else if(c==20 && len) {
            at(1+len,24,0);
            repeat(2,' ');
            --len;
        } else {
            if(c>=193 && c<=218) c-=128;
            if(c>=97 && c<=122) c-=32;
            if(len==27 || (c!=' ' && c!='?' && (c<'A'||c>'Z'))) continue;
            input[len]=c;
            at(2+len++,24,WHITE);
            glyph(c);
            effect(1);
        }
    }
    READY=0;
    ++SERIAL;
}

static void loadPic(u8 id) {
    char name[4];
    u8 c;
    if(PICTURE==id) return;
    RAM(0xd015)=0;
    frames=0;
#ifdef __C64__
    if(cartridge) {
        fetch(id);
        present();
        PICTURE=id;
        return;
    }
#else
    if(cached(id)) {
        present();
        PICTURE=id;
        return;
    }
#endif
    music_mode(0);
    name[0]='R'; name[1]='0'+id/10; name[2]='0'+id%10; name[3]=0;
    for(;;) {
        clear(24,1);
        at(1,24,GOLD);
        print("Leyendo el cantar...");
        if(cbm_load(name,8,PAGE)==5888) {
#ifdef __C128__
            retain(id);
#endif
            present();
            PICTURE=id;
            break;
        }
        video();
        PICTURE=0;
        clear(21,4);
        center(21,GOLD,"No encuentro la ilustración.");
        center(22,WHITE,(id<18 || id==34)?"Pon el disco A o el D81 en la unidad 8":"Pon el disco B o el D81 en la unidad 8");
        center(23,AQUA,"RETURN Reintentar    S Sin dibujo");
        READY=0xae;
        do {c=key(0);} while(c!=CR && c!='S');
        READY=0;
        if(c=='S') { erase(); break; }
    }
    song(mode);
}

/* Disk snapshots are read into a staging struct and validated first. */
static u8 checksum(void) {
    u8 n=sizeof(State)-1, crc=0x5b;
    const u8 *p=(const u8*)&saved;
    while(n--) {
        crc=(crc<<1)|(crc>>7);
        crc^=*p++;
    }
    return crc;
}
static u8 disk(u8 reading) {
    u8 error,i;
    int bytes;
    char err[40];
    /* Release sprite DMA before the timing-sensitive serial handshake. */
    RAM(0xd015)=0;
    music_mode(0);
    if(cbm_open(15,8,15,"")) goto fail;
    if(cbm_open(2,8,2,reading?"0:GESTA,S,R":"@0:GESTA,S,W")) {
        cbm_close(15);
        goto fail;
    }
    if(reading) bytes=cbm_read(2,&saved,sizeof(saved));
    else {
        memcpy(&saved,&g,sizeof(g));
        saved.check=checksum();
        bytes=cbm_write(2,&saved,sizeof(saved));
    }
    cbm_close(2);
    error=cbm_read(15,err,sizeof(err))<2 || err[0]!='0';
    cbm_close(15);
    if(error || bytes!=sizeof(saved)) goto fail;
    if(reading) {
        if(saved.version!=1 || saved.rm<1 || saved.rm>32 || saved.check!=checksum()) goto fail;
        for(i=0;i<64;i++) if(saved.flags[i]>1) goto fail;
        for(i=0;i<=30;i++) if(saved.loc[i]>32 && saved.loc[i]!=CARRY) goto fail;
        memcpy(&g,&saved,sizeof(g));
        undo=0;
        loadPic(g.rm);
        describe();
    }
    video();
    song(mode);
    return 1;
fail:
    video();
    song(mode);
    return 0;
}

/* One backup per action that changes the world. Looking, asking for a hint
   or mistyping a command must not destroy the previous turn. */
static void remember(void) {
    memcpy(&prior,&g,sizeof(g));
    undo=1;
}
static void rewindTurn(void) {
    if(!undo) {paragraph("No hay un paso anterior.",SILVER);return;}
    memcpy(&g,&prior,sizeof(g));
    undo=finish=0;
    loadPic(g.rm);
    describe();
}
static u8 lookup(const u8 *table,const char *word) {
    u8 code;
    while((code=*table++)!=0) {
        if(*table==*word && !strcmp((const char*)table,word)) return code;
        while(*table++) {}
    }
    return 0;
}
static void parse(void) {
    char *w=strtok(input," ");
    verb=w?lookup(verbs,w):0;
    noun=0;
    while((w=strtok(0," "))!=0) {
        noun=lookup(nouns,w);
        if(noun) break;
    }
    if(verb==5 && noun>=64 && noun<=69) verb=noun;
}
static u8 has(u8 i) {return !i || g.loc[i]==CARRY;}
static u8 done(u8 f) {return !f || g.flags[f];}
static void block(const char *s) {
    paragraph(s,RED);
    effect(4);
}
static void travel(u8 d) {
    const u8 *p;
    u8 dest=routes[6*g.rm+d];
    if(!dest) {block("No hay camino por ahí.");return;}
    for(p=gates;*p;p+=7) {
        if(p[0]!=g.rm || p[1]!=d) continue;
        if(done(p[2]) && done(p[3]) && has(p[4])) continue;
        finish=p[5];
        if(finish) remember();
        tell(p[6],RED);
        effect(4);
        return;
    }
    remember();
    g.rm=dest;
    loadPic(g.rm);
    describe();
    switch(dest) {
    case 7: case 19: case 23: case 30: effect(9); break;
    case 8: case 9: case 29: effect(10); break;
    case 4: case 6: case 10: case 22: case 24: case 25: effect(14); break;
    default: effect(g.flags[5]?2:14);
    }
}

/* The order of same-verb rules matters, e.g. the sealed chests. */
static const u8 actionSound[]={
    0,13,14,7,8,2,12,2,12,6,2,9,12,13,10,12,10,10,
    0,0,0,0,8,12,3,8,10,3,3,3,11,6,14,2
};
static u8 special(void) {
    const u8 *p;
    u8 f;
    for(p=rules;*p;p+=14) {
        if(p[0]!=g.rm || p[1]!=verb || (p[2] && p[2]!=noun)) continue;
        if(!done(p[3]) || !done(p[4]) || !done(p[5]) || g.flags[p[6]] || !has(p[7])) continue;
        f=p[8];
        finish=p[12];
        if(f || p[9] || p[11] || finish) remember();
        if(f) g.flags[f]=1;
        if(p[9]) g.loc[p[9]]=CARRY;
        if(p[10]) g.loc[p[10]]=CARRY;
        if(p[11]) g.loc[p[11]]=0;
        if(f==24) loadPic(34);
        if(f==30) loadPic(35);
        if(f==12) loadPic(36);
        if(f==17) loadPic(37);
        tell(p[13],finish==1?RED:WHITE);
        if(f && f<sizeof(actionSound)) effect(actionSound[f]);
        else if(p[9] || p[11]) effect(6);
        if(honour()>SCORE) {
            ribbon(names[g.rm]);
        }
        if(p[9] || p[11]) status();
        return 1;
    }
    return 0;
}
static void list(u8 place) {
    u8 i,x=0,y=17,n;
    clear(17,5);
    for(i=1;i<=30;i++) if(g.loc[i]==place) {
        n=strlen(objects[i]);
        if(x+n>38) { x=0;++y; }
        if(y>21) break;
        at(1+x,y,WHITE);
        print(objects[i]);
        x+=n+1;
    }
    if(!x) center(19,SILVER,"Nada por ahora.");
}
static void journal(void) {
    u8 i;
    clear(17,5);
    center(17,GOLD,"Las siete gestas");
    for(i=0;i<7;i++) {
        at((i&1)?21:3,18+(i>>1),g.flags[deeds[i]]?GREEN:SILVER);
        glyph(g.flags[deeds[i]]?1:'-');
        glyph(32);
        print(deedsText[i]);
    }
    at(21,21,AQUA);
    print("Leyenda con 6");
}
/* The title and credits share the current miniature, including its
   moving highlights. No disk swap or change of game state is needed. */
static void banner(u8 x) {
    u8 i;
    for(i=0;i<3;i++) {
        at(x,19+i,0x72);
        glyph(16+3*i);
        glyph(17+3*i);
        glyph(18+3*i);
    }
    at(x,22,GOLD);
    glyph(4);glyph(2);glyph(5);
}
static void flourish(u8 y) {
    at(3,y,0x90);
    glyph(4); repeat(14,3); hue=GOLD;
    glyph(8);glyph(2);glyph(2);glyph(8);
    hue=0x90; repeat(14,3); glyph(5);
}
static void credits(void) {
    u8 c,back=mode;
    clear(16,9);
    flourish(16);
    center(17,GOLD,"Tombatossals Softworks LLC");
    banner(4); banner(33);
    center(19,AQUA,"Hecho por");
    center(20,WHITE,"David Abellán");
    center(21,WHITE,"Ignacio Pineda");
    center(22,WHITE,"Pablo Huguet");
    flourish(23);
    center(24,SILVER,"RETURN  Volver");
    song(9);
    announce(0xaf);
    do {c=key(0);} while(c!=CR && c!=32 && c!='C');
    READY=0;
    song(back);
}
static void play(void) {
    parse();
    if(verb>=64) {travel(verb-64);return;}
    if(special()) return;
    if(!verb) {block("No conozco ese verbo. Pulsa F1.");return;}
    if(verb==1 && !noun) {loadPic(g.rm);describe();return;}
    if(verb<=3) {
        if(!noun || noun>30) {block("¿Qué cosa, Campeador?");return;}
        if(verb==3) {
            if(!has(noun)) {block("No lo llevas.");return;}
        } else if(!has(noun) && g.loc[noun]!=g.rm) {block("Aquí no lo ves.");return;}
        if(verb==1) {tell(exam[noun],WHITE);return;}
        if(verb==2 && has(noun)) {block("Ya lo llevas.");return;}
        if(!canTake[noun]) {block("Eso se queda donde está.");return;}
        remember();
        g.loc[noun]=(verb==2)?CARRY:g.rm;
        strcpy(line,verb==2?"Tomas ":"Dejas ");
        strcat(line,objects[noun]);
        strcat(line,".");
        paragraph(line,GREEN);
        effect(verb==3?7:(noun==14 || noun==29)?8:6);
        status();
        return;
    }
    switch(verb) {
    case 4: list(CARRY);effect(13);break;
    case 12:
        paragraph("MIRA, COGE, DEJA, HABLA CON, LEE.\nN S E O, SUBE, BAJA. Usa N por Ñ.\nF3 Bolsa    F5 Pista    F7 Gestas\nGRABA y RECUPERA usan la unidad 8.\nDESHAZ retrocede. MUSICA y CREDITOS",AQUA);
        break;
    case 46:
        if(disk(0)) {paragraph("Partida grabada.",GREEN);effect(7);}
        else block("No pude grabar. Comprueba el disco.");
        break;
    case 47:
        if(disk(1)) {paragraph("Partida recuperada. MIRA para leer.",GREEN);effect(13);}
        else block("No hay una partida válida en el disco.");
        break;
    case 48: paragraph("Eso funcionaba en otra cueva, amigo.",AQUA);break;
    case 49: paragraph("De los sos ojos tan fuertemientre\nllorando... El juglar te cede la voz.",GOLD);effect(5);break;
    case 50: paragraph("Bailas una estampida. Babieca lleva\nel compás con un casco.",GOLD);effect(15);break;
    case 51: paragraph("¡Salve, Campeador! Castilla responde.",GOLD);effect(12);break;
    case 54: tell(hint[g.rm],AQUA);break;
    case 55: journal();effect(13);break;
    case 56:
        sound=!sound;
        song(mode);
        paragraph(sound?"Vuelve el juglar.":"El juglar calla.",GOLD);
        break;
    case 57: rewindTurn();break;
    case 58: credits();describe();break;
    default: block("No puedes hacerlo aquí. F5 da pistas.");
    }
}

static void logo(void) {
    static const u8 columns[]={12,13,15,16,20,21,23,24,26,27};
    u8 row,i;
    pixels=initials;
    for(row=0;row<2;row++) for(i=0;i<10;i++) {
        at(columns[i],17+row,row?GOLD:WHITE);
        stamp();
        pixels+=8;
    }
}
static void title(void) {
    u8 c;
    finish=undo=last[0]=0;
    memset(&g,0,sizeof(g));
    g.version=g.rm=1;
    memcpy(g.loc,startLoc,31);
    loadPic(33);
    for(;;) {
        clear(16,9);
        flourish(16);
        logo();
        center(19,GOLD,"\002  C A M P E A D O R  \002");
        flourish(20);
        center(21,SILVER,"Desterrado por el rey, te quedan");
        center(22,SILVER,"nueve días para dejar Castilla.");
        center(23,AQUA,"RETURN Partir  R Recuperar  C Créditos");
        song(1);
        announce(0xab);
        do { c=key(0); } while(c!=CR && c!='R' && c!=32 && c!='C');
        READY=0;
        if(c!='C') break;
        credits();
    }
    song(2);
    if(c=='R' && disk(1)) return;
    loadPic(1);
    describe();
    if(c=='R') block("No hay partida. Empiezas en Vivar.");
}
static u8 ending(void) {
    u8 c,legend=honour()>=6;
    loadPic(finish==1?38:legend?40:39);
    if(finish==1) {
        song(3);
        ribbon("Fin del destierro");
        clear(22,3);
        center(23,GOLD,"R  Reintentar     RETURN  Portada");
    } else {
        song(legend?5:4);
        ribbon(legend?"Leyenda del Campeador":"Victoria del Campeador");
        clear(17,8);
        center(18,WHITE,"Elvira y Sol, señoras de dos reinos.");
        if(legend) {
            center(20,GOLD,"Hoy los reyes de España");
            center(21,GOLD,"sus parientes son.");
        } else center(20,SILVER,"Con seis gestas serás leyenda.");
        center(23,AQUA,"RETURN  Portada     C  Créditos");
    }
    announce(0xad);
    do { c=key(0); } while(c!=CR && (finish!=1 || c!='R') && (finish==1 || c!='C'));
    READY=0;
    if(c=='C') credits();
    if(c=='R') {song(2);rewindTurn();return 0;}
    return 1;
}
int main(void) {
    SERIAL=PICTURE=READY=0;
    erase();
    video();
    music_init(is_pal());
    for(;;) {
        title();
        for(;;) {
            readLine();
            play();
            if(finish && ending()) break;
        }
    }
}
