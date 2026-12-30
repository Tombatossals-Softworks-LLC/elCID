"""D64 and D81 images without VICE. Same sectors as c1541, byte for byte.

Follows the allocation order of the 1541 and 1581 DOS. A file starts on the
free track closest to the directory, each next sector is INTERLEAVE further,
and the search only leaves a track when it is full. Past the last track it
goes on from sector 0 on the other side of the directory. As in the real
drive, the unused tail of the last sector keeps what the buffer held before.
"""

class Disk:
    def __init__(self, kind, name, ident):
        self.kind = kind
        self.d81 = kind == "d81"
        self.tracks = 80 if self.d81 else 35
        self.home = 40 if self.d81 else 18
        self.step = 1 if self.d81 else 10
        self.free = {t: set(range(self.sectors(t))) for t in range(1, self.tracks + 1)}
        self.data = bytearray(256 * sum(map(self.sectors, self.free)))
        self.name, self.ident = petscii(name), petscii(ident)
        self.entries = []
        for s in range(4 if self.d81 else 2):
            self.free[self.home].discard(s)

    def sectors(self, t):
        return 40 if self.d81 else 21 if t < 18 else 19 if t < 25 else 18 if t < 31 else 17

    def put(self, t, s, block):
        assert len(block) == 256
        at = 256 * (sum(map(self.sectors, range(1, t))) + s)
        self.data[at:at+256] = block

    def first(self):
        for distance in range(1, self.tracks):
            for t in (self.home - distance, self.home + distance):
                if self.free.get(t):
                    return self.take(t, min(self.free[t]))
        raise ValueError("Disk full")

    def following(self, t, s):
        way = -1 if t < self.home else 1
        near = range(t, 0 if way < 0 else self.tracks + 1, way)
        far = range(self.home - way, self.tracks + 1 if way < 0 else 0, -way)
        rest = range(self.home + way, t, way)
        track = next((x for x in (*near, *far, *rest) if self.free[x]), None)
        if track is None:
            raise ValueError("Disk full")
        if (track < self.home) != (t < self.home):
            s = 0
        # The wrap uses the length of the track the head has moved to.
        # DOS 2.6 also steps one sector back.
        limit = self.sectors(track)
        s += self.step
        if s >= limit:
            s -= limit
            if s and not self.d81:
                s -= 1
        while s not in self.free[track]:
            s = (s + 1) % limit
        return self.take(track, s)

    def take(self, t, s):
        self.free[t].discard(s)
        return t, s

    def write(self, name, payload):
        assert payload and len(self.entries) < (296 if self.d81 else 144)
        chunks = [payload[i:i+254] for i in range(0, len(payload), 254)]
        start = here = self.first()
        buffer = bytearray(256)
        for i, chunk in enumerate(chunks):
            if i + 1 < len(chunks):
                link = self.following(*here)
                buffer[:2] = bytes(link)
            else:
                buffer[:2] = bytes((0, len(chunk) + 1))
            buffer[2:2+len(chunk)] = chunk
            self.put(*here, bytes(buffer))
            if i + 1 < len(chunks):
                here = link
        self.entries.append((petscii(name), start, len(chunks)))

    def directory(self):
        s = 3 if self.d81 else 1
        blocks = [self.entries[i:i+8] for i in range(0, len(self.entries), 8)] or [[]]
        slots = [s]
        for _ in blocks[1:]:
            s += 1 if self.d81 else 3
            self.free[self.home].discard(s)
            slots.append(s)
        for i, group in enumerate(blocks):
            page = bytearray(256)
            for n, (name, start, size) in enumerate(group):
                entry = 32 * n
                page[entry+2] = 0x82
                page[entry+3:entry+5] = bytes(start)
                page[entry+5:entry+21] = name.ljust(16, b"\xa0")
                page[entry+30:entry+32] = size.to_bytes(2, "little")
            page[:2] = bytes((self.home, slots[i+1])) if i + 1 < len(blocks) else b"\0\xff"
            self.put(self.home, slots[i], bytes(page))

    def bitmap(self, t):
        bits = sum(1 << s for s in self.free[t])
        width = 5 if self.d81 else 3
        return bytes((len(self.free[t]),)) + bits.to_bytes(width, "little")

    def blocks_free(self):
        return sum(len(f) for t, f in self.free.items() if t != self.home)

    def image(self):
        self.directory()
        label = self.name.ljust(16, b"\xa0")
        page = bytearray(256)
        if self.d81:
            page[:4] = b"\x28\x03\x44\x00"
            page[4:29] = label + b"\xa0\xa0" + self.ident.ljust(2, b"\xa0") + b"\xa03D\xa0\xa0"
            self.put(40, 0, bytes(page))
            for side in (0, 1):
                page = bytearray(256)
                page[:8] = (b"\x28\x02" if not side else b"\x00\xff") + b"D\xbb" + self.ident + b"\xc0\0"
                for n in range(40):
                    page[16+6*n:22+6*n] = self.bitmap(40*side + n + 1)
                self.put(40, 1 + side, bytes(page))
        else:
            page[:4] = b"\x12\x01\x41\x00"
            for t in self.free:
                page[4*t:4*t+4] = self.bitmap(t)
            page[0x90:0xab] = label + b"\xa0\xa0" + self.ident.ljust(2, b"\xa0") + b"\xa02A" + b"\xa0"*4
            self.put(18, 0, bytes(page))
        return bytes(self.data)

def petscii(text):
    """c1541 receives lower case names. They become unshifted letters."""
    return bytes(ord(c) - 32 if "a" <= c <= "z" else ord(c) + 128 if "A" <= c <= "Z" else ord(c)
                 for c in text)

def create(kind, name, ident, files):
    disk = Disk(kind, name, ident)
    for label, payload in files:
        disk.write(label, payload)
    image = disk.image()
    return image, disk.blocks_free()
