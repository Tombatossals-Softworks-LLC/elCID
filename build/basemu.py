import re, os, cidspec as S

BAS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'elcid-c64d.bas')

# ---- parse ALL data from elcid.bas exactly as the BASIC READs it ----
order=[]  # list of (lineno, [tokens]) preserving DATA order
for raw in open(BAS):
    s=raw.strip()
    m=re.match(r'^(\d+)\s+data\s+(.*)$', s, re.I)
    if m:
        order.append((int(m.group(1)), m.group(2)))
order.sort(key=lambda x:x[0])

# Flatten DATA stream into a token list (strings stay strings, ints become ints)
# Mimic BASIC: read mixes numbers and strings. We tokenize per-line respecting quotes.
def toks(line):
    out=[]; i=0
    while i<len(line):
        c=line[i]
        if c=='"':
            j=line.index('"',i+1); out.append(('s',line[i+1:j])); i=j+1
            # skip following comma/space
            while i<len(line) and line[i] in ', ': i+=1
        elif c in ', ':
            i+=1
        else:
            j=i
            while j<len(line) and line[j] not in ',': j+=1
            t=line[i:j].strip()
            if t!='': out.append(('n',int(t)))
            i=j+1
    return out

stream=[]
for ln,body in order:
    stream.extend(toks(body))

pos=0
def rd():
    global pos
    v=stream[pos]; pos+=1; return v
def rdn():
    t=rd(); assert t[0]=='n', t; return t[1]
def rds():
    t=rd(); assert t[0]=='s', t; return t[1]

# line 10: nr,ni,nu
nr=rdn(); ni=rdn(); nu=rdn()
# line 12: for j=1 to nr*2+ni+nu: read z$  (skip room names/descs, item names, rule msgs as strings)
for _ in range(nr*2+ni+nu): rds()
# line 13: item names in$(1..ni)
inm=[None]+[rds() for _ in range(ni)]
# line 14: exits ex%(j,0..2) -- two directions packed six bits each per cell,
# in the order north|south, east|west, up|down (BASIC lines 682 and 920-925)
ex={}
for j in range(1,nr+1):
    for c in range(0,3):
        v=rdn()
        ex[(j,2*c+1)]=v & 63
        ex[(j,2*c+2)]=v >> 6
# line 15: il%(j) -- start room only.  Takeability is no longer a table: the
# build inlines the three non-takeable item numbers into line 623, so read them
# back out of the generated BASIC the same way everything else here is read.
il={}
for j in range(1,ni+1):
    il[j]=rdn()
NOTAKE=set()
for raw in open(BAS):
    m=re.match(r'^623 (.*?) then mg\$="eso no has de llevarlo', raw.strip())
    if m: NOTAKE={int(x) for x in re.findall(r'ob=(\d+)', m.group(1))}
assert NOTAKE, "could not read the non-takeable items back from line 623"
# line 16: rules ru%(0..nu-1, 0..7)  (emitted stable-sorted by room)
# columns: 0 room 1 verb 2 object 3 needed flags (packed base 64)
#          4 forbidden flag + set flag (packed) 5 items given (packed)
#          6 item taken + item required (packed) 7 kind
RW=8
RU=[tuple(rdn() for d in range(0,RW)) for j in range(0,nu)]
ru={(j,d):RU[j][d] for j in range(nu) for d in range(RW)}   # legacy 2-D view
# The BASIC scans only the current room's block (the rs% index); grouping the
# rows the same way here keeps first-match order identical and turns the hot
# loop from 76 dict lookups per command into a walk of ~3 tuples.
BYROOM={}
for j,row in enumerate(RU): BYROOM.setdefault(row[0],[]).append((j,row))
# line 17: rs%(1..nr) first-rule-of-room index (consume; scan order is already
# the DATA order here, so the index changes nothing for the emulator)
for j in range(0,nr):
    rdn()
# line 20: the ML blitter bytes sit where the old art table lived; consume the
# numeric run (the verbs section that follows starts with a string token)
while pos < len(stream) and stream[pos][0]=='n':
    rdn()
# line 31-32: verbs until "*"
vb={}
while True:
    t=rd()
    if t[0]=='s' and t[1]=='*': break
    w=t[1]; cd=rdn(); vb[w]=cd
# line 35-36: nouns until "*"
no={}
while True:
    t=rd()
    if t[0]=='s' and t[1]=='*': break
    w=t[1]; cd=rdn(); no[w]=cd

# Parse the guarded exits from the BASIC, without consulting cidspec.
gates = {}
for raw in open(BAS):
    m = re.match(r'^(?:67[0-9]|68[01]) if rm=(\d+) and dr=(\d+) then if (.*?) then (.*)$', raw.strip())
    if not m: continue
    room, dr, guard, action = m.groups()
    flags = [int(f) for f in re.findall(r'fl%\((\d+)\)=0', guard)]
    item = re.search(r'il%\((\d+)\)<>-1', guard)
    gates[int(room), int(dr)] = flags, int(item[1]) if item else 0, 'gw=2' in action

