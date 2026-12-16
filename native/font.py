"""Cancillería, matriz original de 7 x 8. Bit 7 a la izquierda."""
ACCENTS = "áéíóúüñÁÉÍÓÚÜÑ¡¿"
# Each pair is one scan line. The eighth line doubles as the descender.
PATTERNS = """
A 386cc6c6fec6c6
B fc66667c6666fc
C 3e62c0c0c0623c
D f86c6666666cf8
E fe6268786862fe
F fe6268786860f0
G 3e62c0ceC6663c
H c6c6c6fec6c6c6
I 78303030303078
J 3e0c0c0c0ccc78
K e6666c786c66e6
L f06060606266fe
M c6eefed6c6c6c6
N c6e6f6decec6c6
O 386cc6c6c66c38
P fc66667c6060f0
Q 386cc6c6d66c3a
R fc66667c6c66e6
S 7ec2c07c0686fc
T fcB43030303078
U c6c6c6c6c6c67c
V c6c6c66c6c3838
W c6c6c6d6feeec6
X c66c3838386cc6
Y c6c66c38303078
Z fec68c183062fe
a 0000780c7ccc76
b e0607c666666dc
c 00007cc6c0c67c
d 1c0c7ccccccc76
e 00007cc6fec07c
f 386c60f06060f0
g 000076cccc7c0cf8
h e0607c666666e6
i 30007030303078
j 0c001c0c0c0ccc78
k e060666c786ce6
l 70303030303078
m 0000ecfed6d6c6
n 0000dc66666666
o 00007cc6c6c67c
p 0000dc66667c60f0
q 000076cccc7c0c1e
r 0000dc766060f0
s 00007ec07c06fc
t 2060f860606c38
u 0000cccccccc76
v 0000c6c66c3838
w 0000c6d6d6fe6c
x 0000c66c386cc6
y 0000c6c66c383060
z 0000fc983064fc
0 7cc6ced6e6c67c
1 30703030303078
2 7cc6061c3066fe
3 7cc6063c06c67c
4 0c1c3c6cccfe0c
5 fec0fc0606c67c
6 3c60c0fcc6c67c
7 fec60c18303030
8 7cc6c67cc6c67c
9 7cc6c67e060c78
! 30303030300030
? 7cc6061c300030
¡ 30003030303030
¿ 30003070c0c67c
. 00000000003030
, 0000000000303060
: 00003030003030
; 0000303000303060
- 000000fc
+ 000030fc3030
/ 02060c183060c0
' 303060
" 6c6c48
( 18306060603018
) 60301818183060
[ 78606060606078
] 78181818181878
< 0c18306030180c
> 6030180c183060
* 001054385410
= 0000fc00fc
_ 000000000000fe
# 6c6cfe6cfe6c6c
% 00c6cc183066c6
& 386c6876dccc76
@ 7cc6dededec07c
| 1818181818181818
$ 107cd07816fc10
^ 10387c
~ 007cc6
"""
def encode(s):
    return bytes(128 + ACCENTS.index(c) if ord(c) > 127 else ord(c) for c in s)

# Uncial capitals. Read across a row to see the five letterforms.
DISPLAY = """
0000 0000 0000 0000 0000
07fc 3e78 07f6 1ef8 7fe0
1ffe 7ff0 1ffe 0ff0 3ff8
3c0e 83c0 3c1e 03c0 1e3c
7836 03c0 780e 03c0 1e1e
7802 03c0 7006 03c0 1e0e
f010 03c0 f002 03c0 1e0f
fff0 03c0 f000 07e0 1e0f
fff0 03c0 f000 07e0 1e0f
f010 03c0 f002 03c0 1e0f
7802 03c0 7006 03c0 1e0e
7836 03c2 780e 03c0 1e1e
3c0e 07c6 3c1e 03c0 1e3c
1ffe 1ffe 1ffe 0ff0 3ff8
07fc 7fbc 07f6 1ef8 7fe0
0000 0000 0000 0000 0000
"""

def capitals():
    rows = [bytes.fromhex(line) for line in DISPLAY.strip().splitlines()]
    assert len(rows) == 16 and all(len(row)==10 for row in rows)
    return bytes(row[col] for band in (rows[:8],rows[8:]) for col in range(10) for row in band)

def charset():
    patterns = {ch: bytes.fromhex(seq).ljust(8, b'\0') for ch,seq in
                (l.split() for l in PATTERNS.splitlines() if l.strip())}
    for a, base in zip(ACCENTS,"aeiouunAEIOUUN"):
        mark = bytes.fromhex("6c00" if a in "üÜ" else "74b8" if a in "ñÑ" else "1830")
        plain = patterns[base]
        patterns[a] = (mark+plain[2:] if base.islower() else mark[1:]+plain[:7])
    out = bytearray(144*8)
    for ch, seq in patterns.items():
        code = encode(ch)[0]
        assert len(seq)==8
        out[code*8:code*8+8] = seq
    # Reuse the nonprinting codes for illuminated initials and borders.
    # The castle on the banners is a single 24 x 24 design, nine cells.
    ornaments = [
        '18bdff7e7e423c18', '103854fe54381000', '000000ff00000000',
        '0001037f03010000', '0080c0fec0800000', '102844ba44281000',
        '183c7edb183c1800', '183c667e663c1800',
    ]
    for i,pattern in enumerate(ornaments,1):
        out[8*i:8*i+8] = bytes.fromhex(pattern)
    castle = (
        'ffffff','800001','805501','807f01','805d01','805d01','807f01','957fa9',
        '9ffff9','8f7ef1','8d7eb1','8d7eb1','8ffff1','8ffff1','87ffe1','87c3e1',
        '87c3e1','87c3e1','8fc3f1','800001','810081','804201','801801','800001')
    for row,bits in enumerate(castle):
        for col,pixel in enumerate(bytes.fromhex(bits)):
            out[8*(16+row//8*3+col)+row%8] = pixel
    return out
