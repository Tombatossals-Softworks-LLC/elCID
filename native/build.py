"""Build both native editions. Python 3.10+ and cc65. c1541 is optional."""
from collections import Counter
from pathlib import Path
import json, os, sys, shutil, tempfile, textwrap, subprocess, re
from luces import animation, overlays, pack
from font import capitals, charset, encode

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "build"))
import cidspec as S
import gesta as G
import prosa as P
from easyflash import create as build_cart

# Where things live. The C64 receives pictures straight on screen, so its
# program and stack may grow up to the colour buffer at $bc00.
ATTIC = {"64": 0xc600, "128": 0x8e00}
ATTIC_END = {"64": 0xe000, "128": 0xff00}
LOAD_END = {"64": 0xd000, "128": 0xff00}
CEILING = {"64": 0xbc00, "128": 0xa800}
STACK = {"64": 0x200, "128": 0x400}

def run(*args):
    subprocess.run(list(map(str,args)),check=True)

def padded(fs,n):
    assert len(fs)<=n
    return list(fs)+[0]*(n-len(fs))

def data(f,name,vals,kind="u8"):
    f.write(f"static const {kind} {name}[] = {{\n")
    for n in range(0,len(vals),24):
        f.write("  "+",".join(map(str,vals[n:n+24]))+",\n")
    f.write("};\n")

# ------------------------------------------------------------------ the book
class Book:
    """Every line of prose, in the order the program numbers it."""
    def __init__(self):
        self.text, self.seen = [""], {}

    def say(self, s, rows=5, width=38):
        """Wrap and file a message. The same words share a number."""
        s="\n".join("\n".join(textwrap.wrap(x,width,break_long_words=False,break_on_hyphens=False))
                    for x in s.split("\n"))
        lines=s.split("\n")
        assert len(lines)<=rows and all(len(x)<=width for x in lines), (s,lines)
        if s in self.seen: return self.seen[s]
        return self.add(s)

    def add(self, s):
        self.text.append(s)
        return self.seen.setdefault(s,len(self.text)-1)

    def series(self, messages, rows=5, width=38):
        """Consecutive numbers, repeated or not. Returns the first one."""
        first=len(self.text)
        for s in messages:
            old=self.seen
            self.seen={}
            self.say(s,rows,width) if s else self.text.append("")
            self.seen=old
        return first

def press(messages):
    """Byte-pair compression. A byte is a letter or a pair of earlier bytes."""
    plain=[encode(s) for s in messages]
    letters=sorted(set(b"".join(plain)))
    code={c:i for i,c in enumerate(letters)}
    coded=[bytes(code[c] for c in m) for m in plain]
    pairs,depth=[],[0]*len(letters)
    for token in range(len(letters),256):
        a,b=Counter(pair for m in coded for pair in zip(m,m[1:])).most_common(1)[0][0]
        pairs.append((a,b))
        depth.append(1+max(depth[a],depth[b]))
        coded=[m.replace(bytes((a,b)),bytes((token,))) for m in coded]
    assert max(depth)<24 and max(map(len,coded))<256 and max(map(len,plain))<256
    print("text",sum(map(len,plain)),"->",sum(map(len,coded))+2*len(pairs)+len(coded),"bytes,",len(coded),"messages")
    return letters,pairs,coded

def shelve(target, press, shelf):
    """Write libro.inc. shelf is the first free byte after the program."""
    letters,pairs,coded=press
    split,below=len(coded),sum(map(len,coded))
    if target=="64":
        # Fill up the main memory first. The rest goes under the I/O chips.
        while shelf+below>CEILING[target]-STACK[target]:
            split-=1
            below-=len(coded[split])
    filed=sum(map(len,coded))
    attic=ATTIC[target]
    up=filed-(below if target=="64" else 0)
    spare=ATTIC_END[target]-attic-up
    assert spare>=0, f"{target}: the attic is {-spare} bytes short"
    assert shelf+filed<=LOAD_END[target], f"{target}: program ends at ${shelf+filed:x}"
    rows=lambda name,vals: name+":\n"+"".join(
        "    .byte "+",".join(map(str,vals[n:n+24]))+"\n" for n in range(0,len(vals),24))
    Path("libro.inc").write_text(
        f"SHELF = {shelf}\nSPLIT = {split}\nBELOW = {below}\nFILED = {filed}\n"
        f"ATTIC = {attic}\nLITERALS = {len(letters)}\n.rodata\n"
        +rows("sizes",[len(m) for m in coded])+rows("letters",letters)
        +rows("first",[a for a,_ in pairs])+rows("second",[b for _,b in pairs]))
    return min(spare,LOAD_END[target]-shelf-filed)

