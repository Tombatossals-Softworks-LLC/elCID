"""Rerun the native El Cid 0/7 route on an isolated D81 in VICE.

Run python build/vice_zero.py --target 64 from the
repository root. Requires the GTK3 VICE binaries on PATH.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import struct
import vice_smoke as V
C=V.cidsim

def data(g):
    return bytes([1, g.rm, *(f in g.flags for f in range(64)), 0,
                  *(g.loc[i] & 255 for i in range(1,31))])

def state_mem(v,addr=0,hi=0xa7ff):
    return v.send(1, struct.pack('<BHHBH',0,addr,hi,0,4 if v.c128 else 1))[2:]

def main(v, out):
    V.boot(v)
    ui=V.Native(v,out)
    ui.start()
    sim=C.Game()
    ram=state_mem(v)
    assert ram.count(data(sim))==1, 'Missing/ambiguous native game state'
    addr=ram.index(data(sim))
    print('State at $%04x' % addr,flush=True)
    def check(cmd):
        d=data(sim)
        actual=state_mem(v,addr,addr+len(d)-1)
        wrong=[(i,a,b) for i,(a,b) in enumerate(zip(actual,d)) if a!=b]
        assert not wrong, (cmd,sim.rm,'State offset, actual, expected',wrong)
    def run(cmd):
        nonlocal sim,prev,saved
        expected=copy.deepcopy(sim)
        if cmd=='graba': saved=copy.deepcopy(sim)
        elif cmd=='recupera':
            if saved: expected=copy.deepcopy(saved)
        elif cmd=='deshaz':
            expected=prev
        else:
            expected.do(cmd)
            if data(expected)!=data(sim): prev=sim
        state=ui.command(cmd, bool(expected.over))
        score=len(expected.flags & {22,24,26,27,28,29,30})
        ui.check(state,expected.rm,score)
        sim=expected
        check(cmd)
    prev=saved=None
    run('recupera')
    run('coge el manto')
    run('deshaz')
    run('ve al este')
    run('deshaz')
    run('pista')
    run('gestas')
    print('No save / DESHAZ on inventory + movement / hints OK',flush=True)

    cmds=[]
    for cmd in C.CRITPATH:
        if cmd=='echa reliquia': cmds.extend(['coge la cidra','echa la cidra'])
        elif cmd=='mira nina': cmds.append('habla con la nina')
        elif cmd=='coge manto': cmds.append('  coge   el  manto')
        elif cmd=='da colada': cmds.extend(['graba','da colada','recupera','da colada'])
        elif cmd in ('cava','duerme','mira altar','mueve atril','da vianda','doma leon','convida moros'): continue
        elif cmd=='espera': cmds.extend(['asalta','este','espera'])
        elif cmd=='finge': cmds.extend(['asalta','este','finge'])
        elif cmd=='coge arena': cmds.extend(['coge arena','cava','deshaz'])
        elif cmd=='muestra jirones': cmds.extend(['reta infantes','sube','muestra jirones'])
        else: cmds.append(cmd)
    retry=False
    for i,cmd in enumerate(cmds,1):
        run(cmd)
        if sim.rm==4 and not retry:
            ui.retry()
            retry=True
            check('retry')
            print('Burgos death / R retry OK',flush=True)
        if i%20==0: print(i,cmd,sim.rm,flush=True)
    assert sim.over==1 and ui.picture==39 and v.ram()[0x3f3]==2
    v.capture(out,'normal',39)
    v.keys('\r')
    ui.state('replay',0xab)
    print('0/7 normal victory, frame 39 exact and replay OK. All flags + items matched every command.',flush=True)

if __name__=='__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--target', choices=['64','128'], default='64')
    ap.add_argument('--ntsc', action='store_true')
    ap.add_argument('--out', type=Path)
    args = ap.parse_args()
    disk = V.ROOT/f'leyenda{args.target}.d81'
    out = args.out
    if out:
        out.mkdir(exist_ok=True, parents=True)
    print(disk,hashlib.sha256(disk.read_bytes()).hexdigest(),flush=True)
    with V.machine(args.target=='128',disk,args.ntsc) as v:
        main(v,out)