# ---- engine state ----
class B:
    def __init__(self):
        self.rm=1; self.fl=[0]*65; self.il=dict(il); self.gw=0; self.last=''
    def dirof(self,w):
        if w in ('n','norte'): return 1
        if w in ('s','sur'): return 2
        if w in ('e','este'): return 3
        if w in ('o','oeste'): return 4
        if w in ('sube','arriba'): return 5
        if w in ('baja','abajo'): return 6
        return 0
    def do(self,cmd):
        if self.gw: return
        parts=cmd.split()
        w1=parts[0] if parts else ''
        j=1
        while j < len(parts) and parts[j] in ("el","la","los","las","a","al","con","un","una","de","del"):
            j+=1
        w2=parts[j] if j < len(parts) else ""
        va=vb.get(w1,0); ob=no.get(w2,0)
        dv=self.dirof(w1)
        if va==5: dv=self.dirof(w2)
        # rule interpreter (700).  The needed-flag and give columns are packed
        # in base 64 and base 32, respectively, as on BASIC lines 704-710.
        fl=self.fl; il=self.il
        for ri,row in BYROOM.get(self.rm,()):
            if row[1]!=va: continue
            if row[2]!=0 and row[2]!=ob: continue
            t=row[3]; ok=True
            while t:
                if fl[t & 63]==0: ok=False; break
                t >>= 6
            if not ok: continue
            if row[4] & 63 and fl[row[4] & 63]==1: continue
            if row[6]>>5 and il.get(row[6]>>5)!=-1: continue
            if row[4]>>6: fl[row[4]>>6]=1
            t=row[5]
            if t>0:
                il[t & 31]=-1
                if t>31: il[t>>5]=-1
            if row[6] & 31: il[row[6] & 31]=0
            self.last='RULE%d'%ri
            if row[7]==1: self.gw=2
            elif row[7]==2: self.gw=1
            return
        # movement (670) with gates
        if dv>0:
            dr=dv
            gate=gates.get((self.rm,dr))
            if gate:
                flags,item,lose=gate
                if any(not self.fl[f] for f in flags) or (item and self.il.get(item)!=-1):
                    self.last='GATE_%d'%self.rm
                    if lose: self.gw=2
                    return
            nx=ex.get((self.rm,dr),0)
            if nx==0: self.last='no puedes ir por ahi.'; return
            self.rm=nx; self.last='->%d'%nx; return
        # generic
        if va==1:
            if ob==0: self.last='look'; return
            if 1<=ob<=ni:
                if self.il.get(ob)==self.rm or self.il.get(ob)==-1: self.last='exam'; return
                self.last='no ves eso aqui.'; return
            self.last='no ves nada de particular.'; return
        if va==2:
            if ob<1 or ob>ni: self.last='coger que?'; return
            if self.il.get(ob)==-1: self.last='ya lo llevas.'; return
            if self.il.get(ob)!=self.rm: self.last='no ves eso aqui.'; return
            if ob in NOTAKE: self.last='no puedes llevarte eso.'; return
            self.il[ob]=-1; self.last='coges'; return
        if va==3:
            if ob<1 or ob>ni or self.il.get(ob)!=-1: self.last='no llevas eso.'; return
            self.il[ob]=self.rm; self.last='dejas'; return
        if va==4:
            self.last='inv'; return
        if va==12: self.last='help'; return
        if va==0: self.last='no conozco ese verbo.'; return
        self.last='no puedo hacer eso ahora.'

# ---- run critical path through BASIC emu ----
import cidsim as C
path=[c.strip() for c in C.CRITPATH if c.strip()]
g=B()
for c in path:
    g.do(c)
    if g.gw: break
print('BASIC-emu result: gw=%d rm=%d'%(g.gw,g.rm))
print('flags set:', [i for i in range(1,64) if g.fl[i]])

print("\n=== LOSE CONDITIONS THROUGH BASIC-EMU ===")
def runB(cmds):
    g=B()
    for c in cmds:
        g.do(c)
        if g.gw: break
    return g
tests={
 'forzar puerta': "baja|monta babieca|sube|este|este|fuerza puerta".split('|'),
 'cruzar duero sin babieca': C.DUERO_FOOT,
 'abrir arcas selladas': "este|este|este|mira antolinez|sur|coge arena|oeste|llena arcas|sella arcas|abre arcas".split('|'),
 'abrir arcas vacias': "este|este|este|mira antolinez|sur|coge arena|oeste|abre arcas".split('|'),
}
for n,c in tests.items():
    g=runB(c)
    print(' %-26s gw=%d last=%s'%(n,g.gw,g.last))
for name, path in {
    "beber pozo sin purgar": C.until("echa reliquia") + ["bebe pozo"],
    "vence bucar sin tizona": C.until("cine tizona") + ["vence bucar"],
    "reta sin espadas": C.until("exige espadas") + ["reta infantes"],
}.items():
    g=runB(path)
    print(' %-26s gw=%d last=%s'%(name,g.gw,g.last))
    assert g.gw == 2, name