# ------------------------------------------------------------- the vocabulary
def vocabulary():
    verbs=dict(S.VERB, pista=54, gestas=55, honra=55, musica=56, deshaz=57, creditos=58,
               deshacer=57, guia=12, **{"?":12,"m":1,"x":1})
    for code,words in G.VERBS.items():
        for w in words.split():
            if w not in G.KEEP:
                assert verbs.get(w,code)==code,(w,code,verbs[w])
                verbs[w]=code
    for i,words in enumerate(("n norte","s sur","e este","o oeste w","u sube arriba","d baja abajo")):
        for w in words.split(): verbs[w]=64+i
    nouns={}
    for i,(name,aliases,*_) in S.ITEMS.items():
        for w in [name]+aliases: nouns.setdefault(w,i)
    for w,i in S.SCEN.items(): nouns.setdefault(w,i)
    for code,words in G.NOUNS.items():
        for w in words.split():
            assert nouns.get(w,code)==code,(w,code,nouns[w])
            nouns[w]=code
    for w,i in verbs.items():
        if i>=64: nouns[w]=i
    return verbs,nouns

def lexicon(words):
    """Words of up to four letters match whole. Longer ones only need their
    first five, or as many as it takes to tell them from the others. That
    also covers DOMARLO, LIBERADLOS and most conjugations."""
    def find(table,w):
        return next((c for e,c in table if w==e or len(e)>4 and w.startswith(e)),0)
    table={}
    for w,c in words.items():
        n=min(len(w),5)
        while n<len(w) and any(o[:n]==w[:n] and oc!=c for o,oc in words.items()): n+=1
        table[w[:n]]=c
    table=sorted(table.items(),key=lambda e:(-len(e[0]),e[0]))
    # Drop what a shorter entry already covers.
    for e in list(table):
        rest=[x for x in table if x!=e]
        if all(find(rest,w)==c for w,c in words.items()): table=rest
    assert all(find(table,w)==c for w,c in words.items())
    packed=[]
    for w,c in table:
        b=encode(w.upper())
        packed.extend([c,*b[:-1],b[-1]|128])
    return packed+[0]

# ----------------------------------------------------------------- the tables
def script():
    """The rules of the classic edition with the changes in gesta.py."""
    common,used=[],set()
    for r in S.R:
        # A later prefix in CHANGES never shadows an earlier one.
        key=next((k for k in G.CHANGES if r["msg"].startswith(k)),None)
        r=dict(r)
        msg=next((k for k in G.MSG if r["msg"].startswith(k)),None)
        used|={key,msg}
        r["msg"]=G.MSG[msg] if msg else P.MSG[r["msg"]]
        if key:
            if G.CHANGES[key] is None: continue
            r.update(G.CHANGES[key])
        common.append(r)
    missing=(set(G.CHANGES)|set(G.MSG))-used
    assert not missing, missing
    return G.FIRST+common+G.LAST

