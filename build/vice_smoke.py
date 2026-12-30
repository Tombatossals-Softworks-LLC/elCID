#!/usr/bin/env python3
"""Play real disks with VICE and capture its VIC-II frames.

Install VICE >= 3.6 with x64sc, x128 and their ROMs on PATH. No Python
dependencies. With the GTK3 build -console works without a desktop or Xvfb.

    python build/vice_smoke.py --out captures
    python build/vice_smoke.py --target 128 --full --out captures
    python build/vice_smoke.py --native --ntsc --full
    python build/vice_smoke.py --cart --full
    python build/vice_smoke.py --sides --full

Uses a fresh disk copy per run. --full checks every room transition and
honour point on the legendary path, then the ending and replay. Leyenda
follows native/tools/rutas.json and reads the screen to fight its lances.
Screenshots are the emulator's own indexed frame and palette, including any
overlays.
"""
import argparse
import contextlib
import io
import json
from pathlib import Path
import re
import shutil
import socket
import struct
import sys
import subprocess
import tempfile
import time
import zlib

# The reference engine runs its self-test on import.
with contextlib.redirect_stdout(io.StringIO()):
    import cidsim
    import cidspec

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "native"))
from luces import animation
from font import charset, encode
import gesta

PATH = [cmd.strip() for cmd in cidsim.CRITPATH if cmd.strip()]
ROUTES = json.loads((ROOT / "native" / "tools" / "rutas.json").read_text("utf8"))

# States at $03f0.
TITLE, PROMPT, OVER, NO_DISK, CREDITS, LANCE, PAGE = 0xab, 0xac, 0xad, 0xae, 0xaf, 0xb0, 0xb1
FONT = bytes(charset())
GLYPHS = {FONT[8*i:8*i+8]: i for i in range(143, 31, -1)}


def flat(text):
    return b" ".join(encode(text).split())


# What the field looks like -> the order it asks for.
ORDERS = [(flat(see), str(order + 1)) for lance in gesta.LANCES
          for beat in lance["beats"] for see, order, *_ in beat]
SECRETS = [(flat(see), order + "\r") for see, order in ROUTES["ocultas"].items()]


def png_chunk(name, data):
    return (struct.pack(">I", len(data)) + name + data
            + struct.pack(">I", zlib.crc32(name + data)))


