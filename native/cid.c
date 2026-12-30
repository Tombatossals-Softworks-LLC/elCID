/* EL CID CAMPEADOR - Edición Leyenda. cc65, C64 and native 40-column C128.

   T("...") is not C. build.py files the text in the compressed book with the
   rest of the prose and leaves its number here. See vault.s. */
#include <cbm.h>
#include <string.h>
#include <ascii_charmap.h>
typedef unsigned char u8;
typedef unsigned int u16;

/* A battle, a duel or a lawsuit. gesta.py explains every field. */
typedef struct {
    u16 text;
    u8 beat,beats,nerve,bonus1,bonus2,song,show,hit,miss,last,blood,
       win,always,give,give2,next,on,code[6],mood[5];
} Lance;
enum {GO_ON, REPEAT, FREE};
#include "data.h"

#define RAM(addr) (*(volatile u8 *)(addr))
#define READY RAM(0x3f0)
#define ROOM RAM(0x3f1)
#define SCORE RAM(0x3f2)
#define END RAM(0x3f3)
#define SERIAL RAM(0x3f4)
#define PICTURE RAM(0x3f5)
#define SPRITES RAM(0xd015)
#define SCRIPT ((u8 *)0xbe80)

#define GOLD 0x70
#define WHITE 0x10
#define SILVER 0xf0
#define AQUA 0x30
#define GREEN 0xd0
#define RED 0xa0
#define BAND 0x79
#define INK 0x07
#define SEPIA 0x90
#define CARRY 255
#define CR 13

typedef struct {
    u8 version, rm, flags[64], loc[31], moves, heard[6];
    u16 men;
    u8 check;
} State;

/* The BASIC text screen is free memory here. $0500 belongs to vault.s. */
#define line ((char *)0x400)
#define prior (*(State *)0x600)
#define saved (*(State *)0x680)
#define backstage ((u8 *)0x700)

/* Never read display RAM through the overlying ROMs. */
u16 mark;
u8 hue;
const u8 *pixels;
#ifdef __C64__
extern const u8 cartridge;
void __fastcall__ fetch(u8 id);
void develop(void);
#else
u8 __fastcall__ cached(u8 id);
void __fastcall__ retain(u8 id);
void engrave(void);
#endif
void stamp(void);
void erase(void);
void video(void);
u8 is_pal(void);
void __fastcall__ veil(u8 colours);
void __fastcall__ paintRow(u8 row);
void __fastcall__ music_init(u8 palmode);
void __fastcall__ music_mode(u8 mode);
void __fastcall__ music_fx(u8 effect);
u8 music_tick(void);
void initLights(void);
void __fastcall__ animate(u8 frame);
void __fastcall__ unpack(u16 id);

/* MOODS. The same picture by another light. The palettes are in vic.s. */
enum {PLAIN, NIGHT, BLOOD, MEMORY, DUSK, FLASH, UNPAINTED=255};
u8 mood;

State g;
static u8 undo, sound=1, flashes=1, mode, verb, noun, finish, frames, len;
static u8 duel, still, fresh, pick, tone;
static u16 header, told;
static char input[30], last[30];
static const char *odd;
static const char * const dirName[]={"Norte","Sur","Este","Oeste","Sube","Baja"};

static void song(u8 m) {
    mode=m;
    music_mode(sound?m:0);
}
static void effect(u8 n) {
    if(sound) music_fx(n);
}
static u8 honour(void) {
    u8 i,n=0;
    for(i=0;i<DEEDS;i++) n+=g.flags[deeds[i]];
    return n;
}
static void announce(u8 status) {
    ROOM=g.rm;
    SCORE=honour();
    END=finish;
    READY=status;
}

