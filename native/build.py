"""Build both native editions. Python 3.10+, cc65 and VICE c1541."""
from collections import Counter
from pathlib import Path
import os, sys, shutil, tempfile, textwrap, subprocess, re
from luces import animation
from font import capitals, charset, encode

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "build"))
import cidspec as S
from easyflash import create as build_cart

def run(*args):
    subprocess.run(list(map(str,args)),check=True)

def padded(fs,n):
    assert len(fs)<=n
    return list(fs)+[0]*(n-len(fs))

def data(f,name,vals):
    f.write(f"static const u8 {name}[] = {{\n")
    for n in range(0,len(vals),24):
        f.write("  "+",".join(map(str,vals[n:n+24]))+",\n")
    f.write("};\n")

def strings(f,name,array):
    f.write(f"static const char * const {name}[] = {{\n")
    for s in array:
        b=encode(s) if isinstance(s,str) else s
        f.write('  "'+''.join('\\%03o'%v for v in b)+'",\n')
    f.write("};\n")

def dictionary(f,messages):
    """Byte-pair compression. Tokens can reference only earlier pairs."""
    plain = [encode(s) for s in messages]
    coded, pairs = plain, []
    depth = [0]*144
    for token in range(144,256):
        a,b=Counter(pair for m in coded for pair in zip(m,m[1:])).most_common(1)[0][0]
        pairs.extend((a,b))
        depth.append(1+max(depth[a], depth[b]))
        coded=[s.replace(bytes([a,b]),bytes([token])) for s in coded]
    assert max(depth)<16
    data(f,"pairs",pairs)
    strings(f,"book",coded)
    print("text",sum(map(len,plain)),"->",sum(map(len,coded))+len(pairs),"bytes")

def tables():
    import prosa as P
    dirs="nseoud"
    verbs=dict(S.VERB, pista=54, gestas=55, honra=55, musica=56, deshaz=57, creditos=58,
               deshacer=57, guia=12, **{"?":12,"m":1,"x":1})
    for i,words in enumerate(("n norte","s sur","e este","o oeste w","u sube arriba","d baja abajo")):
        for w in words.split(): verbs[w]=64+i
    nouns={}
    for i,(name,aliases,*_) in S.ITEMS.items():
        for w in [name]+aliases: nouns.setdefault(w,i)
    for w,i in S.SCEN.items(): nouns.setdefault(w,i)
    for w,i in verbs.items():
        if i>=64: nouns[w]=i
    items=[""]+[S.ITEMS[i][0] for i in range(1,31)]
    for i,name in {5:"enseña",16:"parias",17:"Colada",21:"Tizona",15:"botín",24:"pabellón",3:"Babieca"}.items():
        items[i]=name
    rules, gates, prose = [],[],[]
    def say(s,rows=5):
        lines=textwrap.wrap(s,38,break_long_words=False,break_on_hyphens=False)
        assert lines and len(lines)<=rows and all(len(x)<=38 for x in lines), (s,lines)
        prose.append("\n".join(lines))
        assert len(prose)<=255
        return len(prose)-1
    with open("data.h","w") as f:
        data(f,"font",charset())
        data(f,"initials",capitals())
        data(f,"startLoc",[0]+[it[2] for it in S.ITEMS.values()])
        data(f,"canTake",[0]+[it[3] for it in S.ITEMS.values()])
        strings(f,"objects",items)
        strings(f,"names",[""]+[P.NAMES[r] for r in range(1,33)])
        assert max(map(len,P.NAMES.values()))<=25
        data(f,"routes",[0]*6+[S.EXITS[r].get(d,0) for r in range(1,33) for d in dirs])
        for name, words in [("verbs",verbs),("nouns",nouns)]:
            # Store each spelling once, prefixed with its meaning.
            packed=[]
            for w,v in sorted(words.items()):
                packed.extend([v,*encode(w.upper()),0])
            data(f,name,packed+[0])
        for tab,thing,n,rows in [('desc',P.DESC,32,4),('hint',P.HINTS,32,3),('exam',P.EXAM,30,5)]:
            data(f,tab,[0]+[say(thing[i],rows) for i in range(1,n+1)])
        for r in S.R:
            rules.extend([r["room"],r["v"],r["o"],*padded(r["need"],3),
                          *padded(r["forbid"],1),r["needi"],*padded(r["setf"],1),
                          r["give"],r["give2"],r["take"],r["kind"],say(P.MSG[r["msg"]])])
        data(f,"rules",rules+[0])
        for (rm,d),g in S.GATE.items():
            gates.extend([rm,dirs.index(d),*padded(g["needf"],2),g["needi"],int(g["lose"]),say(P.GATES[rm,d])])
        data(f,"gates",gates+[0])
        change=[]
        for room,flag,message in P.AFTER:
            change.extend((room,flag,say(message,4)))
        data(f,"changes",change+[0])
        dictionary(f,prose)
def disk(out,side,images):
    files=[] if side=="B" else [("game.prg","elcid")]
    files.extend((f"r{i:02}.prg",f"r{i:02}") for i in images)
    run("c1541","-format","cid leyenda "+(side or "l")+",cl",out.suffix[1:],out.name,
        *(x for file,label in files for x in ("-write",file,label)))
    listing=subprocess.check_output(["c1541","-attach",out.name,"-list"],text=True)
    assert listing.lower().count(" prg")==len(files), listing
    print(out.name,next(l.strip() for l in listing.splitlines() if "blocks free" in l.lower()))
    shutil.copyfile(out.name,out)

def build():
    tables()
    for i in range(1,41):
        art=(HERE/"art"/f"{i:02}.vic").read_bytes()
        assert len(art)==5760
        Path(f"r{i:02}.prg").write_bytes(b"\x00\xa8"+art+animation(i))
    for target in ("64","128"):
        stem="leyenda"+target
        # cc65 natively uses PETSCII. Text data and script are in our own glyph map.
        src=(HERE/"cid.c").read_text(encoding="utf8")
        Path("game.c").write_text(re.sub(r'[^\x00-\x7f]',lambda m:'\\%03o'%encode(m[0])[0],src))
        shutil.copyfile(HERE/"vic.s","vic.s")
        shutil.copyfile(HERE/"sid.s","sid.s")
        shutil.copyfile(HERE/"luces.s","luces.s")
        extra=[]
        if target=="128":
            shutil.copyfile(HERE/"bank.s","bank.s")
            extra.append("bank.s")
        flags=["-C",HERE/"c128.cfg"] if target=="128" else ["-Wl","-D__HIMEM__=0xA800"]
        run("cl65","-t","c"+target,"-Or","-Cl","-Wl","-D__STACKSIZE__=0x400",*flags,
            "-m",stem+".map","-Ln",stem+".lbl","-o","game.prg","game.c","vic.s","sid.s","luces.s",*extra)
        print(target,Path("game.prg").stat().st_size,"bytes")
        if os.environ.get("CID_DEBUG"):
            for x in (stem+".map",stem+".lbl","game.prg"):
                shutil.copyfile(x,Path(os.environ["CID_DEBUG"])/(stem+"-"+x))
        if target=="64": build_cart(ROOT/"leyenda64.crt")
        disk(ROOT/(stem+".d81"),"",range(1,41))
        disk(ROOT/(stem+"-a.d64"),"A",[*range(1,19),33,34,38])
        disk(ROOT/(stem+"-b.d64"),"B",[*range(18,34),*range(35,41)])

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="cid-") as temp:
        prev=os.getcwd()
        try:
            os.chdir(temp)
            build()
        finally:
            os.chdir(prev)
