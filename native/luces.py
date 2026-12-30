"""Choreography in 320 x 128 picture coordinates. Each scene carries its
own eight VIC-II actors and two sets of four 8 x 10 silhouettes in 128 B.
Coordinates are measured on the final two-colour cells, before TV borders.
"""

# Entries are (motion, colour, x, y, phase). Default pivot is the middle
# of the effect, except fire (foot of the wick) and moving paths (start).
GLINT, BIRD, FIRE, WATER, DUST, RAIN, FALL, EMBER, DOVE = range(1, 10)
stars = ("00000010", "0000103810", "001010fe1010", "0000103810")
wings = ("82443810", "00c63810", "0000384482", "0000443810")
flames = ("0000080818183c3c3810", "040808081c1c3c7c3810",
          "0000203010383c3c3810", "00101018381c1e3c3810")
wick = ("00000000000818181010", "00000000101018381810",
        "00000000002030101810", "00000010101818183810")
ripples = ("00000018", "0000007c0008", "000000f70038", "0000001e0060")
dust = ("00000010", "00000018", "00000010", "000000")
rain = ("040408081010", "080810102020", "000404080810", "000008081010")
drops = ("001010", "0010100010", "000010001010", "000010")
flecks = ("00000020", "00000010", "00000010", "00000008")

def star(x, y, phase=0, colour=1):
    return (GLINT, colour, x, y, phase, stars)

def birds(x, y, colour=0):
    # Same corridor, different heights and wing beats. No mid-path wrapping.
    return [(BIRD, colour, x, y, 0, wings), (BIRD, colour, x, y+5, 221, wings)]

def candle(x, y, t=0, large=False):
    return (FIRE, 1, x, y, t, flames if large else wick)

def river(*points):
    return [(WATER, (1,3,15)[i%3], x, y, i*21, ripples) for i,(x,y) in enumerate(points)]

def motes(*points):
    return [(DUST, 7 if i%2 else 1, x, y, i*29, dust) for i,(x,y) in enumerate(points)]

def cascade(*points):
    return [(FALL, 3 if i%2 else 1, x, y, i*17, drops) for i,(x,y) in enumerate(points)]

def sparks(x, y, t):
    return [(EMBER, c, x, y, t+dt, flecks) for c,dt in ((7,0),(10,29))]

