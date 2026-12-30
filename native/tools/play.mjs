// Plays Leyenda from the finished disks and cartridge. See README.md.
//
//   python native/build.py . .local/debug
//   node native/tools/test.mjs .local/debug . [test ...]
import {readFileSync, writeFileSync, mkdirSync} from "node:fs";
import {join} from "node:path";
import {Machine, symbols} from "./machine.mjs";

const [,, debug = ".local/new", images = debug, ...wanted] = process.argv;
const load = file => new Uint8Array(readFileSync(file));
const font = load(join(debug, "font.bin"));
export const script = JSON.parse(readFileSync(join(debug, "guion.json"), "utf8"));
const flat = s => s.replace(/\s+/g, " ").trim();

/** Every PRG on a D64 or D81 image, by upper case name. */
function readDisk(file) {
  const d = load(file), d81 = d.length === 819200, out = new Map();
  const sectors = t => d81 ? 40 : t < 18 ? 21 : t < 25 ? 19 : t < 31 ? 18 : 17;
  const at = (t, s) => { let n = s; for (let i = 1; i < t; i++) n += sectors(i); return n * 256; };
  for (let [t, s] = d81 ? [40, 3] : [18, 1]; t;) {
    const o = at(t, s);
    for (let e = o; e < o+256; e += 32) if ((d[e+2] & 7) === 2) {
      const name = String.fromCharCode(...d.subarray(e+5, e+21).filter(c => c !== 0xa0)), bytes = [];
      for (let [a, b] = [d[e+3], d[e+4]]; a;) {
        const p = at(a, b); [a, b] = [d[p], d[p+1]];
        bytes.push(...d.subarray(p+2, a ? p+256 : p+b+1));
      }
      out.set(name, Uint8Array.from(bytes));
    }
    [t, s] = [d[o], d[o+1]];
  }
  return out;
}

export const READY = 0x3f0, ROOM = 0x3f1, SCORE = 0x3f2, END = 0x3f3, PICTURE = 0x3f5;
const TITLE = 0xab, PROMPT = 0xac, OVER = 0xad, SWAP = 0xae, CREDITS = 0xaf, LANCE = 0xb0, PAGE = 0xb1;

export class Game {
  /** kind: 64, 128 or crt. disk: d81 or d64. */
  constructor(kind, {disk = "d81", ntsc = false, shots} = {}) {
    const target = kind === "128" ? "128" : "64", stem = "leyenda" + target;
    const {segments, names} = symbols(readFileSync(join(debug, `${stem}-${stem}.map`), "utf8"),
      readFileSync(join(debug, `${stem}-${stem}.lbl`), "utf8"));
    this.sides = kind === "crt" ? [new Map()] : (disk === "d81" ? [".d81"] : ["-a.d64", "-b.d64"]).map(x => readDisk(join(images, stem + x)));
    this.side = 0; this.swaps = 0; this.shots = shots; this.log = []; this.seen = new Set(); this.count = 0;
    this.m = new Machine(kind, kind === "crt" ? {crt: load(join(images, "leyenda64.crt")), ntsc}
      : {prg: this.sides[0].get("ELCID"), files: this.sides[0], ntsc});
    if (kind !== "crt") this.m.protect(segments);
    this.names = names; this.used = new Set();
    this.m.hook = {[names.get("_unpack")]: m => this.used.add(m.a | m.x << 8)};
    this.settle();
    if (kind === "crt") this.m.protect(segments);
    this.m.settle(names.get("c_sp") ?? names.get("sp"));
  }
  get state() { return this.m.m[READY]; }
  get room() { return this.m.m[ROOM]; }
  get score() { return this.m.m[SCORE]; }
  get text() { return this.m.text(font); }
  /** The message on screen, in one line. */
  get message() { return flat(this.text.slice(1, 6).join(" ")); }
  /** The game's State struct, without its checksum. */
  get world() { const g = this.names.get("_g"); return this.m.m.slice(g, g+106); }
  get flags() { return this.world.subarray(2, 66); }
  get where() { return this.world.subarray(66, 97); }
  get moves() { return this.world[97]; }
  get men() { return this.world[104] | this.world[105] << 8; }

  /** Until the game waits for the player. Changes disks when told to. */
  settle(seconds = 40) {
    for (;;) {
      this.m.until(m => m.m[READY] & 0x80 && !m.keys.length, seconds);
      this.note();
      if (this.state !== SWAP || this.sides.length < 2 || this.stubborn) return this.state;
      this.side ^= 1; this.swaps++;
      this.m.files = this.sides[this.side];
      this.press(13);
    }
  }
  note() {
    const screen = this.text;
    this.log.push(screen.join("\n"));
    this.seen.add(this.message);
    if (this.shots) { mkdirSync(this.shots, {recursive: true}); writeFileSync(join(this.shots, String(++this.count).padStart(3, "0") + ".png"), this.m.png()); }
  }
  press(...keys) { this.m.m[READY] = 0; this.m.keys.push(...keys); }
  key(...keys) { this.press(...keys); return this.settle(); }
  /** Type a line and leave the answer on screen. */
  type(line) { this.log.push("> " + line); return this.key(...Buffer.from(line.toUpperCase()), 13); }

  /** The right order for the beat on screen, 1 to 3. */
  right() {
    const now = this.message;
    for (const beats of script.lances) for (const beat of beats) for (const [see, order] of beat)
      if (now.startsWith(flat(see))) return order + 1;
    throw new Error("Unknown beat: " + now);
  }
  /** Turn pages and fight. answer(right, n) picks the order. Returns the state it stops at. */
  go(answer = right => right) {
    for (let n = 0;;) {
      if (this.state === PAGE) this.key(13);
      else if (this.state === LANCE) this.type(String(answer(this.right(), n++)));
      else return this.state;
    }
  }
  do(line, answer) {
    this.type(line);
    return this.go(answer);
  }
  play(lines, answer) {
    for (const line of lines.split("|").map(s => s.trim()).filter(Boolean)) {
      const before = this.room;
      const [cmd, room] = line.split("=");
      if (this.do(cmd, answer) !== PROMPT && this.state !== OVER) throw new Error(`${cmd}: state ${this.state.toString(16)}`);
      if (room && this.room !== +room) throw new Error(`${cmd}: in room ${this.room}, not ${room}. ${this.message}`);
    }
    return this;
  }
  start() { this.key(13); this.go(); return this; }
  /** Everything that must hold at the end of any test. */
  check() {
    const m = this.m, bad = [...m.problems].map(([k, n]) => `${k} x${n}`);
    if (!m.proseIntact()) bad.push("prose overwritten");
    if (m.minS < 0x30) bad.push("6502 stack at " + m.minS.toString(16));
    if (m.stackLeft() < 64) bad.push(`C stack: ${m.stackLeft()} bytes left`);
    if (bad.length) throw new Error(bad.slice(0, 12).join("; "));
    return `C stack ${m.stackLeft()} free, S ${m.minS.toString(16)}`;
  }
}
export {TITLE, PROMPT, OVER, SWAP, CREDITS, LANCE, PAGE};
