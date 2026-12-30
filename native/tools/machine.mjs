// A small C64 / C128 test bench for Leyenda. No Commodore ROMs needed.
//
// It runs the real program: every 6502 instruction, the VIC-II raster, the
// 128's MMU and the EasyFlash banks. The handful of KERNAL calls the game
// makes are answered here, with a virtual disk behind LOAD and OPEN.
//
// It is stricter than the hardware. Reading a ROM by mistake, writing outside
// the game's own memory or running into the C stack's floor is an error.
import {deflateSync} from "node:zlib";

const PALETTE = ["000000","ffffff","68372b","70a4b2","6f3d86","588d43","352879","b8c76f",
  "6f4f25","433900","9a6759","444444","6c6c6c","9ad284","6c5eb5","959595"]
  .map(c => [0,2,4].map(i => parseInt(c.slice(i,i+2),16)));

// Exact base cycles for the documented opcodes. Page crossings and taken
// branches are added on the fly.
const T = new Uint8Array(256);
for (const [n, codes] of Object.entries({
  2:"09 0a 18 29 2a 38 49 4a 58 69 6a 78 88 8a 98 9a a0 a2 a8 a9 aa b8 ba c0 c8 c9 ca d8 e0 e8 e9 ea f8 10 30 50 70 90 b0 d0 f0",
  3:"05 08 24 25 45 48 65 84 85 86 a4 a5 a6 c4 c5 e4 e5 4c",
  4:"0d 15 28 2c 2d 35 4d 55 68 6d 75 8c 8d 8e 94 95 96 ac ad ae b4 b5 b6 cc cd d5 ec ed f5 19 1d 39 3d 59 5d 79 7d b9 bd bc be d9 dd f9 fd",
  5:"06 26 46 66 6c c6 e6 99 9d 11 31 51 71 b1 d1 f1",
  6:"0e 16 20 2e 36 40 4e 56 60 6e 76 91 ce d6 ee f6 01 21 41 61 81 a1 c1 e1",
  7:"00 1e 3e 5e 7e de fe"})) for (const c of codes.split(" ")) T[parseInt(c,16)] = +n;

export class Machine {
  /** kind: "64", "128" or "crt". files: Map of upper case name -> Uint8Array with load address. */
  constructor(kind, {prg, crt, files = new Map(), ntsc = false, segments} = {}) {
    this.kind = kind;
    this.c128 = kind === "128";
    this.ram = [new Uint8Array(65536), this.c128 ? new Uint8Array(65536) : null];
    this.m = this.ram[0];
    this.io = new Uint8Array(4096);
    this.files = files;
    this.keys = [];
    this.lines = ntsc ? 263 : 312;
    this.width = ntsc ? 65 : 63;
    this.cycles = 0; this.lineEnd = this.width; this.line = 0; this.nextIrq = 16000;
    this.a = this.x = this.y = 0; this.s = 0xff;
    this.n = this.v = this.d = this.z = this.c = 0; this.i = 1;
    this.port = 0x37; this.mmu = 0; this.ef = [0,0]; this.st = 0;
    this.open = new Map(); this.input = 0; this.output = 3;
    this.minS = 0xff; this.problems = new Map(); this.sidWrites = 0; this.fx = [];
    this.loads = []; this.frames = 0; this.trace = null; this.hook = null;
    this.failDisk = false;
    // Common RAM routines the 128 KERNAL leaves at $02a2 and $02af.
    if (this.c128) {
      this.m.set([0xad,0,0xff,0x8e,0,0xff,0xaa,0xb1,0xff,0x8e,0,0xff,0x60], 0x2a2);
      this.m.set([0x48,0xad,0,0xff,0x8e,0,0xff,0xaa,0x68,0x91,0xff,0x8e,0,0xff,0x60], 0x2af);
    }
    this.guard = null;
    if (crt) {
      this.cart = Array.from({length:64}, () => ({}));
      for (let o = 0x40; o < crt.length;) {
        const v = new DataView(crt.buffer, crt.byteOffset + o);
        const bank = v.getUint16(10), at = v.getUint16(12), size = v.getUint16(14);
        this.cart[bank][at] = crt.subarray(o+16, o+16+size);
        o += v.getUint32(4);
      }
      this.pc = this.read(0xfffc) | this.read(0xfffd) << 8;
    } else {
      const at = prg[0] | prg[1] << 8;
      this.m.set(prg.subarray(2), at);
      if (this.c128) this.io[0xd505-0xd000] = 0xb9;
      // SYS address from the one-line BASIC loader.
      let p = at + 4; while (this.m[p] !== 0x9e) p++;
      this.pc = parseInt(String.fromCharCode(...this.m.subarray(p+1, p+7)));
      this.push(0xff); this.push(0xff);
    }
    if (segments) this.protect(segments);
  }