# Do not derive positions from other scenes. A foreground portrait can
# completely occlude the sky, even on the same road in the next panel.
scenes = {
    1: [star(237,87), star(96,116,59), *motes((68,61),(79,51),(52,47))],
    2: birds(94,8),
    3: motes((211,66),(232,49),(248,37),(194,73),(258,30)),
    4: [candle(49,71,0,True), candle(274,71,19,True),
        (FIRE,7,49,64,5,flames), (FIRE,7,274,64,33,flames),
        *sparks(49,60,0), *sparks(274,60,13)],
    5: [star(109,13), star(75,86,75), *motes((200,27),(161,23))],
    6: [candle(161,38,7,True), star(138,111,46), star(173,123,112)],
    7: [star(104,111), *river((186,91),(200,105),(178,116),(222,99),
                              (256,92),(285,110),(146,88))],
    8: [star(299,59), star(91,74,65), *motes((173,23),(151,18))],
    9: [candle(14,87), candle(23,82,5), candle(89,72,17), candle(100,62,25),
        candle(110,75,32), candle(167,75,13), candle(176,64,35), candle(187,76,42)],
    10: [candle(30,38,0,True), *motes((63,41),(46,32),(39,57))],
    11: river((184,87),(171,96),(202,103),(181,116),(251,93),(266,121),(228,111)),
    12: birds(113,26),
    13: [star(115,10), star(61,93,62), *motes((168,32),(201,22),(178,28))],
    14: [star(33,20), star(125,95,69), star(254,30,98)],
    15: birds(111,30),
    16: [star(176,12), star(243,78,57), *motes((70,115),(28,104),(108,114))],
    17: [star(255,93), star(88,67,75), *motes((133,50),(93,42))],
    18: [(DOVE,0,105,15,0,wings), (DOVE,0,115,20,237,wings)],
    19: river((143,103),(163,108),(186,105),(210,110),(226,105)),
    20: [(DOVE,0,251,15,0,wings), *river((272,114),(290,121))],
    21: [star(226,66), star(59,98,61), star(129,99,93)],
    22: [star(171,16), *motes((78,51),(100,75),(37,62),(66,92))],
    23: river((139,97),(155,108),(185,121),(212,99),(252,107),(278,113),(294,94)),
    24: [star(74,14), star(261,17,43), star(89,98,91)],
    25: [star(200,25),star(48,103,53),candle(112,55,7),candle(121,48,12),
         candle(130,50,19),candle(284,54,25),candle(294,47,32),candle(303,53,38)],
    26: [star(143,10), star(254,62,64), *motes((208,27),(275,36))],
    27: [star(143,92), star(76,71,56), *motes((189,24),(211,32))],
    28: motes((166,58),(201,53),(135,87),(189,69),(157,89),(216,42)),
    29: [star(159,27), star(176,84,60), star(111,75,89)],
    30: [*cascade((199,54),(203,61),(205,55)), *river((191,88),(195,97),(184,91))],
    31: [star(67,49), star(247,64,69), *motes((134,105),(168,118),(98,123))],
    32: [star(139,72), star(154,78,11), *motes((263,45),(284,31),(238,55))],
    33: [star(236,116), *motes((48,46),(75,37),(88,58),(61,64))],
    34: [star(157,12), star(211,12,58), star(124,62,99), *river((212,112),(260,121),(282,117))],
    35: [star(84,12), *motes((172,60),(194,40),(146,72))],
    36: [star(89,24), *river((250,47),(263,60),(277,40),(289,68))],
    37: [candle(129,100),candle(139,86,13),candle(153,71,21),
         candle(164,84,29),candle(175,100,38),star(196,32,61)],
    38: [(RAIN, 15 if i%3 else 14, x, y, 23*i, rain)
         for i,(x,y) in enumerate(((33,15),(77,31),(114,5),(150,46),(188,11),(225,56),(269,7),(309,44)))],
    39: [star(165,52), *motes((32,61),(222,49),(281,61),(89,59))],
    40: [star(144,17), star(212,18,51), star(276,44,93), *motes((79,41),(39,31))],
}

# Durante un lance la batalla presta sus propios actores a la lámina.
arrow = ("03030404080810103020",)*4
clods = ("000000183c18", "0000183c7e3c", "00001824", "00000008")
overlays = [
    [(RAIN, c, x, y, t, arrow) for c,x,y,t in
     ((15,88,2,0),(1,150,8,90),(12,206,0,171),(15,262,12,40),
      (12,304,4,128),(1,120,22,213),(15,236,30,19),(12,180,16,107))],
    [(DUST, c, x, y, t, clods) for c,x,y,t in
     ((15,20,112,0),(12,66,116,47),(15,112,109,94),(9,150,117,11),
      (12,196,113,58),(15,232,116,105),(9,268,110,22),(12,300,115,69))],
]

def animation(scene):
    return pack(scenes[scene])

def pack(actors):
    assert 1 <= len(actors) <= 8
    shapes = list(dict.fromkeys(a[-1] for a in actors))
    assert len(shapes) <= 2
    packed = bytearray(128)
    for n,(kind,colour,x,y,phase,shape) in enumerate(actors):
        # Hardware sprite origin relative to the picture is (+24,+50).
        sx, sy = x+21, y+(41 if kind==FIRE else 47)
        for col,val in enumerate((sx&255, sx>>8, sy, colour | shapes.index(shape)*16, phase, kind)):
            packed[col*8+n] = val
    for i,shape in enumerate(shapes):
        for j,frame in enumerate(shape):
            b = bytes.fromhex(frame)
            assert len(b) <= 10
            offset = 48 + (4*i+j)*10
            packed[offset:offset+len(b)] = b
    return packed