def tables(source):
    """Write data.h and return the book and the C source with its messages
    filed: T("...") becomes a message number."""
    dirs="nseoud"
    verbs,nouns=vocabulary()
    items=[S.ITEMS[i][0] for i in range(1,31)]
    for i,name in {5:"enseña",16:"parias",17:"Colada",21:"Tizona",15:"botín",24:"pabellón",3:"Babieca"}.items():
        items[i-1]=name
    book=Book()
    const={}
    with open("data.h","w") as f:
        data(f,"font",charset())
        data(f,"initials",capitals())
        data(f,"startLoc",[0]+[it[2] for it in S.ITEMS.values()])
        data(f,"canTake",[0]+[it[3] for it in S.ITEMS.values()])
        data(f,"routes",[0]*6+[S.EXITS[r].get(d,0) for r in range(1,33) for d in dirs])
        data(f,"verbs",lexicon(verbs))
        data(f,"nouns",lexicon(nouns))
        assert book.series([P.NAMES[r] for r in range(1,33)],1,25)==1
        const["OBJECT"]=book.series(items,1)-1

        # These are numbered with one byte.
        rules,told,gates,change,secrets=[],[],[],[],[]
        for r in script():
            text=0 if r["kind"]>16 else book.say(r["msg"])
            told.append((r["room"],r["v"],r["o"],text))
            rules.extend([r["room"],r["v"],r["o"],*padded(r["need"],3),
                          *padded(r["forbid"],2),r["needi"],*padded(r["setf"],1),
                          r["give"],r["give2"],r["take"],r["kind"],text])
        data(f,"rules",rules+[0])
        for (rm,d),g in S.GATE.items():
            gates.extend([rm,dirs.index(d),*padded(g["needf"],2),g["needi"],int(g["lose"]),book.say(P.GATES[rm,d])])
        data(f,"gates",gates+[0])
        ours={a[:2] for a in G.AFTER}
        after=G.AFTER+[a for a in P.AFTER if a[:2] not in ours]
        after.sort(key=lambda a: G.AFTER_FIRST.get(a[0])!=a[1])
        for room,flag,message in after:
            change.extend((room,flag,book.say(message,4)))
        data(f,"changes",change+[0])
        for lance,beat,key,flag,text in G.SECRETS:
            secrets.extend((lance,beat,G.key(key),flag,book.say(text) if text else 0))
        data(f,"secrets",secrets+[0])
        assert len(book.text)<=256, len(book.text)

        desc={**P.DESC,**G.DESC}; hints={**P.HINTS,**G.HINTS}
        const["DESC"]=book.series([desc[i] for i in range(1,33)],4)-1
        const["HINT"]=book.series([hints[i] for i in range(1,33)],4)-1
        const["EXAM"]=book.series([P.EXAM[i] for i in range(1,31)])-1

        # The lances. Name, orders, call, victory, defeat and then the beats.
        beats,lances=[],[]
        for l in G.LANCES:
            l={**G.LANCE,**l}
            row="  ".join(f"{i} {o[0]}" for i,o in enumerate(l["orders"],1))
            text=book.series([l["name"]],1,25)
            book.series([row],1)
            book.series([l["intro"],l["won"],l["lost"]])
            first=len(beats)//3
            for versions in l["beats"]:
                beats.extend((len(book.text)-text,versions[0][1],versions[1][1] if len(versions)>1 else 255))
                for see,_,good,bad in versions: book.series([see,good,bad])
            n=len(l["beats"])
            assert n<=5
            values=[text,first,n,l["nerve"],*l["bonus"],l["song"],l["show"],*l["sounds"],l["last"],
                    l["blood"],l["win"],l["always"],l["give"],l["give2"],l["next"],l["on"],
                    *(G.key(k) for o in l["orders"] for k in o[1:]),*padded(l["moods"],5)]
            lances.append(values)
        data(f,"beats",beats)
        f.write("static const Lance lances[] = {\n"+"".join("  {"+",".join(map(str,v))+"},\n" for v in lances)+"};\n")

        const["TALLY"]=book.series(G.TALLY)
        barks=[]
        for room,need,forbid,_ in G.BARKS: barks.extend((room,need,forbid))
        data(f,"barks",barks+[0])
        const["BARK"]=book.series([b[3] for b in G.BARKS],1)
        const["BARKS"]=len(G.BARKS)
        data(f,"idle",[*G.IDLE,0])
        const["IDLE"]=book.series(G.IDLE.values(),2)
        data(f,"deeds",[flag for flag,_ in G.DEEDS])
        const["DEED"]=book.series([name for _,name in G.DEEDS],1,9)
        const["DEEDS"]=len(G.DEEDS)
        data(f,"gains",[v for flag,men in G.GAINS.items() for v in (flag,men)]+[0],"u16")
        data(f,"tale",[v for e in G.EPILOGUE for v in (e[0],e[1],e[3])]+[0])
        const["TALE"]=book.series([t for e in G.EPILOGUE for t in (e[2],e[4],e[5])])
        data(f,"overlays",[b for actors in overlays for b in pack(actors)])
        const["SINGER"]=book.series(G.SINGER[1:])
        const["CARD"]=book.series([s for card in G.CARDS for s in card],1,40)
        const["RANK"]=book.series([s for rank in G.RANKS for s in rank[1:]],1,40)
        data(f,"ranks",[rank[0] for rank in G.RANKS])
        const["UNKNOWN"]=book.series(G.UNKNOWN,1)
        for name,text in G.SCENES.items(): const["SAY_"+name.upper()]=book.say(text)
        for name in ("NINA","GRACE","LATE","CROSSED","CARD2","PERO_WON","MARTIN_WON","MUNO_WON",
                     "ON_TIME","TOO_LATE","DEADLINE","ANY","TODO","SKIP"):
            const[name]=getattr(G,name)
        assert len(set(const))==len(const)
        # The program's own remarks go in the same book.
        def file(m):
            text=re.sub(r"\\([0-7]{3})",lambda o:chr(int(o[1],8)),m[1])
            return str(book.say(text.replace("\\n","\n").replace('\\"','"'),5,40))
        source=re.sub(r'\bT\("((?:[^"\\]|\\.)*)"\)',file,source)
        for name,value in const.items(): f.write(f"#define {name} {value}\n")
    return book,source,dict(rules=told,gates=[(rm,d) for rm,d in S.GATE],hints=const["HINT"],exam=const["EXAM"],object=const["OBJECT"])