  /** Only the memory the game owns may be written. segments: name -> [start, end]. */
  protect(segments) {
    const ok = this.guard = new Uint8Array(65536), allow = (from, to) => ok.fill(1, from, to);
    const [low, high] = this.stack = this.c128 ? [0xa400, 0xa800] : [0xba00, 0xbc00];
    this.floor = Math.max(segments.get("BSS")[1], segments.get("ONCE")[1]) + 1;
    allow(0, 0x200);
    allow(0x3f0, 0x780);            // Test protocol, vault.s and saved states
    if (this.c128) { allow(0x200, 0x2a0); allow(0xa04, 0xa05); }  // Constructor, BASIC flag
    else { allow(0xc600, 0xe000); allow(0xfffa, 0xfffc); }        // Text and NMI vector
    allow(segments.get("DATA")[0], this.floor);
    allow(low, high);
    allow(0xbc00 - (this.c128 ? 0x1400 : 0), 0xbf00);
    allow(0xc000, 0xc600);
    allow(0xe000, this.c128 ? 0xff00 : 0xff40);
  }

  /** Call once the program has started: from now on the prose is read only
      and whatever the C stack uses will leave a trace. */
  settle(sp) {
    const [low] = this.stack;
    this.m.fill(0xee, low, (this.m[sp] | this.m[sp+1] << 8) - 16);
    this.prose = this.c128 ? this.ram[1].slice(0x8e00, 0xff00) : this.m.slice(this.floor, low);
    this.attic = this.c128 ? null : this.m.slice(0xc600, 0xe000);
  }
  stackLeft() { const [low] = this.stack; let n = 0; while (this.m[low+n] === 0xee) n++; return n; }
  proseIntact() {
    const same = (a, b) => Buffer.compare(a, b) === 0;
    return this.c128 ? same(this.prose, this.ram[1].slice(0x8e00, 0xff00))
      : same(this.prose, this.m.slice(this.floor, this.stack[0])) && same(this.attic, this.m.slice(0xc600, 0xe000));
  }

  problem(what, address) {
    const key = `${what} ${address.toString(16)} from ${this.at.toString(16)}`;
    this.problems.set(key, (this.problems.get(key) ?? 0) + 1);
  }

  mode() {
    if (!this.cart) return 0;
    const v = this.ef[1];
    if (!(v & 4)) return 2;                          // jumper: Ultimax at reset
    return (v & 3) === 2 ? 1 : (v & 3) === 1 ? 2 : (v & 3) === 3 ? 3 : 0;
  }

  read(p) {
    if (this.c128) {
      if (p >= 0xff00 && p < 0xff05) return this.mmu;
      const bank = p < 0x400 ? 0 : this.mmu >> 6 & 1;
      if (p >= 0xd000 && p < 0xe000 && !(this.mmu & 1)) return this.ioRead(p);
      if (p >= 0xc000 && (this.mmu & 0x30) === 0) { this.problem("ROM read", p); return 0; }
      if (p >= 0x4000 && p < 0x8000 && !(this.mmu & 2)) { this.problem("ROM read", p); return 0; }
      if (p >= 0x8000 && p < 0xc000 && !(this.mmu & 12)) { this.problem("ROM read", p); return 0; }
      return this.ram[bank][p];
    }
    if (p < 0x8000) return p === 1 ? this.port : this.m[p];
    const mode = this.cart ? this.mode() : 0;
    if (mode) {
      const low = this.port & 3;
      if (p < 0xa000 && (mode === 2 || low === 3)) return this.cart[this.ef[0]][0x8000]?.[p & 8191] ?? 255;
      if (mode === 2 && p >= 0xe000) return this.cart[this.ef[0]][0xa000]?.[p & 8191] ?? 255;
    }
    if (p >= 0xd000 && p < 0xe000 && (this.port & 3) && (this.port & 4)) return this.ioRead(p);
    if (p >= 0xe000 && (this.port & 2)) { this.problem("ROM read", p); return 0; }
    if (p >= 0xa000 && p < 0xc000 && (this.port & 3) === 3) { this.problem("ROM read", p); return 0; }
    return this.m[p];
  }