/* UI positions are in 8 x 8 cells. build.py wraps and measures every
   message. The rest is checked at the point of use. */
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
static void write(u16 id) {
    unpack(id);
    print(line);
}
static void center(u8 y,u8 color,u16 id) {
    unpack(id);
    at((40-strlen(line))/2,y,color);
    print(line);
}
static void clear(u8 row,u8 count) {
    at(0,row,0);
    while(count--) repeat(40,32);
}
static void number(u16 n) {
    static const u16 unit[]={1000,100,10,1};
    u8 i,d,begun=0;
    for(i=0;i<4;i++) {
        for(d='0';n>=unit[i];++d) n-=unit[i];
        if(d!='0') begun=1;
        if(begun || i==3) glyph(d);
    }
}
static void tell(u16 id,u8 color) {
    const char *s=line;
    u8 y=17;
    told=id;
    tone=color;
    unpack(id);
    clear(17,5);
    at(1,17,color);
    while(*s) {
        if(*s==10) at(1,++y,color);
        else glyph(*s);
        ++s;
    }
}
/* The place on the left. On the right, the days left in Castile and
   from the Duero on, the men who follow you. */
static void ribbon(u16 id) {
    u8 n;
    header=id;
    at(0,16,BAND);
    repeat(40,32);
    at(1,16,BAND);
    glyph(1);
    glyph(32);
    write(id);
    at(28,16,INK);
    glyph(fresh?1:7);
    if(fresh) {
        n=honour();
        print(n<10?" Gesta ":"Gesta ");
        number(n);
        print("/12");
    } else if(g.flags[CROSSED]) {
        number(g.men);
        print(" lanzas");
    } else if(g.flags[LATE]) print(" Proscrito");
    else {
        print(" Día ");
        glyph('1'+g.moves/3);
        print(" de 9");
    }
    while(mark<17*40) glyph(32);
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
        unpack(OBJECT+i);
        if(x+strlen(line)>37) { glyph('+'); break; }
        print(line);
        glyph(32);
        x+=strlen(line)+1;
    }
    if(!any) {
        hue=SILVER;
        write(T("F1 Ayuda  F3 Bolsa  F5 Pista  F7 Gestas"));
    }
}

/* A frame clock instead of delay loops keeps the lute and cursor in time.
   The KERNAL IRQ continues to poll the keyboard on both machines. */