class Monitor:
    """VICE binary monitor v2, https://vice-emu.sourceforge.io/vice_13.html."""

    def __init__(self, sock, c128):
        self.sock = sock
        self.c128 = c128
        self.request_id = 0

    def read(self, n):
        packet = bytearray()
        while len(packet) < n:
            part = self.sock.recv(n - len(packet))
            if not part:
                raise EOFError("VICE disconnected")
            packet.extend(part)
        return bytes(packet)

    def send(self, op, data=b""):
        self.request_id += 1
        self.sock.sendall(struct.pack("<BBIIB", 2, 2, len(data), self.request_id, op) + data)
        while True:
            stx, ver, size, kind, error, req = struct.unpack("<BBIBBI", self.read(12))
            if (stx, ver) != (2, 2):
                raise RuntimeError("Invalid VICE binary monitor header")
            data = self.read(size)
            if req != self.request_id:  # unsolicited stop, register and resume events
                continue
            if error or kind != op:
                raise RuntimeError(f"VICE request {op:#04x} failed ({error=}, {kind=})")
            return data

    def keys(self, text):
        self.send(0x72, bytes([len(text)]) + text.upper().encode("ascii"))

    def tick(self, seconds=0.06):
        self.send(0xaa)
        time.sleep(seconds)

    def memory(self, start, size, bank):
        return self.send(1, struct.pack("<BHHBH", 0, start, start + size - 1, 0, bank))[2:]

    def ram(self):
        # BASIC 7.0 temporarily maps bank 1 when handling variables.
        # Explicitly select ram00 on the 128 and ram on the 64.
        bank = 4 if self.c128 else 1
        return self.memory(0, 0x07e8, bank)

    def frame(self):
        data = self.send(0x84, b"\x01\x00")  # VIC-II (not VDC), indexed pixels
        n, w, h, _, _, _, _, bpp = struct.unpack_from("<I6HB", data)
        pixels = data[n + 8:]
        # VICE 3.10 omits the last four bytes of the outer border.
        if bpp != 8 or len(pixels) not in (w * h, w * h - 4):
            raise RuntimeError("Unexpected VICE framebuffer")
        return w, h, pixels

    def calibrate(self):
        # x128 includes borders. x64sc reports a debug area that can be
        # one raster line off. Locate the actual BASIC background at boot.
        w, h, image = self.frame()
        bg = 11 if self.c128 else 6
        y, x = divmod(image.index(bg), w)
        if x + 320 > w or y + 200 > h or image.count(bg) < 50000:
            raise RuntimeError("Failed to locate PAL/NTSC active display")
        self.origin = (x, y)

    def capture(self, directory, name, scene=0):
        self.tick(0.09)  # allow at least one complete raster after the last writes
        w, _, image = self.frame()
        x, y = self.origin
        pixels = [image[row*w+x:row*w+x+320] for row in range(y, y + 200)]
        if len(set(b"".join(pixels))) < 4:
            raise RuntimeError(f"{name}: empty or incomplete VIC-II display")
        if directory:
            colors = self.send(0x91, b"\x01")
            palette = b"".join(colors[i+1:i+4] for i in range(2, len(colors), 4))
            raw = b"".join(b"\x00" + row for row in pixels)
            png = (b"\x89PNG\r\n\x1a\n"
                   + png_chunk(b"IHDR", struct.pack(">2I5B", 320, 200, 8, 3, 0, 0, 0))
                   + png_chunk(b"PLTE", palette)
                   + png_chunk(b"IDAT", zlib.compress(raw, 9)) + png_chunk(b"IEND", b""))
            (directory / f"{name}.png").write_bytes(png)
        if scene:
            # Standard bitmap: one ink/paper pair per 8x8 cell. Compare
            # every displayed pixel with the corresponding source planes.
            vic = (ROOT / "native" / "art" / f"{scene:02}.vic").read_bytes()
            bank = 4 if self.c128 else 1
            bitmap = self.memory(0xe000, 5120, bank)
            matrix = self.memory(0xc000, 640, bank)
            if bitmap + self.memory(0xbc00, 640, bank) != vic:
                raise RuntimeError(f"{name}: bitmap or colours differ from scene {scene}")
            # By night or in memory each ink becomes another one, the same
            # over the whole picture.
            inks = {}
            for here, source in zip(matrix, vic[5120:]):
                for ink, original in ((here >> 4, source >> 4), (here & 15, source & 15)):
                    if inks.setdefault(original, ink) != ink:
                        raise RuntimeError(f"{name}: unevenly painted scene {scene}")
            # Each slot in RAM 1 must also restore the matching choreography.
            script = animation(scene)
            if self.memory(0xbe80, 128, bank) != script:
                raise RuntimeError(f"{name}: stale sprite script for scene {scene}")
            sprites = self.memory(0xc400, 512, bank)
            for i in range(8):
                rows = script[48+10*i:58+10*i]
                shape = b"".join(bytes((row, 0, 0)) for row in rows).ljust(64, b"\0")
                if sprites[64*i:64*i+64] != shape:
                    raise RuntimeError(f"{name}: sprite {i} not loaded correctly")
            expected = bytearray()
            for y in range(128):
                for cell in range((y // 8)*40, (y // 8)*40 + 40):
                    pair = matrix[cell]
                    bits = vic[8*cell + y % 8]
                    for bit in range(7, -1, -1):
                        expected.append(pair >> 4 if bits & (1 << bit) else pair & 15)
            actual = b"".join(pixels[:128])
            if actual != expected:
                diff = [i for i, p in enumerate(actual) if p != expected[i]]
                # Sprites are composited by the VIC, never written in the
                # bitmap. Require an exact RAM match even on animated frames.
                # D015 can already be off when VICE returns the last
                # completed frame. Check the eight hardware slots at $c400.
                pointers = self.memory(0xc3f8, 8, bank)
                if not any(16 <= n < 24 for n in pointers) or len(diff) > 100:
                    y, x = divmod(diff[0], 320)
                    raise RuntimeError(f"{name}: {len(diff)} pixels differ from scene {scene}, "
                                       f"first at ({x},{y})")
            return bytes(expected)
        return b"".join(pixels[:80])

    def swap(self):
        # The binary protocol has no disk attach command. VICE's text
        # monitor accepts it while the machine resumes from a binary pause.
        self.tick()
        self.side ^= 1
        with socket.create_connection(self.console, timeout=5) as sock:
            sock.sendall(f'attach "{self.disks[self.side].as_posix()}" 8\n'.encode())
            reply = b""
            while reply.count(b"(C:$") < 2:
                chunk = sock.recv(1024)
                if not chunk:
                    raise EOFError("Drive monitor disconnected")
                reply += chunk
            if b"error" in reply.lower():
                raise RuntimeError(reply)
            sock.sendall(b"x\n")
        time.sleep(0.1)
        print(f"Side {'AB'[self.side]} in drive 8", flush=True)

    def wait(self, label, check, timeout=60):
        deadline = time.monotonic() + timeout
        while True:
            self.tick()
            ram = self.ram()
            screen = "".join(chr(c+64) if 1 <= c <= 26 else chr(c) if 32 <= c < 64
                             else " " for c in (b & 0x7f for b in ram[1024:]))
            a = 59 if self.c128 else 57
            line = int.from_bytes(ram[a:a+2], "little")
            fatal = re.search(r"\?[A-Z /]+ ERROR", screen)
            if fatal or time.monotonic() > deadline:
                rows = "\n".join(screen[i:i+40].rstrip() for i in range(0, 1000, 40))
                raise RuntimeError(f"{label}: {'BASIC error' if fatal else 'timeout'}, "
                                   f"line {line}, $03f0={ram[0x3f0:0x3f6].hex()}\n{rows}")
            if check(screen, line, ram):
                return screen, ram


@contextlib.contextmanager
def machine(c128, disk, ntsc, cart=False, sides=False):
    with socket.socket() as binary, socket.socket() as console:
        binary.bind(("127.0.0.1", 0))
        console.bind(("127.0.0.1", 0))
        host, port = binary.getsockname()
        text_port = console.getsockname()[1]
    with tempfile.TemporaryDirectory(prefix="cid-vice-") as tmp:
        copy = Path(shutil.copyfile(disk, Path(tmp) / disk.name))
        drive = "1581" if disk.suffix == ".d81" else "1571" if c128 else "1541"
        args = ["x128" if c128 else "x64sc", "-default", "-console", "+sound",
                "-ntsc" if ntsc else "-pal", "-warp", "-drive8type", drive,
                "-binarymonitor", "-binarymonitoraddress", f"ip4://{host}:{port}", "-8", str(copy)]
        if cart:
            # EasyFlash writeback on a clean shutdown can rewrite a CRT
            # even when the game never programs the flash chips.
            crt = shutil.copyfile(ROOT / "leyenda64.crt", Path(tmp) / "leyenda64.crt")
            args.extend(["+easyflashcrtwrite", "-cartcrt", str(crt)])
        if sides:
            side_b = disk.with_name(disk.name.replace("-a.", "-b."))
            side_b = Path(shutil.copyfile(side_b, Path(tmp) / side_b.name))
            args.extend(["-remotemonitor", "-remotemonitoraddress", f"ip4://{host}:{text_port}"])
        with tempfile.TemporaryFile() as log:
            p = subprocess.Popen(args, stdout=log, stderr=log,
                                 creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            try:
                deadline = time.monotonic() + 50
                while True:
                    try:
                        sock = socket.create_connection((host, port), timeout=5)
                        break
                    except OSError:
                        if p.poll() is not None or time.monotonic() > deadline:
                            log.seek(0)
                            raise RuntimeError(log.read().decode(errors="replace")[-3000:])
                        time.sleep(0.1)
                with sock:
                    sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                    monitor = Monitor(sock, c128)
                    monitor.cart, monitor.sides, monitor.side = cart, sides, 0
                    if sides:
                        monitor.console = (host, text_port)
                        monitor.disks = copy, side_b
                    yield monitor
            finally:
                if p.poll() is None:
                    p.terminate()
                try:
                    p.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    p.kill()
                    p.wait()


def boot(v):
    if v.cart:
        return
    banner = "BASIC V7.0" if v.c128 else "COMMODORE 64 BASIC"
    v.wait("boot", lambda s, l, r: banner in s and "READY." in s)
    v.tick(0.15)
    v.calibrate()
    v.keys('DLOAD"ELCID"\r' if v.c128 else 'LOAD"ELCID",8\r')
    v.wait("disk load", lambda s, l, r: "LOADING" in s and s.count("READY.") >= 2)
    if v.c128:
        v.irq_stub = v.memory(0xff17, 0x1c, 4)
    v.keys("RUN\r")


class Classic:
    def __init__(self, v, out):
        self.v, self.out = v, out

    @staticmethod
    def prompt(s, line, ram):
        return (line in (396, 397, 398, 402) and s[920:958].strip() == ">"
                and "HONRA" in s and "SALIDAS" in s)

    def card(self, name):
        if self.v.c128:
            self.v.wait(name, lambda s, l, r: l in (70, 80, 90))
            self.v.capture(self.out, name)
            self.v.keys(" ")

    def title(self):
        self.v.wait("title", lambda s, l, r: "PULSA UNA TECLA, CAMPEADOR" in s)

    def start(self):
        self.card("cover")
        self.title()
        self.v.capture(self.out, "title")
        self.v.keys(" ")
        screen, _ = self.v.wait("first room", self.prompt)
        if "VIVAR" not in screen:
            raise RuntimeError("Expected Vivar")

    def command(self, cmd, last=False):
        self.v.keys(cmd)
        self.v.wait(cmd + " echo", lambda s, l, r: cmd.upper() in s[920:960])
        self.v.keys("\r")
        if last:
            return self.v.wait(cmd, lambda s, l, r: l == 54 and "PULSA UNA TECLA" in s)[0]
        return self.v.wait(cmd, self.prompt)[0]

    def check(self, screen, room, score):
        name = cidspec.RM[room-1]["name"].upper()
        if name not in screen or f"HONRA {score}/7" not in screen or "AYUDA" not in screen[960:]:
            raise RuntimeError(f"Expected {name} ({score}/7), got:\n{screen[400:]}")

    def room(self, room):
        return self.v.capture(self.out, f"room{room:02}")

    def variables(self):
        """Inspect IL% and FL% directly. Arrays use bank 1 on a 128."""
        start, end = struct.unpack_from("<HH", self.v.ram(), 0x31 if self.v.c128 else 0x2f)
        bank = 5 if self.v.c128 else 1
        arrays = self.v.memory(start, end-start, bank)
        values = {}
        while arrays:
            size = struct.unpack_from("<H", arrays, 2)[0]
            if not 7 <= size <= len(arrays):
                raise RuntimeError("Corrupt BASIC array table")
            if arrays[:2] in (b"\xc9\xcc", b"\xc6\xcc"):  # IL%, FL%
                count = struct.unpack_from(">H", arrays, 5)[0]
                values[arrays[:2]] = struct.unpack_from(f">{count}h", arrays, 7)
            arrays = arrays[size:]
        return values[b"\xc9\xcc"], values[b"\xc6\xcc"]

    def save(self):
        items, flags = self.variables()
        if "PARTIDA GRABADA" not in self.command("graba"):
            raise RuntimeError("GRABA failed")
        self.check(self.command("este"), 5, 0)
        self.command("mira antolinez")
        self.command("deja manto")
        changed_items, changed_flags = self.variables()
        if changed_items == items or changed_flags == flags:
            raise RuntimeError("Expected both inventory and flags to change")
        restored = self.command("recupera")
        self.check(restored, 4, 0)
        if "PARTIDA RECUPERADA" not in restored or self.variables() != (items, flags):
            raise RuntimeError("RECUPERA did not restore all items and flags")

    def finish(self):
        self.v.keys(" ")
        self.v.wait("legendary ending", lambda s, l, r: l == 59 and "LEYENDA DEL CAMPEADOR" in s)
        self.v.capture(self.out, "legend")
        self.v.keys(" ")
        self.card("legend-card")
        self.title()


class Native:
    """The native engine publishes its input state at $03f0..$03f5."""
    def __init__(self, v, out, secrets=True):
        self.v, self.out = v, out
        self.bank = 4 if v.c128 else 1
        self.orders = (SECRETS if secrets else []) + ORDERS
        self.extras, self.beats = set(), 0

    def order(self):
        """Read the message through the font and answer it."""
        self.beats += 1
        self.v.capture(self.out, f"lance{self.beats:02}")
        cells = self.v.memory(0xe000 + 320 * 17, 320 * 5, self.bank)
        text = bytes(GLYPHS.get(cells[i:i+8], 32) for i in range(0, len(cells), 8))
        text = b" ".join(text.split())
        for see, order in self.orders:
            if text.startswith(see):
                return order
        raise RuntimeError(f"Unknown lance on screen: {text}")

    def state(self, label, target, previous=None):
        """Turn pages, fight and change disks until the game gets there."""
        swaps = 0
        while True:
            _, ram = self.v.wait(label, lambda s, l, r: r[0x3f4] != previous
                                 and r[0x3f0] in (target, NO_DISK, LANCE, PAGE))
            scene = ram[0x3f5]
            if 34 <= scene <= 37 and scene not in self.extras and ram[0x3f0] != NO_DISK:
                self.v.capture(self.out, f"scene{scene}", scene)
                self.extras.add(scene)
            if ram[0x3f0] == target:
                break
            if ram[0x3f0] == NO_DISK:
                if not self.v.sides or swaps:
                    raise RuntimeError(f"{label}: unexpected missing art prompt")
                self.v.capture(self.out, "swap")
                self.v.swap()
                self.v.keys("\r")
                self.v.wait(label, lambda s, l, r: r[0x3f0] != NO_DISK)
                swaps += 1
                continue
            swaps, previous = 0, ram[0x3f4]
            self.v.keys("\r" if ram[0x3f0] == PAGE else self.order())
        # $ff17 doubles as RAM IRQ entry and the last bitmap row.
        # A write here causes intermittent hangs on disk access.
        if self.v.c128 and self.v.memory(0xff17, 0x1c, 4) != self.v.irq_stub:
            raise RuntimeError(f"{label}: C128 IRQ entry overwritten")
        if not 1 <= ram[0x3f5] <= 40:
            raise RuntimeError(f"{label}: scene load failed")
        self.seq, self.picture = ram[0x3f4:0x3f6]
        return ram[0x3f1:0x3f4]

    def start(self):
        self.state("title", TITLE)
        if self.v.cart:
            # CRT cold-starts before BASIC. Use the VIC debug frame's
            # reported origin, corrected for x64sc's PAL raster offset.
            data = self.v.send(0x84, b"\x01\x00")
            _, _, h, x, y = struct.unpack_from("<I4H", data)
            self.v.origin = x, (50 if h == 312 and y == 51 else y)
        self.v.capture(self.out, "title", 33)
        self.v.keys("C")
        self.state("title credits", CREDITS)
        self.v.capture(self.out, "credits", 33)
        self.v.keys("\r")
        self.state("return from credits", TITLE)
        self.v.keys("\r")
        self.check(self.state("first room", PROMPT), 1, 0)
        self.check(self.command("musica"), 1, 0)
        self.v.keys("creditos\r")
        self.check(self.state("in-game credits", CREDITS, self.seq), 1, 0)
        self.v.capture(self.out, "ingame-credits", 1)
        self.v.keys("\r")
        self.check(self.state("leave credits", PROMPT), 1, 0)
        self.check(self.command("musica"), 1, 0)
        self.check(self.command("mira"), 1, 0)

    def command(self, cmd, last=False):
        self.v.keys(cmd + "\r")
        return self.state(cmd, OVER if last else PROMPT, self.seq)

    def room(self, room):
        expected = self.v.capture(self.out, f"room{room:02}", room)
        if room in (2, 4):
            self.burgos(room, expected)
        return expected

    def burgos(self, room, expected):
        # Independent of the script. Bounds are measured on the two original
        # illustrations. Check the composited output, including the x>255 torch.
        left, top = self.v.origin
        seen = [set(), set()]
        for _ in range(30):
            self.v.tick(0.025)
            w, _, pic = self.v.frame()
            raw = b"".join(pic[y*w+left:y*w+left+320] for y in range(top, top+128))
            delta = [i for i,p in enumerate(raw) if p != expected[i]]
            if room == 2:
                if any(not (91 <= i%320 <= 154 and 5 <= i//320 <= 19) for i in delta):
                    raise RuntimeError("Bird outside the sky on the Burgos road")
                if delta:
                    seen[0].add(tuple(delta))
            else:
                for i in delta:
                    if not (50 <= i//320 <= 71 and min(abs(i%320-x) for x in (49,274)) <= 3):
                        raise RuntimeError("Burgos flame outside its bracket")
                for j,x in enumerate((49,274)):
                    flame = tuple(i for i in delta if i//320 >= 62 and abs(i%320-x)<=3)
                    if not flame:
                        raise RuntimeError(f"Unlit torch at {x}")
                    seen[j].add(flame)
        if len(seen[0]) < 2 or (room == 4 and len(seen[1]) < 2):
            raise RuntimeError(f"Missing motion in room {room}")

    def retry(self):
        state = self.command("fuerza puerta", True)
        if tuple(state) != (4, 0, 1):
            raise RuntimeError("Expected defeat at the gates of Burgos")
        self.v.capture(self.out, "defeat", 38)
        self.v.keys("R")
        self.check(self.state("retry", PROMPT), 4, 0)
        self.room(4)

    def check(self, state, room, score):
        if tuple(state[:2]) != (room, score):
            raise RuntimeError(f"Expected room {room} ({score}/12), got {state[0]} ({state[1]}/12)")

    def inventory(self):
        self.command("i")
        # The inventory occupies rows 17-21 of the bitmap.
        return self.v.memory(0xe000 + 320 * 17, 320 * 5, self.bank)

    def save(self):
        items = self.inventory()
        self.check(self.command("graba"), 4, 0)
        self.command("deja manto")
        if items == self.inventory():
            raise RuntimeError("Expected inventory to change")
        self.check(self.command("este"), 5, 0)
        self.check(self.command("sur"), 7, 0)
        self.check(self.command("cava"), 7, 1)
        self.check(self.command("recupera"), 4, 0)
        if items != self.inventory():
            raise RuntimeError("RECUPERA did not restore inventory")

    def follow(self, name, arrive=lambda room: None):
        """Play a route. "este=2" goes east and must arrive at room 2."""
        room, score = 1, 0
        for i, step in enumerate(ROUTES[name], 1):
            cmd, _, to = step.partition("=")
            now, points, _ = self.command(cmd, i == len(ROUTES[name]))
            if to and now != int(to) or points < score:
                raise RuntimeError(f"{step}: in room {now} with {points} deeds")
            if now != room:
                print(f"{i:3} {cidspec.RM[now-1]['name']} ({points}/12)", flush=True)
                arrive(now)
            room, score = now, points
        if self.v.ram()[0x3f3] != 2:
            raise RuntimeError("Expected victory")
        return score

    def home(self):
        """The epilogue, page by page, and the title again."""
        self.v.keys("\r")
        self.state("replay", TITLE)


class Enough(Exception):
    pass


def play_native(v, out, args):
    ui = Native(v, out)
    ui.start()
    seen = {1: ui.room(1)}

    def arrive(room):
        if room in seen:
            return
        seen[room] = ui.room(room)
        if room == 4:
            if not args.skip_save:
                ui.save()
                print("GRABA / RECUPERA OK", flush=True)
            if not args.full:
                raise Enough
            ui.retry()

    try:
        score = ui.follow("doce", arrive)
    except Enough:
        return
    if score != 12 or len(seen) != 32 or ui.extras != {34, 35, 36, 37}:
        raise RuntimeError(f"Incomplete: {score}/12, rooms {sorted(seen)}, scenes {ui.extras}")
    if len(set(seen.values())) != len(seen):
        raise RuntimeError("Duplicate or stale artwork on screen")
    v.capture(out, "legend", 40)
    ui.home()
    print(f"{len(ROUTES['doce'])} commands, 12/12, epilogue and replay OK", flush=True)


def play(v, out, args):
    boot(v)
    if args.native:
        return play_native(v, out, args)
    ui = Classic(v, out)
    ui.start()
    seen = {1: ui.room(1)}
    game = cidsim.Game()
    for i, cmd in enumerate(PATH, 1):
        game.do(cmd)
        state = ui.command(cmd, bool(game.over))
        score = len(game.flags & {22, 24, 26, 27, 28, 29, 30})
        ui.check(state, game.rm, score)
        if game.rm not in seen:
            seen[game.rm] = ui.room(game.rm)
            print(f"{i:3} {cidspec.RM[game.rm-1]['name']} ({score}/7)", flush=True)
            if game.rm == 4:
                if not args.skip_save:
                    ui.save()
                    print("GRABA / RECUPERA OK", flush=True)
                if not args.full:
                    break
    if len(set(seen.values())) != len(seen):
        raise RuntimeError("Duplicate or stale artwork on screen")
    if args.full:
        if score != 7 or len(seen) != 32:
            raise RuntimeError("Incomplete legendary path")
        ui.finish()
        print(f"{len(PATH)} commands, 7/7, legendary ending and replay OK", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", choices=("64", "128", "both"), default="both")
    parser.add_argument("--out", type=Path, help="Optional screenshot directory")
    parser.add_argument("--ntsc", action="store_true", help="Use NTSC instead of PAL")
    formats = parser.add_mutually_exclusive_group()
    formats.add_argument("--native", action="store_true", help="Play the native D81 editions")
    formats.add_argument("--cart", action="store_true", help="Start C64 EasyFlash with a save disk")
    formats.add_argument("--sides", action="store_true", help="Test native A/B D64s, swapping on request")
    parser.add_argument("--full", action="store_true", help="Play to the legendary ending")
    parser.add_argument("--skip-save", action="store_true", help="Skip save/load roundtrip")
    args = parser.parse_args()
    args.native = args.native or args.sides or args.cart
    if args.cart:
        if args.target == "128":
            parser.error("EasyFlash requires a C64")
        args.target = "64"
    for target in ("64", "128") if args.target == "both" else (args.target,):
        c128 = target == "128"
        # A copy of the classic disk serves as a writable save disk for
        # the CRT. It has none of the Leyenda art files.
        disk = ROOT / ("elcid128.d64" if c128 else "elcid.d64")
        if args.native and not args.cart:
            disk = ROOT / (f"leyenda{target}-a.d64" if args.sides else f"leyenda{target}.d81")
        label = f"{'crt' if args.cart else disk.stem}-{'ntsc' if args.ntsc else 'pal'}"
        out = args.out / label if args.out else None
        if out:
            out.mkdir(parents=True, exist_ok=True)
        print(label, "leyenda64.crt" if args.cart else disk.name, flush=True)
        with machine(c128, disk, args.ntsc, args.cart, args.sides) as v:
            play(v, out, args)
        print(label, "OK", flush=True)


if __name__ == "__main__":
    main()