  ioRead(p) {
    if (p === 0xd012) {
      // A loop that waits for the beam: skip to the end of the raster line.
      if (this.at === this.poll && this.cycles - this.polled < 60) this.cycles = Math.max(this.cycles, this.lineEnd - 1);
      this.poll = this.at; this.polled = this.cycles;
      return this.line & 255;
    }
    if (p === 0xd011) return this.io[0x11] & 127 | (this.line > 255 ? 128 : 0);
    if (p >= 0xd400 && p < 0xd419) { this.problem("SID read", p); return 0; }
    return this.io[p & 4095];
  }

  write(p, v) {
    if (this.c128) {
      if (p >= 0xff00 && p < 0xff05) { this.mmu = v; return; }
      if (p >= 0xd000 && p < 0xe000 && !(this.mmu & 1)) return this.ioWrite(p, v);
      const bank = p < 0x400 ? 0 : this.mmu >> 6 & 1;
      if (this.guard && !bank && !this.guard[p] && !(p >= 0x2a2 && p < 0x2be)) this.problem("wild write", p);
      this.ram[bank][p] = v;
      return;
    }
    if (p === 1) { this.port = v; return; }
    if (p >= 0xd000 && p < 0xe000 && ((this.port & 3) && (this.port & 4) || this.cart && this.mode() === 2)) return this.ioWrite(p, v);
    if (this.guard && !this.guard[p]) this.problem("wild write", p);
    this.m[p] = v;
  }

  ioWrite(p, v) {
    if (this.cart && p === 0xde00) { this.ef[0] = v & 63; return; }
    if (this.cart && p === 0xde02) { this.ef[1] = v; return; }
    if (p >= 0xd400 && p < 0xd419) { this.sidWrites++; this.sid?.(p - 0xd400, v, this.cycles); }
    if (p === 0xd020 && v & 15) this.flashes = (this.flashes ?? 0) + 1;
    this.io[p & 4095] = v;
  }

  push(v) { this.m[0x100 + this.s] = v; this.s = this.s - 1 & 255; if (this.s < this.minS) this.minS = this.s; }
  pull() { this.s = this.s + 1 & 255; return this.m[0x100 + this.s]; }
  flags() { return this.n << 7 | this.v << 6 | 32 | this.d << 3 | this.i << 2 | this.z << 1 | this.c; }
  setFlags(p) { this.n = p >> 7 & 1; this.v = p >> 6 & 1; this.d = p >> 3 & 1; this.i = p >> 2 & 1; this.z = p >> 1 & 1; this.c = p & 1; }

  kernalMapped() {
    return this.c128 ? (this.mmu & 0x30) === 0 : (this.port & 2) && !(this.cart && this.mode() === 2);
  }