# -------------------------------------------------------------------- the disks
def disk(out,side,images):
    files=[] if side=="B" else [("game.prg","elcid")]
    files.extend((f"r{i:02}.prg",f"r{i:02}") for i in images)
    label="cid leyenda "+(side or "l")
    if shutil.which("c1541"):
        run("c1541","-format",label+",cl",out.suffix[1:],out.name,
            *(x for file,name in files for x in ("-write",file,name)))
        listing=subprocess.check_output(["c1541","-attach",out.name,"-list"],text=True)
        assert listing.lower().count(" prg")==len(files), listing
        free=next(l.strip() for l in listing.splitlines() if "blocks free" in l.lower())
        shutil.copyfile(out.name,out)
    else:
        from disk import create
        image,free=create(out.suffix[1:],label,"cl",[(name,Path(file).read_bytes()) for file,name in files])
        out.write_bytes(image)
        free=f"{free} blocks free."
    print(out.name,free)

# Side B repeats the pictures the end of the story comes back to.
SIDES={"A":[*range(1,17),33,34,38], "B":[4,6,15,*range(17,33),*range(34,41)]}

def link(target):
    stem="leyenda"+target
    sources=["vault.s","vic.s","sid.s","luces.s"]+(["bank.s"] if target=="128" else [])
    for x in sources: shutil.copyfile(HERE/x,x)
    flags=["-C",HERE/"c128.cfg"] if target=="128" else ["-Wl",f"-D__HIMEM__={CEILING['64']}"]
    run("cl65","-t","c"+target,"-Or","-Cl","-Wl",f"-D__STACKSIZE__={STACK[target]}",*flags,
        "-m",stem+".map","-Ln",stem+".lbl","-o","game.prg","game.c",*sources)
    ends={m[1]:int(m[2],16)+1 for m in
          re.finditer(r"^(ONCE|BSS) +[0-9A-F]{6}  ([0-9A-F]{6})",Path(stem+".map").read_text(),re.M)}
    return max(ends.values())

def build(out=ROOT,debug=None):
    # cc65 natively uses PETSCII. Text data and script are in our own glyph map.
    book,source,index=tables((HERE/"cid.c").read_text(encoding="utf8"))
    Path("game.c").write_text(re.sub(r'[^\x00-\x7f]',lambda m:'\\%03o'%encode(m[0])[0],source))
    pressed=press(book.text)
    for i in range(1,41):
        art=(HERE/"art"/f"{i:02}.vic").read_bytes()
        assert len(art)==5760
        Path(f"r{i:02}.prg").write_bytes(b"\x00\xa8"+art+animation(i))
    for target in ("64","128"):
        stem="leyenda"+target
        # Link twice. The first pass only tells how long the program is.
        shelve(target,pressed,0x4000)
        shelf=link(target)
        spare=shelve(target,pressed,shelf)
        assert link(target)==shelf
        assert target=="64" or shelf<=CEILING[target]-STACK[target]
        prg=Path("game.prg").read_bytes()
        start=prg[0]|prg[1]<<8
        prg=prg.ljust(shelf-start+2,b"\0")
        assert len(prg)==shelf-start+2
        Path("game.prg").write_bytes(prg+b"".join(pressed[2]))
        print(target,Path("game.prg").stat().st_size,"bytes, program ends at",hex(shelf)+",",spare,"spare")
        if debug:
            # What native/tools/play.mjs needs to read the screen and memory.
            debug.mkdir(parents=True,exist_ok=True)
            for x in (stem+".map",stem+".lbl","game.prg"): shutil.copyfile(x,debug/(stem+"-"+x))
            (debug/"font.bin").write_bytes(bytes(charset()))
            (debug/"guion.json").write_text(json.dumps(dict(
                lances=[[[(v[0],v[1]) for v in beat] for beat in l["beats"]] for l in G.LANCES],
                exits=S.EXITS, words=vocabulary(), book=book.text,
                **index)))
        if target=="64": build_cart(out/"leyenda64.crt")
        disk(out/(stem+".d81"),"",range(1,41))
        for side,images in SIDES.items(): disk(out/f"{stem}-{side.lower()}.d64",side,images)

if __name__=="__main__":
    # python native/build.py [output [debug]]
    places=[Path(x).resolve() for x in sys.argv[1:3]] or [ROOT]
    with tempfile.TemporaryDirectory(prefix="cid-") as temp:
        prev=os.getcwd()
        try:
            os.chdir(temp)
            build(*places)
        finally:
            os.chdir(prev)
