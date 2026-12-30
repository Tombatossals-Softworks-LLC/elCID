"""EasyFlash CRT type 32, sparse chip layout. No flash writes."""
import struct
from pathlib import Path
import subprocess

# Bank 0 boots, then the program, then forty pictures. boot.s and vic.s agree.
PROGRAM_BANKS = 7

def chip(bank, address, payload):
    assert len(payload)<=8192 and bank<64
    return struct.pack(">4sIHHHH",b"CHIP",8208,2,bank,address,8192)+payload.ljust(8192,b'\xff')

def create(output):
    subprocess.run(["ca65","-o","boot.o",str(Path(__file__).with_name("boot.s"))],check=True)
    subprocess.run(["ld65","-t","none","-o","boot.bin","boot.o"],check=True)
    start=Path("boot.bin").read_bytes()
    assert len(start)==8192 and start[-4:-2]==b'\x00\xe0'
    hdr=struct.pack(">16sIHHBB6x32s",b"C64 CARTRIDGE   ",64,0x100,32,1,0,b"EL CID CAMPEADOR - LEYENDA")
    prg=Path('game.prg').read_bytes()
    assert prg[:2]==b'\x01\x08' and len(prg)-1<=PROGRAM_BANKS*8192
    marker=b'\x00CID-EF-1'
    assert prg.count(marker)==1
    payload=b'\0'+prg[2:].replace(marker,b'\x01CID-EF-1')
    cart=bytearray(hdr+chip(0,0xa000,start))
    for n in range(PROGRAM_BANKS):
        cart.extend(chip(1+n,0x8000,payload[n*8192:(n+1)*8192]))
    for i in range(1,41):
        cart.extend(chip(PROGRAM_BANKS+i,0x8000,Path(f"r{i:02}.prg").read_bytes()[2:]))
    output.write_bytes(cart)