  /** The KERNAL. The program counter is at an entry point after JSR. */
  kernal(p) {
    const m = this.m, name = () => {
      const at = m[0xbb] | m[0xbc] << 8;
      return this.fname ?? String.fromCharCode(...m.subarray(at, at + m[0xb7]));
    };
    this.c = 0;
    switch (p) {
    case 0xff81: case 0xff84: case 0xff87: case 0xff8a: case 0xff90: case 0xff68: case 0xffcc:
    case 0xfda3: case 0xfd50: case 0xfd15: case 0xff5b:
      if (p === 0xffcc) { this.input = 0; this.output = 3; }
      break;
    case 0xffb7: this.a = this.st; break;
    case 0xffba: this.lfn = this.a; this.dev = this.x; this.sa = this.y; break;
    case 0xffbd: {
      const at = this.x | this.y << 8;
      let s = ""; for (let i = 0; i < this.a; i++) s += String.fromCharCode(m[at+i]);
      this.fname = s; break;
    }
    case 0xffc0: {
      this.st = 0;
      const [drive, type, way] = name().split(",");
      const file = {name: drive.replace(/^@?0:/, ""), way, at: 0, out: []};
      if (this.sa === 15) file.status = true;
      else if (this.failDisk) this.dos = "74,DRIVE NOT READY,00,00\r";
      else if (way === "R") {
        file.data = this.files.get(file.name);
        this.dos = file.data ? "00, OK,00,00\r" : "62, FILE NOT FOUND,00,00\r";
      } else this.dos = "00, OK,00,00\r";
      this.open.set(this.lfn, file);
      break;
    }
    case 0xffc3: {
      const f = this.open.get(this.a);
      if (f?.way === "W" && !this.failDisk) this.files.set(f.name, Uint8Array.from(f.out));
      this.open.delete(this.a); break;
    }
    case 0xffc6: this.input = this.x; this.st = 0; break;
    case 0xffc9: this.output = this.x; break;
    case 0xffcf: {
      const f = this.open.get(this.input);
      if (!f) { this.a = 13; break; }
      if (f.status) { this.dos ??= "00, OK,00,00\r"; f.data = Uint8Array.from(this.dos, c => c.charCodeAt(0)); f.status = false; }
      if (!f.data || f.at >= f.data.length) { this.a = 13; this.st = 0x42; break; }
      this.a = f.data[f.at++];
      if (f.at >= f.data.length) this.st = 0x40;
      break;
    }
    case 0xffd2: this.open.get(this.output)?.out?.push(this.a); break;
    case 0xffd5: {
      const file = this.failDisk ? null : this.files.get(name());
      this.loads.push(name());
      if (!file) { this.c = 1; this.a = 4; break; }
      const at = this.sa === 0 ? this.x | this.y << 8 : file[0] | file[1] << 8;
      m.set(file.subarray(2), at);
      const end = at + file.length - 2;
      this.x = end & 255; this.y = end >> 8; this.cycles += 20000; break;
    }
    case 0xffe4: this.a = this.keys.length ? this.keys.shift() : 0; break;
    default: throw new Error(`KERNAL call $${p.toString(16)} not provided`);
    }
    this.n = this.a >> 7; this.z = +!this.a;
    const lo = this.pull(); this.pc = (lo | this.pull() << 8) + 1 & 65535;
    this.cycles += 60;
  }

  tick() {
    // VIC-II: next raster line, bad lines and sprite DMA.
    this.line++;
    if (this.line === this.lines) { this.line = 0; this.frames++; this.onframe?.(this); }
    this.lineEnd += this.width;
    const io = this.io;
    if (io[0x11] & 16 && this.line >= 48 && this.line < 248 && (this.line & 7) === (io[0x11] & 7)) this.cycles += 40;
    const on = io[0x15];
    if (on) for (let i = 0; i < 8; i++) if (on >> i & 1 && this.line >= io[2*i+1] && this.line < io[2*i+1] + 21) this.cycles += 3;
    // The jiffy interrupt scans the keyboard. Its time counts too.
    if (this.cycles > this.nextIrq) {
      if (!this.i) { this.cycles += 700; this.nextIrq += 16421; }
    }
  }

