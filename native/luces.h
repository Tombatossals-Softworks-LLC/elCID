/* Four small, single-colour sprites over the hires picture. Each entry is
   an art-directed 8x8 animation inside the 24x21 hardware sprite. Coordinates
   are in picture space, not TV space. No changes to either bitmap plane. */
#define GLEAM 0
#define FLAME 1
#define WAVES 2
#define SWIFT 3
#define RAIN  4
#define DUST  5
static const u8 shapes[][8]={
    {0,0,0,16}, {0,0,16,56,16}, {0,16,16,254,16,16}, {0,0,16,56,16},
    {0,0,8,16,24,56,56,16}, {0,16,16,24,24,60,56,16},
    {0,32,16,16,24,56,56,16}, {0,0,16,16,48,56,56,16},
    {0,0,0,24}, {0,0,0,124,0,8}, {0,0,0,247,0,60}, {0,0,0,12,0,112},
    {0,0,130,68,56,16}, {0,0,0,198,56,16}, {0,0,0,0,56,68,130}, {0,0,0,68,56,16},
    {4,4,8,8,16}, {0,0,8,8,16,16}, {0,0,0,8,8,16,16}, {0,4,4,8,8,16},
    {0,0,0,16}, {0,0,0,24}, {0,0,0,16}, {0,0,0,0}
};
typedef struct { unsigned x; u8 y, kind; } Light;
static const Light lights[]={
    {0,0,0},
    {238,93,GLEAM}, {100,36,SWIFT}, {209,68,DUST},  {52,55,FLAME},
    {190,37,DUST},  {161,40,FLAME}, {206,99,WAVES}, {238,26,SWIFT},
    {34,74,FLAME}, {35,42,FLAME}, {171,97,WAVES}, {142,40,SWIFT},
    {132,31,SWIFT}, {53,55,GLEAM}, {184,29,SWIFT}, {232,32,DUST},
    {208,48,DUST}, {159,41,SWIFT}, {148,91,WAVES}, {172,34,SWIFT},
    {209,61,GLEAM}, {148,59,SWIFT}, {196,108,WAVES}, {201,44,GLEAM},
    {164,35,GLEAM}, {162,34,GLEAM}, {135,27,GLEAM}, {141,77,DUST},
    {170,26,GLEAM}, {195,106,WAVES}, {142,39,DUST}, {141,20,GLEAM},
    {175,104,GLEAM}, {191,26,DUST}, {210,59,DUST}, {218,69,WAVES},
    {189,28,GLEAM}, {137,20,RAIN}, {121,25,DUST}, {123,35,GLEAM}
};

static void initLights(void) {
    u8 i,j;
    for(i=0;i<24;i++) {
        u8 *sprite=(u8*)0xc400+(unsigned)i*64;
        memset(sprite,0,64);
        for(j=0;j<8;j++) sprite[3*j]=shapes[i][j];
    }
    RAM(0xd017)=RAM(0xd01d)=RAM(0xd01c)=RAM(0xd01b)=0;
}

static void animate(void) {
    const Light *spot=&lights[PICTURE];
    u8 i,t,p,k=spot->kind,y,msb=0,show=0,color,bit=1;
    unsigned x;
    if(!PICTURE) return;
    for(i=0;i<4;i++,bit<<=1) {
        x=spot->x+21; y=spot->y+47;
        t=frames+61*i;
        color=1;
        p=(t>>2)&3;
        switch(k) {
        case GLEAM:
            if(i || (t&127)>15) continue;
            break;
        case FLAME:
            if(i && !(i==1 && PICTURE==4)) continue;
            if(i) x+=204;
            p^=(t>>5)&1;
            color=(p&1)?7:1;
            break;
        case WAVES:
            if((t&63)>31) continue;
            p=(t>>3)&3;
            x=x-63+i*31+((t>>3)&15);
            y+=((i*5)&7);
            color=i&1?3:1;
            break;
        case SWIFT:
            if(i>1 || frames>200) continue;
            x=x-55+(frames>>1)+i*15;
            y+=i*7+((t>>5)&1);
            color=0;
            break;
        case RAIN:
            x=57+i*68-((t&63)>>1);
            y=56+(t&63);
            color=15;
            break;
        default:
            x=x-32+((t>>2)&63);
            y=y+12-((t>>1)&31);
            color=7;
        }
        if(x>=256) msb|=bit;
        RAM(0xd000+i*2)=(u8)x;
        RAM(0xd001+i*2)=y;
        RAM(0xd027+i)=color;
        RAM(0xc3f8+i)=16+k*4+p;
        show|=bit;
    }
    RAM(0xd010)=msb;
    RAM(0xd015)=show;
}