static void tick(void) {
    do {
        while(RAM(0xd012)!=196) {}
        while(RAM(0xd012)==196) {}
    } while(!music_tick());
    ++frames;
    if(PICTURE && !still && !(frames&1)) animate(frames);
}
static u8 key(u8 cursor) {
    u8 c;
    do {
        tick();
        if(cursor && !(frames&15)) {
            at(2+len,24,GOLD);
            glyph((frames&16)?'_':' ');
        }
        c=cbm_k_getin();
    } while(!c);
    return c;
}
static void wait(void) {
    u8 c;
    clear(24,1);
    center(24,SILVER,T("RETURN"));
    announce(0xb1);
    do {c=key(0);} while(c!=CR && c!=32);
    READY=0;
    ++SERIAL;
}
static void blankPrompt(void) {
    clear(24,1);
    at(0,24,duel?RED:GOLD);
    glyph(2);
    glyph('>');
    at(30,24,SEPIA);
    glyph(4); glyph(2);
}
static void readLine(void) {
    u8 c;
    len=0;
    blankPrompt();
    announce(duel?0xb0:0xac);
    for(;;) {
        c=key(1);
        if(c==CR) {
            if(!len) continue;
            input[len]=0;
            strcpy(last,input);
            break;
        }
        /* In a lance a number is enough. */
        if(duel && !len && c>='1' && c<='3') {
            input[0]=c;
            input[1]=0;
            break;
        }
        if(c>=133 && c<=136) {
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

/* Lay the colour on, all at once or row by row from the top. */
static void paint(u8 m,u8 slow) {
    u8 row;
    mood=m;
    for(row=0;row<16;row++) {
        paintRow(row);
        if(slow) tick();
    }
}
/* Every picture arrives as a line drawing in sepia ink and is then
   illuminated by the light of the moment. */
static void scene(u8 id,u8 m) {
    char name[4];
    u8 c;
    still=0;
    if(PICTURE==id) {
        if(mood!=m) paint(m,1);
        return;
    }
    SPRITES=0;
    PICTURE=0;
    veil(SEPIA);
#ifdef __C64__
    if(cartridge) fetch(id);
#else
    if(cached(id)) engrave();
#endif
    else {
        music_mode(0);
        name[0]='R'; name[1]='0'+id/10; name[2]='0'+id%10; name[3]=0;
        for(;;) {
            clear(24,1);
            at(1,24,GOLD);
            write(T("Leyendo el cantar..."));
#ifdef __C64__
            /* Straight to the screen, for everybody to watch. The tail of
               the file lands under three rows of text. Hide them. */
            clear(16,3);
            if(cbm_load(name,8,(void *)0xe000)==5888) {
                develop();
                clear(16,3);
                break;
            }
#else
            if(cbm_load(name,8,(void *)0xa800)==5888) {
                retain(id);
                engrave();
                break;
            }
#endif
            video();
            clear(16,9);
            center(20,GOLD,T("No encuentro la ilustración."));
            center(21,WHITE,(id<17 || id==33)?
                T("Pon el disco A o el D81 en la unidad 8"):
                T("Pon el disco B o el D81 en la unidad 8"));
            center(23,AQUA,T("RETURN Reintentar    S Sin dibujo"));
            READY=0xae;
            do {c=key(0);} while(c!=CR && c!='S');
            READY=0;
            if(c=='S') {
                erase();
                song(mode);
                return;
            }
            veil(SEPIA);
        }
        song(mode);
    }
    frames=0;
    paint(m,1);
    initLights();
    PICTURE=id;
}
/* In Castile every third stage falls at night. In Corpes it is always dark
   until your daughters are safe. */
static u8 hour(void) {
    if(g.rm==28 || g.rm==30) return g.flags[18]?PLAIN:DUSK;
    if(!g.flags[CROSSED] && g.moves%3==2 && (0x9b4>>g.rm&1)) return NIGHT;
    return PLAIN;
}
/* The musicians change with the landscape, including after DESHAZ
   or RECUPERA. A room change within a region keeps the phrase going. */
static const u8 songs[]={
    0, 2,2,2,2,2,2,2, 6,6,6,6, 7,7,7,7,7,7,
    8,8,8,8,8,8,8,8, 7,9,10,6,10,7,9
};
static void describe(void) {
    const u8 *p;
    u16 text=DESC+g.rm;
    for(p=changes;*p;p+=3) {
        if(p[0]==g.rm && g.flags[p[1]]) {text=p[2];break;}
    }
    fresh=0;
    song(songs[g.rm]);
    ribbon(g.rm);
    tell(text,WHITE);
    status();
}
static void enter(void) {
    scene(g.rm,hour());
    describe();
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
    u8 error,i,ok=0;
    int bytes;
    char err[40];
    /* Release sprite DMA before the timing-sensitive serial handshake. */
    SPRITES=0;
    music_mode(0);
    if(!cbm_open(15,8,15,"")) {
        if(!cbm_open(2,8,2,reading?"0:GESTA,S,R":"@0:GESTA,S,W")) {
            if(reading) bytes=cbm_read(2,&saved,sizeof(State));
            else {
                memcpy(&saved,&g,sizeof(State));
                saved.check=checksum();
                bytes=cbm_write(2,&saved,sizeof(State));
            }
            cbm_close(2);
            error=cbm_read(15,err,sizeof(err))<2 || err[0]!='0';
            ok=!error && bytes==sizeof(State);
        }
        cbm_close(15);
    }
    if(ok && reading) {
        if(saved.version!=2 || saved.rm<1 || saved.rm>32 || saved.check!=checksum()) ok=0;
        for(i=0;i<64;i++) if(saved.flags[i]>1) ok=0;
        for(i=0;i<=30;i++) if(saved.loc[i]>32 && saved.loc[i]!=CARRY) ok=0;
        if(ok) {
            memcpy(&g,&saved,sizeof(State));
            undo=0;
        }
    }
    video();
    if(ok && reading) enter();
    song(mode);
    return ok;
}

/* One backup per action that changes the world. Looking, asking for a hint
   or mistyping a command must not destroy the previous turn. */
static void remember(void) {
    memcpy(&prior,&g,sizeof(State));
    undo=1;
}
static void rewindTurn(void) {
    if(!undo) {tell(T("No hay un paso anterior."),SILVER);return;}
    memcpy(&g,&prior,sizeof(State));
    undo=finish=0;
    enter();
}

/* Long entries stand for every word that begins like them. The last letter
   of each has bit 7 set. */
static u8 lookup(const u8 *table,const char *word) {
    u8 code,n,c;
    while((code=*table++)!=0) {
        for(n=0;;++n) {
            c=table[n];
            if((c&127)!=word[n]) break;
            if(c&128) {
                if(n>=4 || !word[n+1]) return code;
                break;
            }
        }
        while(!(*table++&128)) {}
    }
    return 0;
}
static void parse(void) {
    char *w;
    u8 v,n;
    verb=noun=0;
    odd=0;
    for(w=strtok(input," ");w;w=strtok(0," ")) {
        v=lookup(verbs,w);
        n=lookup(nouns,w);
        if(v && !verb) verb=v;
        else if(n) {
            /* DA A LA NIÑA EL MANTO is about the cloak. */
            if(n!=SKIP && (!noun || (verb==8 && noun>30 && n<=30))) noun=n;
        } else if(!v && !odd) odd=w;
    }
    if(!verb && noun && !odd) verb=1;
    if(verb==5 && noun>=64 && noun<=69) verb=noun;
    /* SUELTA drops things but sets people free. */
    if(verb==3 && (noun==118 || noun==121)) verb=28;
}
static u8 has(u8 i) {return !i || g.loc[i]==CARRY;}
static u8 done(u8 f) {return !f || g.flags[f];}
static void block(u16 id) {
    tell(id,RED);
    effect(4);
}

/* Set a flag with everything that comes with it: men, pictures, fame. */
static void raise(u8 f) {
    static const u8 moments[]={24,34, 30,35, 12,36, 17,37, 0};
    const u16 *p;
    const u8 *q;
    u8 fame=honour();
    if(!f) return;
    g.flags[f]=1;
    for(p=gains;*p;p+=2) if(*p==f) g.men+=p[1];
    for(q=moments;*q;q+=2) if(*q==f) scene(q[1],PLAIN);
    if(honour()>fame) fresh=1;
}
static void carry(u8 i) {
    if(i) g.loc[i]=CARRY;
}

/* Chapter cards. The picture goes back to ink while they are up. */
static void flourish(u8 y) {
    at(3,y,SEPIA);
    glyph(4); repeat(14,3); hue=GOLD;
    glyph(8);glyph(2);glyph(2);glyph(8);
    hue=SEPIA; repeat(14,3); glyph(5);
}
static void card(u8 n) {
    u8 i;
    still=1;
    SPRITES=0;
    veil(SEPIA);
    mood=UNPAINTED;
    clear(16,9);
    flourish(17);
    flourish(23);
    for(i=0;i<3;i++) center(19+i,i==0?GOLD:i==1?WHITE:SILVER,CARD+3*n+i);
    effect(12);
    wait();
}

/* A page of the epilogue or a vision. */
static void slide(u8 pic,u8 m,u16 id,u8 color) {
    scene(pic,m);
    ribbon(header);
    clear(22,3);
    tell(id,color);
    wait();
}

static void spirit(u8 n) {
    clear(23,1);
    at(1,23,GOLD);
    print("Ánimo ");
    while(n--) {glyph(7);glyph(32);}
}
static u8 match(u8 code) {
    if(!code) return 0;
    if(code>=200) return pick==code-200;
    if(code>=160) return noun==code-160;
    return (code<100?verb:noun)==code;
}
static void impact(const Lance *l,u8 hit) {
    u8 i,m=mood;
    effect(hit?l->hit:l->miss);
    if(!flashes || !PICTURE || l->song!=11) return;
    paint(hit?FLASH:BLOOD,0);
    for(i=8;i--;) {
        if(!hit) RAM(0xd016)=8|((i&1)?i>>1:0);
        tick();
        if(hit && i==5) break;
    }
    RAM(0xd016)=8;
    paint(m,0);
}
/* Read the field, choose one of three orders, live with it. A mistake
   costs heart and men and the story goes on. See LANCES in gesta.py. */
static void fight(u8 n) {
    const Lance *l;
    const u8 *p, *s;
    u8 b,nerve,i,good,wins;
    u16 text,extra;
    remember();
    for(;;) {
        l=lances+n;
        fresh=0;
        nerve=l->nerve+g.flags[l->bonus1]+g.flags[l->bonus2];
        song(l->song);
        ribbon(l->text);
        clear(22,3);
        tell(l->text+2,WHITE);
        effect(16);
        wait();
        if(l->show && PICTURE) {
            memcpy(backstage,SCRIPT,128);
            memcpy(SCRIPT,overlays+128*(l->show-1),128);
            initLights();
        }
        duel=n+1;
        for(b=0;b<l->beats && nerve;) {
            p=beats+3*(l->beat+b);
            text=l->text+p[0];
            if(p[2]!=255 && (frames&1)) {text+=3; ++p;}
            if(PICTURE && mood!=l->mood[b]) paint(l->mood[b],0);
            fresh=0;
            ribbon(l->text);
            tell(text,GOLD);
            clear(22,1);
            at(1,22,AQUA);
            write(l->text+1);
            spirit(nerve);
            for(;;) {
                readLine();
                pick=input[0]-'1';
                extra=good=0;
                if(pick>2) {
                    parse();
                    for(i=0;i<6;i++) if(match(l->code[i])) pick=i>>1;
                }
                for(s=secrets;*s;s+=5) if(s[0]==duel && s[1]==b+1 && match(s[2])) {
                    raise(s[3]);
                    if((extra=s[4])!=0) good=1;
                }
                if(good || pick<3) break;
                clear(23,1);
                at(1,23,RED);
                write(SAY_RUSH);
                effect(4);
            }
            good|=pick==p[1];
            clear(22,3);
            if(good) {
                impact(l,1);
                tell(extra?extra:text+1,GREEN);
                ++b;
            } else if(l->last==FREE && b==l->beats-1) {
                tell(text+2,SILVER);
                ++b;
            } else {
                --nerve;
                if(l->blood) g.men-=g.men/20;
                impact(l,0);
                tell(text+2,RED);
                if(l->last!=REPEAT || b<l->beats-1) ++b;
            }
            ribbon(l->text);
            spirit(nerve);
            if(fresh) effect(3);
            /* Whoever types 1 and RETURN must not miss the outcome. */
            for(i=45;i && cbm_k_getin()!=CR;i--) tick();
            wait();
        }
        duel=0;
        if(l->show && PICTURE) {
            memcpy(SCRIPT,backstage,128);
            initLights();
        }
        fresh=0;
        if(nerve) {
            raise(l->win);
            carry(l->give);
            carry(l->give2);
        }
        if(l->always) g.flags[l->always]=1;
        if(PICTURE && mood) paint(PLAIN,0);
        ribbon(l->text);
        clear(22,3);
        tell(l->text+(nerve?3:4),nerve?GREEN:RED);
        effect(nerve?3:4);
        if(!l->next || !(nerve || l->on)) break;
        n=l->next-1;
        wait();
    }
    if(l->win==MUNO_WON) {
        wait();
        wins=g.flags[PERO_WON]+g.flags[MARTIN_WON]+g.flags[MUNO_WON];
        if(wins>1) {
            raise(20);
            tell(TALLY+3-wins,WHITE);
            effect(12);
        } else {
            finish=1;
            tell(TALLY+2,RED);
            return;
        }
    }
    song(songs[g.rm]);
    ribbon(g.rm);
    status();
}

static void travel(u8 d) {
    const u8 *p;
    u8 i,dest=routes[6*g.rm+d];
    if(!dest) {block(T("No hay camino por ahí."));return;}
    for(p=gates;*p;p+=7) {
        if(p[0]!=g.rm || p[1]!=d) continue;
        if(done(p[2]) && done(p[3]) && has(p[4])) continue;
        finish=p[5];
        if(finish) remember();
        block(p[6]);
        return;
    }
    remember();
    g.rm=dest;
    if(!g.flags[CROSSED]) {
        if(dest==12) {
            g.flags[CROSSED]=1;
            g.men+=g.flags[LATE]?TOO_LATE:ON_TIME;
        } else if(!g.flags[LATE] && ++g.moves==DEADLINE) {
            g.flags[LATE]=1;
            g.men-=20;
        }
    }
    if(dest==18 && !g.flags[CARD2]) {
        g.flags[CARD2]=1;
        scene(18,PLAIN);
        card(1);
    }
    enter();
    /* Somebody has something to say, once. */
    for(p=barks,i=0;i<BARKS;p+=3,i++) {
        if((p[0]!=g.rm && p[0]!=ANY) || !done(p[1]) || (p[2] && g.flags[p[2]])) continue;
        if(g.heard[i>>3]&(1<<(i&7))) continue;
        g.heard[i>>3]|=1<<(i&7);
        at(1,21,AQUA);
        write(BARK+i);
        break;
    }
    switch(dest) {
    case 7: case 19: case 23: case 30: effect(9); break;
    case 8: case 9: case 29: effect(10); break;
    case 4: case 6: case 10: case 22: case 24: case 25: effect(14); break;
    default: effect(g.flags[5]?21:14);
    }
}

/* The order of same-verb rules matters, e.g. the sealed chests. */
static const u8 actionSound[]={
    0,13,14,7,8,21,12,2,12,6,2,9,12,13,10,12,10,10,
    0,0,0,0,8,12,3,8,10,3,3,3,11,6,14,2,13,12,7,7,6,7,20,8,21,12,4
};
static u8 special(void) {
    const u8 *p;
    u8 f,kind;
    for(p=rules;*p;p+=15) {
        if((p[0]!=g.rm && p[0]!=ANY) || p[1]!=verb || (p[2] && p[2]!=noun)) continue;
        if(!done(p[3]) || !done(p[4]) || !done(p[5]) || !has(p[8])) continue;
        if(g.flags[p[6]] || g.flags[p[7]]) continue;
        f=p[9];
        kind=p[13];
        if(kind>16) {fight(kind-17);return 1;}
        if(f || p[10] || p[12] || kind) remember();
        fresh=0;
        raise(f);
        carry(p[10]);
        carry(p[11]);
        if(p[12]) g.loc[p[12]]=0;
        if(kind==3) g.men-=15;
        else if(kind<3) finish=kind;
        ribbon(g.rm);
        tell(p[14],finish==1?RED:WHITE);
        if(fresh) effect(3);
        else if(f && f<sizeof(actionSound)) effect(actionSound[f]);
        else if(p[10] || p[12]) effect(6);
        if(kind>3) {
            /* Straight to Corpes, or home with the newly-weds. */
            wait();
            g.rm=kind==4?28:22;
            if(kind==5) {scene(22,PLAIN);card(2);}
            enter();
            effect(kind==5?11:21);
        } else status();
        return 1;
    }
    return 0;
}
static void list(u8 place) {
    u8 i,x=0,y=17,n;
    clear(17,5);
    for(i=1;i<=30;i++) if(g.loc[i]==place) {
        unpack(OBJECT+i);
        n=strlen(line);
        if(x+n>38) { x=0;++y; }
        at(1+x,y,WHITE);
        print(line);
        x+=n+1;
    }
    if(!x) center(19,SILVER,T("Nada por ahora."));
}
static void journal(void) {
    u8 i,d;
    clear(17,5);
    center(17,GOLD,T("Las doce gestas"));
    for(i=0;i<DEEDS;i++) {
        d=g.flags[deeds[i]];
        at(3+13*(i%3),18+i/3,d?GREEN:SILVER);
        glyph(d?1:'-');
        glyph(32);
        write(DEED+i);
    }
    effect(13);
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
static void credits(void) {
    u8 c,back=mode;
    clear(16,9);
    flourish(16);
    center(17,GOLD,T("Tombatossals Softworks LLC"));
    banner(4); banner(33);
    center(19,AQUA,T("Hecho por"));
    center(20,WHITE,T("David Abellán"));
    center(21,WHITE,T("Ignacio Pineda"));
    center(22,WHITE,T("Pablo Huguet"));
    flourish(23);
    center(24,SILVER,T("RETURN  Volver"));
    song(9);
    announce(0xaf);
    do {c=key(0);} while(c!=CR && c!=32 && c!='C');
    READY=0;
    song(back);
}
static void handle(void) {
    u8 i,n;
    if(noun==TODO && verb==2) {
        for(i=1,n=0;i<=30;i++) if(g.loc[i]==g.rm && canTake[i]) {
            if(!n) remember();
            n=1;
            g.loc[i]=CARRY;
        }
        if(!n) {block(T("No queda nada que coger."));return;}
        tell(T("Lo recoges todo."),GREEN);
        effect(6);
        status();
        return;
    }
    if(!noun) {block(T("¿Qué cosa, Campeador?"));return;}
    if(noun>30) {
        block(verb==1?SAY_NOTHING:T("Eso se queda donde está."));
        return;
    }
    if(verb==3) {
        if(!has(noun)) {block(T("No lo llevas."));return;}
    } else if(!has(noun) && g.loc[noun]!=g.rm) {block(T("Aquí no lo ves."));return;}
    if(verb==1) {tell(EXAM+noun,WHITE);return;}
    if(verb==2 && has(noun)) {block(T("Ya lo llevas."));return;}
    if(!canTake[noun]) {block(T("Eso se queda donde está."));return;}
    remember();
    g.loc[noun]=(verb==2)?CARRY:g.rm;
    clear(17,5);
    at(1,17,GREEN);
    print(verb==2?"Tomas ":"Dejas ");
    write(OBJECT+noun);
    glyph('.');
    effect(verb==3?7:(noun==14 || noun==29)?8:6);
    status();
}
static void play(void) {
    const u8 *p;
    parse();
    if(verb>=64) {travel(verb-64);return;}
    if(special()) return;
    if(odd) {
        /* Name the word, so that nobody blames the story. */
        clear(17,5);
        at(1,18,RED);
        glyph('"');
        print(odd);
        print("\":");
        at(1,19,RED);
        write(UNKNOWN+(frames&3));
        effect(4);
        return;
    }
    if(verb==1 && !noun) {enter();return;}
    if(verb<=3) {handle();return;}
    switch(verb) {
    case 4: list(CARRY);effect(13);return;
    case 12: tell(SAY_HELP,AQUA);return;
    case 46:
        if(disk(0)) {tell(T("Partida grabada."),GREEN);effect(7);}
        else block(T("No pude grabar. Comprueba el disco."));
        return;
    case 47:
        if(disk(1)) effect(13);
        else block(T("No hay una partida válida en el disco."));
        return;
    case 48: tell(SAY_CAVE,AQUA);return;
    case 49: tell(SAY_SING,GOLD);effect(5);return;
    case 50: tell(SAY_DANCE,GOLD);effect(15);return;
    case 51: tell(SAY_HAIL,GOLD);effect(12);return;
    case 54: tell(HINT+g.rm,AQUA);return;
    case 55: journal();return;
    case 56:
        sound=!sound;
        song(mode);
        tell(sound?T("Vuelve la música."):T("Calla la música."),GOLD);
        return;
    case 57: rewindTurn();return;
    case 58: credits();describe();return;
    case 61:
        flashes=!flashes;
        tell(flashes?T("Los lances vuelven a sacudir la página."):T("Los lances ya no dan destellos."),GOLD);
        return;
    }
    if(verb==53 && noun==7 && has(7)) {tell(SAY_WINE,GOLD);return;}
    for(p=idle;*p;p++) if(*p==verb) {tell(IDLE+(p-idle),SILVER);return;}
    block(T("No puedes hacerlo aquí. F5 da pistas."));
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
    finish=undo=last[0]=fresh=0;
    memset(&g,0,sizeof(g));
    g.version=2;
    g.rm=1;
    g.men=60;
    memcpy(g.loc,startLoc,31);
    scene(33,PLAIN);
    for(;;) {
        clear(16,9);
        flourish(16);
        logo();
        center(19,GOLD,T("\002  C A M P E A D O R  \002"));
        flourish(20);
        center(21,SILVER,T("Desterrado por el rey, te quedan"));
        center(22,SILVER,T("nueve días para dejar Castilla."));
        center(23,AQUA,T("RETURN Partir  R Recuperar  C Créditos"));
        song(1);
        announce(0xab);
        do { c=key(0); } while(c!=CR && c!='R' && c!=32 && c!='C');
        READY=0;
        if(c!='C') break;
        credits();
    }
    if(c=='R') {
        if(disk(1)) return;
        clear(16,9);
        block(T("No hay partida. Empiezas en Vivar."));
        wait();
    }
    /* Somebody in the square begins to sing. */
    paint(MEMORY,1);
    clear(16,9);
    tell(SAY_FRAME,GOLD);
    wait();
    card(0);
    enter();
}
/* Death gives the hand back to the angel once, if you slept by the Duero. */
static u8 ending(void) {
    const u8 *p;
    u16 text=told;
    u8 c,i,n=honour();
    if(finish==1) {
        if(g.flags[24] && !g.flags[GRACE]) {
            wait();
            effect(10);
            slide(34,NIGHT,SAY_GRACE,GOLD);
            memcpy(&g,&prior,sizeof(State));
            g.flags[GRACE]=1;
            undo=finish=0;
            enter();
            return 0;
        }
        scene(38,PLAIN);
        song(3);
        ribbon(T("Fin del destierro"));
        tell(text,RED);
        clear(22,3);
        center(23,GOLD,T("R  Reintentar     RETURN  Portada"));
        announce(0xad);
        do { c=key(0); } while(c!=CR && c!='R');
        READY=0;
        if(c=='R') {rewindTurn();return 0;}
        return 1;
    }
    wait();
    for(i=0;n<ranks[i];) ++i;
    scene(n>=6?40:39,PLAIN);
    song(n>=6?5:4);
    fresh=1;
    ribbon(RANK+3*i);
    clear(17,8);
    center(18,WHITE,T("Elvira y Sol, señoras de dos reinos."));
    center(20,GOLD,RANK+3*i+1);
    center(21,GOLD,RANK+3*i+2);
    center(23,AQUA,T("RETURN  Años después"));
    announce(0xad);
    do { c=key(0); } while(c!=CR);
    READY=0;
    /* What became of those who crossed your path, by the light of memory. */
    song(9);
    fresh=0;
    header=T("Años después");
    text=TALE;
    for(p=tale;*p;p+=3,text+=3) {
        slide(*p,MEMORY,text+(g.flags[p[1]]?0:(p[2] && g.flags[p[2]])?1:2),WHITE);
    }
    header=T("Plaza de Burgos");
    slide(4,MEMORY,g.flags[NINA]?SINGER:SINGER+1,GOLD);
    journal();
    wait();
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