  step() {
    const pc = this.at = this.pc;
    if (pc >= 0xe000 && this.kernalMapped()) return this.kernal(pc);
    if (pc >= 0xfd00 && pc < 0xff80 && this.cart && this.mode() === 0 && this.port & 2) return this.kernal(pc);
    const op = this.read(pc);
    if (this.hook?.[pc]) this.hook[pc](this);
    let p = pc + 1, ea = 0, extra = 0, t;
    const m = this.m;
    // Addressing modes by column, the usual 6502 grid.
    const lo = op & 31;
    switch (lo) {
    case 0x00: case 0x02: if (op & 128) ea = p++; break;                         // immediate group
    case 0x09: case 0x0b: ea = p++; break;
    case 0x01: t = this.read(p++) + this.x; ea = m[t & 255] | m[t+1 & 255] << 8; break;
    case 0x04: case 0x05: case 0x06: ea = this.read(p++); break;
    case 0x0c: case 0x0d: case 0x0e: ea = this.read(p) | this.read(p+1) << 8; p += 2; break;
    case 0x10: ea = p++; break;
    case 0x11: t = this.read(p++); t = m[t] | m[t+1 & 255] << 8; ea = t + this.y & 65535; extra = +((t ^ ea) > 255); break;
    case 0x14: case 0x15: ea = this.read(p++) + this.x & 255; break;
    case 0x16: ea = this.read(p++) + ((op & 0xc0) === 0x80 ? this.y : this.x) & 255; break;
    case 0x19: t = this.read(p) | this.read(p+1) << 8; p += 2; ea = t + this.y & 65535; extra = +((t ^ ea) > 255); break;
    case 0x1c: case 0x1d: t = this.read(p) | this.read(p+1) << 8; p += 2; ea = t + this.x & 65535; extra = +((t ^ ea) > 255); break;
    case 0x1e: t = this.read(p) | this.read(p+1) << 8; p += 2; ea = t + (op === 0xbe ? this.y : this.x) & 65535; extra = op === 0xbe ? +((t ^ ea) > 255) : 0; break;
    }
    const cost = T[op];
    if (!cost) throw new Error(`Opcode ${op.toString(16)} at ${pc.toString(16)}`);
    this.cycles += cost + (cost === 4 || cost === 5 && lo === 0x11 ? extra : 0);
    this.pc = p;
    const nz = v => { this.n = v >> 7; this.z = +!v; return v; };
    const branch = take => {
      if (!take) return;
      const d = this.read(ea), to = p + (d > 127 ? d - 256 : d) & 65535;
      this.cycles += 1 + +((to ^ p) > 255); this.pc = to;
    };
    const cmp = (r, v) => { this.c = +(r >= v); nz(r - v & 255); };
    const adc = v => {
      if (this.d) throw new Error("Decimal mode");
      const r = this.a + v + this.c;
      this.v = +!!(~(this.a ^ v) & (this.a ^ r) & 128); this.c = +(r > 255); this.a = nz(r & 255);
    };
    const rmw = f => this.write(ea, f(this.read(ea)));
    const asl = v => { this.c = v >> 7; return nz(v << 1 & 255); };
    const lsr = v => { this.c = v & 1; return nz(v >> 1); };
    const rol = v => { const r = v << 1 | this.c; this.c = v >> 7; return nz(r & 255); };
    const ror = v => { const r = v >> 1 | this.c << 7; this.c = v & 1; return nz(r); };
    switch (op) {
    case 0xa9: case 0xa5: case 0xb5: case 0xad: case 0xbd: case 0xb9: case 0xa1: case 0xb1: this.a = nz(this.read(ea)); break;
    case 0xa2: case 0xa6: case 0xb6: case 0xae: case 0xbe: this.x = nz(this.read(ea)); break;
    case 0xa0: case 0xa4: case 0xb4: case 0xac: case 0xbc: this.y = nz(this.read(ea)); break;
    case 0x85: case 0x95: case 0x8d: case 0x9d: case 0x99: case 0x81: case 0x91: this.write(ea, this.a); break;
    case 0x86: case 0x96: case 0x8e: this.write(ea, this.x); break;
    case 0x84: case 0x94: case 0x8c: this.write(ea, this.y); break;
    case 0x09: case 0x05: case 0x15: case 0x0d: case 0x1d: case 0x19: case 0x01: case 0x11: this.a = nz(this.a | this.read(ea)); break;
    case 0x29: case 0x25: case 0x35: case 0x2d: case 0x3d: case 0x39: case 0x21: case 0x31: this.a = nz(this.a & this.read(ea)); break;
    case 0x49: case 0x45: case 0x55: case 0x4d: case 0x5d: case 0x59: case 0x41: case 0x51: this.a = nz(this.a ^ this.read(ea)); break;
    case 0x69: case 0x65: case 0x75: case 0x6d: case 0x7d: case 0x79: case 0x61: case 0x71: adc(this.read(ea)); break;
    case 0xe9: case 0xe5: case 0xf5: case 0xed: case 0xfd: case 0xf9: case 0xe1: case 0xf1: adc(this.read(ea) ^ 255); break;
    case 0xc9: case 0xc5: case 0xd5: case 0xcd: case 0xdd: case 0xd9: case 0xc1: case 0xd1: cmp(this.a, this.read(ea)); break;
    case 0xe0: case 0xe4: case 0xec: cmp(this.x, this.read(ea)); break;
    case 0xc0: case 0xc4: case 0xcc: cmp(this.y, this.read(ea)); break;
    case 0x24: case 0x2c: t = this.read(ea); this.n = t >> 7; this.v = t >> 6 & 1; this.z = +!(t & this.a); break;
    case 0x0a: this.a = asl(this.a); break;
    case 0x4a: this.a = lsr(this.a); break;
    case 0x2a: this.a = rol(this.a); break;
    case 0x6a: this.a = ror(this.a); break;
    case 0x06: case 0x16: case 0x0e: case 0x1e: rmw(asl); break;
    case 0x46: case 0x56: case 0x4e: case 0x5e: rmw(lsr); break;
    case 0x26: case 0x36: case 0x2e: case 0x3e: rmw(rol); break;
    case 0x66: case 0x76: case 0x6e: case 0x7e: rmw(ror); break;
    case 0xe6: case 0xf6: case 0xee: case 0xfe: rmw(v => nz(v + 1 & 255)); break;
    case 0xc6: case 0xd6: case 0xce: case 0xde: rmw(v => nz(v - 1 & 255)); break;
    case 0xe8: this.x = nz(this.x + 1 & 255); break;
    case 0xca: this.x = nz(this.x - 1 & 255); break;
    case 0xc8: this.y = nz(this.y + 1 & 255); break;
    case 0x88: this.y = nz(this.y - 1 & 255); break;
    case 0xaa: this.x = nz(this.a); break;
    case 0xa8: this.y = nz(this.a); break;
    case 0x8a: this.a = nz(this.x); break;
    case 0x98: this.a = nz(this.y); break;
    case 0xba: this.x = nz(this.s); break;
    case 0x9a: this.s = this.x; break;
    case 0x48: this.push(this.a); break;
    case 0x68: this.a = nz(this.pull()); break;
    case 0x08: this.push(this.flags() | 16); break;
    case 0x28: this.setFlags(this.pull()); break;
    case 0x18: this.c = 0; break;
    case 0x38: this.c = 1; break;
    case 0x58: this.i = 0; break;
    case 0x78: this.i = 1; break;
    case 0xb8: this.v = 0; break;
    case 0xd8: this.d = 0; break;
    case 0xf8: this.d = 1; break;
    case 0xea: break;
    case 0x10: branch(!this.n); break;
    case 0x30: branch(this.n); break;
    case 0x50: branch(!this.v); break;
    case 0x70: branch(this.v); break;
    case 0x90: branch(!this.c); break;
    case 0xb0: branch(this.c); break;
    case 0xd0: branch(!this.z); break;
    case 0xf0: branch(this.z); break;
    case 0x4c: this.pc = ea; break;
    case 0x6c: t = this.read(p-2) | this.read(p-1) << 8; this.pc = this.read(t) | this.read(t & 0xff00 | t+1 & 255) << 8; break;
    case 0x20: ea = this.read(pc+1) | this.read(pc+2) << 8; this.push(pc+2 >> 8); this.push(pc+2 & 255); this.pc = ea; break;
    case 0x60: t = this.pull(); this.pc = (t | this.pull() << 8) + 1 & 65535; break;
    case 0x40: this.setFlags(this.pull()); t = this.pull(); this.pc = t | this.pull() << 8; break;
    case 0x00: throw new Error(`BRK at ${pc.toString(16)}`);
    default: throw new Error(`Opcode ${op.toString(16)} at ${pc.toString(16)}`);
    }
    while (this.cycles >= this.lineEnd) this.tick();
  }

  /** Run until check() is true, tested once per frame. */
  until(check, seconds = 60) {
    const end = this.cycles + seconds * 1e6;
    while (this.cycles < end) {
      const f = this.frames;
      while (this.frames === f) this.step();
      if (check(this)) return this;
    }
    throw new Error("Timeout at $" + this.pc.toString(16));
  }

  /** The visible 320 x 200 picture, bitmap plus sprites, with the border colour. */
  pixels(border = 8) {
    const {m, io} = this, w = 320 + 2*border, h = 200 + 2*border, out = new Uint8Array(w*h).fill(io[0x20] & 15);
    const dx = (io[0x16] & 7), dy = (io[0x11] & 7) - 3;
    for (let y = 0; y < 200; y++) for (let x = 0; x < 320; x++) {
      const sx = x - dx, sy = y - dy;
      let c = 0;
      if (sx >= 0 && sy >= 0 && sy < 200) {
        const cell = (sy >> 3) * 40 + (sx >> 3), pair = m[0xc000 + cell];
        c = m[0xe000 + cell*8 + (sy & 7)] >> (7 - (sx & 7)) & 1 ? pair >> 4 : pair & 15;
      }
      out[(y+border)*w + x + border] = c;
    }
    for (let n = 7; n >= 0; n--) if (io[0x15] >> n & 1) {
      const sx = io[2*n] + (io[0x10] >> n & 1) * 256 - 24, sy = io[2*n+1] - 50, at = 0xc000 + m[0xc3f8+n]*64;
      for (let y = 0; y < 21; y++) for (let x = 0; x < 24; x++)
        if (m[at + y*3 + (x >> 3)] >> (7 - (x & 7)) & 1 && sx+x >= 0 && sx+x < 320 && sy+y >= 0 && sy+y < 200)
          out[(sy+y+border)*w + sx + x + border] = io[0x27+n] & 15;
    }
    return {w, h, out};
  }

  png(scale = 2) {
    const {w, h, out} = this.pixels(), W = w*scale, raw = Buffer.alloc((W+1)*h*scale);
    for (let y = 0; y < h*scale; y++) for (let x = 0; x < W; x++)
      raw[y*(W+1) + 1 + x] = out[(y/scale|0)*w + (x/scale|0)];
    const crcTable = Machine.crc ??= Int32Array.from({length:256}, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? n >>> 1 ^ 0xedb88320 : n >>> 1; return n; });
    const chunk = (name, data) => {
      const b = Buffer.concat([Buffer.alloc(4), Buffer.from(name), data, Buffer.alloc(4)]);
      b.writeUInt32BE(data.length, 0);
      let c = -1; for (let i = 4; i < b.length-4; i++) c = c >>> 8 ^ crcTable[(c ^ b[i]) & 255];
      b.writeUInt32BE(~c >>> 0, b.length-4);
      return b;
    };
    const head = Buffer.alloc(13); head.writeUInt32BE(W, 0); head.writeUInt32BE(h*scale, 4); head[8] = 8; head[9] = 3;
    return Buffer.concat([Buffer.from("89504e470d0a1a0a", "hex"), chunk("IHDR", head),
      chunk("PLTE", Buffer.from(PALETTE.flat())), chunk("IDAT", deflateSync(raw)), chunk("IEND", Buffer.alloc(0))]);
  }

  /** Read text cells back by matching the 8 x 8 patterns with the font. */
  text(font) {
    this.glyphs ??= new Map(Array.from({length:144}, (_, c) => [font.subarray(c*8, c*8+8).join(), c]).sort((a, b) => (a[1] === 32) - (b[1] === 32)));
    const rows = [];
    for (let r = 16; r < 25; r++) {
      let s = "";
      for (let c = 0; c < 40; c++) {
        const at = 0xe000 + (r*40+c)*8;
        const code = this.m[0xc000 + r*40 + c] === 0 ? 32 : this.glyphs.get(this.m.subarray(at, at+8).join()) ?? 32;
        s += code >= 128 ? "áéíóúüñÁÉÍÓÚÜÑ¡¿"[code-128] : code < 32 ? (code === 1 ? "♜" : "·") : String.fromCharCode(code);
      }
      rows.push(s.trimEnd());
    }
    return rows;
  }
}

/** Segment list and symbols from the ld65 map and label files. */
export function symbols(map, labels) {
  const segments = new Map(), names = new Map();
  for (const hit of map.matchAll(/^(\w+) +([0-9A-F]{6})  ([0-9A-F]{6})  [0-9A-F]{6}  [0-9A-F]{5}$/gm))
    if (!segments.has(hit[1])) segments.set(hit[1], [parseInt(hit[2], 16), parseInt(hit[3], 16)]);
  for (const hit of labels.matchAll(/^al ([0-9A-F]+) \.(\S+)/gm)) names.set(hit[2], parseInt(hit[1], 16));
  return {segments, names};
}
