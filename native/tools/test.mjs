// Regression tests for Leyenda. Usage in play.mjs and README.md.
import {Worker, isMainThread, parentPort, workerData} from "node:worker_threads";
import {availableParallelism} from "node:os";
import {readFileSync} from "node:fs";
import {Game, script, PROMPT, OVER, TITLE, SWAP, LANCE, PAGE, READY, END} from "./play.mjs";

/** With all twelve deeds and with none. "baja=3" goes down and must arrive at room 3. */
const {doce, ninguna, ocultas} = JSON.parse(readFileSync(new URL("rutas.json", import.meta.url), "utf8"));
const GOLD = doce.join("|"), PLAIN = ninguna.join("|");
/** The unannounced orders, otherwise the right one. */
const wise = g => right => Object.entries(ocultas).find(([see]) => g.message.startsWith(see))?.[1] ?? right;
const must = (ok, what) => { if (!ok) throw new Error(what); };
const same = (a, b) => Buffer.compare(a, b) === 0;
const random = seed => n => (seed = Math.imul(seed ^ seed >>> 15, 0x2c1b3c6d) + 0x9e3779b9 | 0, (seed >>> 8) % n);
/** See the epilogue through to the title page. */
function home(g) { while (g.state !== TITLE) g.key(13); }

/** Win from any state the game can be in, or fail: no dead ends. */
function solve(g) {
  const flag = f => g.flags[f] === 1;
  const walk = to => {
    for (let n = 0; g.room !== to; n++) {
      must(n < 60, `cannot walk to ${to} from ${g.room}: ${g.message}`);
      const from = {[g.room]: null}, queue = [g.room];
      while (queue.length && !(to in from)) { const r = queue.shift();
        for (const [d, next] of Object.entries(script.exits[r])) if (!(next in from)) { from[next] = [r, d]; queue.push(next); } }
      let at = to, step; while (at !== g.room) [at, step] = from[at];
      const before = g.room;
      g.do({n: "norte", s: "sur", e: "este", o: "oeste", u: "sube", d: "baja"}[step]);
      must(g.room !== before, `stuck at ${before} on the way to ${to}: ${g.message}`);
    }
  };
  const fetch = (i, name) => {
    if (g.where[i] === 255) return;
    must(g.where[i] > 0, `${name} is lost`);
    walk(g.where[i]); g.do("coge " + name);
    must(g.where[i] === 255, `cannot take ${name}: ${g.message}`);
  };
  const act = (f, room, line, ...items) => {
    for (let n = 0; !flag(f); n++) {
      must(n < 9, `${line} does nothing: ${g.message}`);
      for (const [i, name] of items) fetch(i, name);
      walk(room); g.do(line);
    }
  };
  act(5, 3, "monta babieca", [4, "silla"]);
  if (!flag(23)) fetch(5, "ensena");
  act(1, 5, "habla martin");
  act(2, 6, "llena arcas", ...(flag(2) ? [] : [[9, "arena"]]));
  act(3, 6, "sella arcas"); act(25, 6, "empena arcas");
  act(4, 8, "da oro", [14, "oro"]);
  act(32, 13, "espera"); act(6, 13, "asalta"); act(33, 15, "finge"); act(7, 15, "asalta");
  act(23, 16, "da ensena", [5, "ensena"]); fetch(5, "ensena"); act(8, 16, "ataca");
  act(10, 12, "envia parias", [15, "botin"]);
  act(43, 17, "ataca"); act(44, 17, "convida conde"); act(9, 17, "convida conde");
  if (!flag(11)) g.where[11] ? act(11, 19, "echa reliquia", [11, "reliquia"]) : act(11, 19, "echa cidra", [19, "cidra"]);
  act(12, 20, "asalta"); act(13, 21, "habla minaya"); act(14, 22, "asoma mirador");
  if (!flag(31)) act(31, 26, "cine tizona", [21, "tizona"]);
  if (!flag(15)) act(15, 26, "vence bucar", [21, "tizona"]);
  act(16, 27, "besa rey"); act(17, 27, "casa hijas", [20, "gala"]);
  act(18, 30, "socorre hijas", ...(flag(42) ? [] : [[27, "agua"]]));
  act(21, 29, "ata barba"); act(19, 29, "exige espadas", [26, "cinchas"]);
  act(34, 29, "muestra jirones", [25, "jirones"]); act(35, 29, "reta infantes");
  act(36, 31, "da tizona", [21, "tizona"]); act(37, 31, "da colada", [17, "colada"]);
  act(20, 31, "lidia"); walk(32); g.do("acepta");
  must(g.state === OVER && g.m.m[END] === 2, "no victory: " + g.message);
}

export const tests = {
  gold(g) {
    const guide = readFileSync(new URL("../../WALKTHROUGH-LEYENDA.txt", import.meta.url), "utf8");
    must([...guide.matchAll(/^ *\d+\. ([a-z ]+?)(?:  .*)?\r?$/gm)].map(x => x[1]).join() === doce.map(s => s.split("=")[0]).join(), "WALKTHROUGH-LEYENDA.txt differs");
    g.start().play(GOLD, wise(g));
    must(g.state === OVER && g.m.m[END] === 2, "no victory: " + g.message);
    must(g.score === 12, "deeds " + g.score);
    must(g.men === 3970, "men " + g.men);
    must(g.text[0].includes("El Cantar entero") && g.text[0].includes("Gesta 12/12"), g.text[0]);
    const from = g.log.length;
    home(g);
    must(g.log.slice(from).join().includes("juglaresa"), "no epilogue");
  },
  /** The first try at every lance goes wrong as often as the game allows. */
  plain(g) {
    g.start();
    let lost = 0;
    for (const line of PLAIN.split("|")) {
      const attack = /^(ataca|asalta)$/.test(line) && ![13, 15].includes(g.room) && g.room !== 26;
      if (attack) { const f = g.flags.slice(); g.play(line, right => right % 3 + 1); must(same(f, g.flags), "won by mistakes"); lost++; }
      g.play(line);
    }
    must(lost === 3, "lances lost: " + lost);
    must(g.score === 0 && g.m.m[END] === 2 && g.text[0].includes("Un buen vassallo"), g.text[0] + g.score);
    home(g);
  },
  /** DESHAZ after every step, then the step again. */
  undo(g) {
    g.start();
    for (const line of GOLD.split("|")) {
      const before = g.world, [cmd] = line.split("=");
      g.play(cmd, wise(g));
      if (g.state === OVER || same(before, g.world)) continue;
      g.play("deshaz");
      must(same(before, g.world), "DESHAZ after " + cmd);
      g.play("deshaz");
      must(/No hay un paso/.test(g.message) && same(before, g.world), "second DESHAZ after " + cmd);
      g.play(line, wise(g));
    }
    must(g.score === 12 && g.m.m[END] === 2, "no victory");
  },
  deaths(g) {
    const all = GOLD.split("|"), upto = line => all.slice(0, all.indexOf(line)).join("|");
    const cases = [
      ["este|este|fuerza puerta"], [upto("sella arcas") + "|sella arcas|abre arcas"],
      ["este|este|coge ensena|sur|este|sur|coge arena", null],
    ];
    const die = (line, angel) => {
      const before = g.world;
      g.do(line);
      if (angel) {
        must(g.state === PROMPT && g.flags[45] === 1, "Gabriel does not answer: " + g.message);
        const now = g.world; now[2 + 45] = 0;
        must(same(before, now), "Gabriel changes the past");
        return;
      }
      must(g.state === OVER && g.m.m[END] === 1, `${line} is not deadly: ${g.message}`);
      g.key(82);
      must(g.state === PROMPT && same(before, g.world), "R after " + line);
    };
    g.start().play("este|este"); die("fuerza puerta");
    g.play("oeste|oeste|baja|coge silla|monta babieca|sube|este|este|este|habla martin|sur|coge arena|oeste|llena arcas|sella arcas");
    die("abre arcas");
    g.play("empena arcas|este|este|da oro|este|mira altar|oeste|sur");
    die("este");                      // no banner
    g.play("duerme"); die("este", true); die("este");
    g.play("norte|oeste|oeste=6|norte|coge ensena|sur|este|este|sur|este=12|norte|espera|asalta|este|coge botin|oeste|sur");
    g.play("este=15|finge|asalta|este|da ensena|ataca|oeste|oeste|envia parias|sur|ataca|convida conde|convida conde|este|este");
    die("bebe del pozo");
    g.play("echa reliquia|bebe pozo|este|asalta|oeste|norte|habla minaya|sur|este|este|asoma mirador|norte|coge gala|sur|este|este");
    die("vence bucar");               // Tizona not at the belt
    g.play("oeste|oeste|baja|coge tizona|sube|este|este|cine tizona|vence bucar|este|da dones|casa hijas|ve a corpes|coge todo|baja|coge agua|socorre hijas|sube|este");
    die("reta infantes");
    g.play("ata barba|exige espadas|muestra jirones|reta infantes|sube|da tizona|da colada");
    const before = g.world;           // Three duels lost
    g.do("lidia", right => right % 3 + 1);
    must(g.state === OVER && g.m.m[END] === 1, "lost duels: " + g.message);
    g.key(82); must(same(before, g.world), "R after the duels");
    home((g.do("lidia", right => right % 3 + 1), g));
  },
  /** Nine days run out in Castile. */
  late(g) {
    g.start().play("baja|coge silla|monta babieca|sube|este|este|coge ensena|este|habla martin|sur|coge arena|oeste|llena arcas|sella arcas|empena arcas|este|este|da oro");
    while (g.moves < 26) g.play("este|oeste");
    if (g.moves < 27) g.play("sur"); else g.play("sur");
    must(g.flags[55] === 1 && g.men === 95 && g.text[0].includes("Proscrito"), `late ${g.moves} ${g.men} ${g.text[0]}`);
    must(g.log.join().includes("Veinte te dejan"), "nobody complains");
    g.play("este=12"); must(g.men === 180, "men " + g.men);
    solve(g);
  },
  save(g) {
    const half = GOLD.split("|").slice(0, 40).join("|");
    g.start().play(half + "|graba");
    must(/Partida grabada/.test(g.message), g.message);
    const then = g.world, file = g.m.files.get("GESTA");
    must(file?.length === 107, "file size " + file?.length);
    g.play(GOLD.split("|").slice(40, 60).join("|"), wise(g));
    g.play("recupera"); must(same(then, g.world), "RECUPERA");
    for (const spoil of [f => f[70] ^= 1, f => f[0] = 1, f => f[106]++]) {
      const bad = Uint8Array.from(file); spoil(bad); g.m.files.set("GESTA", bad);
      g.play("recupera"); must(same(then, g.world) && /No hay una partida/.test(g.message), "bad file accepted");
    }
    g.m.files.set("GESTA", file.slice(0, 50)); g.play("recupera"); must(same(then, g.world), "short file accepted");
    g.m.files.delete("GESTA"); g.play("recupera"); must(same(then, g.world), "missing file accepted");
    g.m.failDisk = true; g.play("graba"); must(/No pude grabar/.test(g.message), g.message); g.m.failDisk = false;
    g.m.files.set("GESTA", file);
    solve(g); home(g);
    g.key(82); g.go(); must(g.state === PROMPT && same(then, g.world), "Recuperar at the title");
    g.play(GOLD.split("|").slice(40).join("|"), wise(g)); must(g.score === 12, "deeds " + g.score); home(g);
    g.m.files.delete("GESTA"); g.key(82); g.go();
    must(g.state === PROMPT && g.room === 1, "new game without a file");
  },
  /** The drive opens its door. */
  nodisk(g) {
    g.start().play("baja|coge silla|monta babieca|sube"); g.stubborn = true; g.m.failDisk = true;
    g.do("este"); must(g.state === SWAP, "no complaint");
    g.key(13); must(g.state === SWAP, "retry");
    g.key(83); must(g.state === PROMPT && g.room === 2 && g.text[0].includes("Camino"), "S");
    g.m.failDisk = false; g.do("mira"); must(g.m.m[0x3f5] === 2, "MIRA does not bring the picture");
    g.m.failDisk = true;
    const skip = () => { while (g.state === SWAP) { g.key(83); g.go(); } };
    for (const line of GOLD.split("|").slice(7, 48)) { g.do(line.split("=")[0]); skip(); }
    must(g.flags[7] === 1 && g.room === 16, `room ${g.room}: ${g.message}`);
    g.m.failDisk = false; g.play("oeste"); must(g.m.m[0x3f5] === 15, "picture");
  },
  /** Keys: editing, history, function keys, music, credits. */
  keys(g) {
    g.start();
    g.key(...Buffer.from("COGE MANTOX"), 20, 13); must(g.where[1] === 255, "delete key");
    g.key(...Buffer.from("DEJA MANTO"), 13); g.key(145, 13); must(/No lo llevas/.test(g.message), "cursor up: " + g.message);
    g.key(...Buffer.from("MIRA ESTA FRASE TAN LARGA QUE NO CABE EN LA LINEA"), 13); must(g.text[8].length < 40, "long line");
    g.key(133); must(/COGE TODO/.test(g.message), "F1"); g.key(134); must(/Nada por ahora/.test(g.message), "F3 " + g.message);
    g.key(135); must(/LEE CARTA/.test(g.message), "F5"); g.key(136); must(/doce gestas/.test(g.message), "F7");
    g.type("creditos"); must(g.state === 0xaf && g.message.includes("Tombatossals"), "credits"); g.key(13); must(g.state === PROMPT, "back");
    const loud = () => { const s = g.m.sidWrites; g.m.until(() => 0 || g.m.frames % 100 === 0, 9); return g.m.sidWrites - s; };
    for (const line of ["musica", "musica", "efectos", "efectos", "canta", "baila", "saluda", "xyzzy", "espera", "cava", "reza", "", "?"]) if (line) g.play(line);
    must(loud() > 0, "silence");
    // Not one word understood, then half of them.
    g.play("zxcv qwerty"); must(/"ZXCV":/.test(g.message), g.message);
    g.play("mira dragon"); must(/"DRAGON":/.test(g.message), g.message);
    g.play("babieca"); g.play("coge"); must(/Qué cosa/.test(g.message), g.message);
    g.play("este|este|da a la nina el manto"); g.play("oeste|oeste|coge manto|este|este|da a la nina el manto"); must(g.score === 1, g.message);
  },
  /** Asks about everything on one stretch of the way, puts it back and goes on. */
  curious(g, part) {
    const story = part & 1, route = story ? doce : ninguna, from = route.length * (part >> 1) / 4;
    const [verbs, nouns] = script.words.map(w => Object.fromEntries(Object.entries(w).filter(([x]) => /^[a-z]+$/.test(x)).map(([x, n]) => [n, x])));
    const fresh = id => id && !g.used.has(id), wrong = right => right % 3 + 1;
    const ask = (line, answer = wise(g)) => {
      const before = g.world;
      if (g.room === 32 && script.words[0][line.split(" ")[0]] === 38) return;  // The end, not a question
      g.do(line, answer);
      const back = () => { const now = g.world; now[2 + 45] = before[2 + 45]; return same(before, now); };  // Gabriel comes once
      if (g.state === OVER) g.key(82); else if (!back()) g.play("deshaz");
      must(back(), "no way back from " + line);
    };
    const tried = new Set(), commands = Object.values(script.words[0]).filter((n, i, all) => all.indexOf(n) === i
      && ![46, 47, 56, 57, 58, 61].includes(n)).map(n => verbs[n]).filter(Boolean);
    let turn = part * 11;
    g.start().play(route.slice(0, from).join("|"), wise(g));
    for (const line of route.slice(from, from + route.length / 4)) {
      const cmd = line.split("=")[0], here = g.room;
      if (fresh(script.hints + here)) ask("pista");
      for (let i = 1; i < 31; i++) if (g.where[i] === 255) {
        if (fresh(script.object + i)) ask("bolsa");
        if (fresh(script.exam + i)) ask("mira " + nouns[i]);
      }
      for (const [room, d] of script.gates) if (room === here) {
        // Only when closed: what a door says, not where it leads.
        const key = [room, d, g.flags.join("")].join(); if (tried.has(key)) continue; tried.add(key);
        ask({n: "norte", s: "sur", e: "este", o: "oeste", u: "sube", d: "baja"}[d]);
      }
      for (const [room, verb, noun, text] of script.rules) if ((!room || room === 99 || room === here) && fresh(text))
        ask(noun ? `${verbs[verb]} ${nouns[noun]}` : verbs[verb]);
      if (/^(ataca|asalta|vence|doma|reta|lidia)/.test(cmd)) for (const n of story ? [0, 2] : [1, 3]) ask(cmd, (right, beat) => beat < n * 4 ? wise(g)(right) : wrong(right));
      ask(commands[++turn % commands.length]);
      g.play(line, wise(g));
    }
  },
  /** A monkey at the keyboard. Afterwards the story must still have an end. */
  monkey(g, seed) {
    const pick = random(seed), [verbs, nouns] = script.words.map(w => Object.keys(w).filter(x => /^[a-z?]+$/.test(x)));
    const moves = ["norte", "sur", "este", "oeste", "sube", "baja"], plan = GOLD.split("|").map(s => s.split("=")[0]);
    const answer = right => pick(4) ? pick(3) + 1 : pick(2) ? right : nouns[pick(nouns.length)];
    // Let it in at any point of the story.
    let at = pick(plan.length - 10);
    g.start().play(plan.slice(0, at).join("|"));
    for (let n = 0; n < 200; n++) {
      const die = pick(10);
      const line = die < 3 ? plan[at++ % plan.length] : die < 6 ? moves[pick(6)] : die < 7 ? "coge todo"
        : verbs[pick(verbs.length)] + (pick(5) ? " " + nouns[pick(nouns.length)] : "");
      if (line.length > 27 || /^cred/.test(line)) continue;
      let n2 = 0;
      g.do(line, right => ++n2 > 30 ? right : answer(right));
      if (g.state === OVER) { if (g.m.m[END] === 2) break; g.key(82); }
      if (g.state === TITLE) g.start();
      must(g.state === PROMPT, `${line}: state ${g.state.toString(16)}`);
      const w = g.world;
      must(w[1] >= 1 && w[1] <= 32 && w.subarray(2, 66).every(f => f < 2) && g.where.every(r => r <= 32 || r === 255), "bad state after " + line);
      must(g.men >= 30 && g.men < 5000, `${g.men} men after ${line}`);
      must(g.text.slice(1, 6).every(r => !r || r[0] === " "), "text out of its box after " + line);
    }
    if (g.state !== OVER) solve(g);
    must(g.m.m[END] === 2, "no victory");
    return `room ${g.room}, ${g.score} deeds, ${g.men} men,`;
  },
};
tests.undo.machines = [["crt", {}]];
tests.deaths.machines = [["64", {disk: "d64"}], ["128", {}]];
tests.late.machines = [["64", {}]];
tests.save.machines = [["64", {}], ["128", {}], ["crt", {}]];
tests.nodisk.machines = [["64", {}], ["128", {}]];
tests.keys.machines = [["64", {}], ["128", {ntsc: true}]];
tests.plain.machines = [["64", {}], ["128", {disk: "d64"}], ["crt", {}]];
tests.curious.machines = Array.from({length: 8}, (_, n) => [["crt", "128", "64"][n % 3], {seed: n}]);
tests.monkey.machines = Array.from({length: 12}, (_, n) => [["crt", "128", "64"][n % 3], {seed: ++n * 7919 + +(process.env.SEED ?? 0)}]);

const MACHINES = [["64", {}], ["128", {disk: "d64"}], ["crt", {ntsc: true}], ["64", {disk: "d64", ntsc: true}], ["128", {ntsc: true}], ["crt", {}]];
function run([name, kind, options]) {
  const t = Date.now(), title = `${name} ${kind} ${options.disk ?? ""} ${options.ntsc ? "NTSC" : "PAL"} ${options.seed ?? ""}`.replace(/ +/g, " ");
  let g;
  try {
    g = new Game(kind, options);
    const extra = tests[name](g, options.seed) ?? "";
    return [true, `ok   ${title}: ${extra} ${g.check()}, ${g.swaps} disk swaps, ${g.m.cycles/1e6|0} s in ${Date.now()-t} ms`, g.used];
  } catch (e) {
    return [false, `FAIL ${title}: ${g ? e.message : e.stack}\n${g?.log.slice(-5).join("\n") ?? ""}`, g?.used];
  }
}
if (isMainThread) {
  const wanted = process.argv.slice(4), jobs = [];
  for (const [name, test] of Object.entries(tests)) if (!wanted.length || wanted.includes(name))
    for (const m of test.machines ?? MACHINES) jobs.push([name, ...m]);
  // Half of the processors, so that the computer remains usable. JOBS=4 sets another number.
  const crew = Math.max(1, Math.min(jobs.length, +process.env.JOBS || availableParallelism() >> 1));
  let failed = 0;
  const used = new Set();
  for (let i = 0; i < crew; i++) {
    const worker = new Worker(new URL(import.meta.url), {argv: process.argv.slice(2)});
    const next = () => jobs.length ? worker.postMessage(jobs.shift()) : worker.terminate();
    worker.on("message", ([ok, text, ids]) => { console.log(text); ids?.forEach(i => used.add(i)); failed += !ok; next(); });
    worker.on("error", e => { console.log("FAIL", e.stack); failed++; });
    next();
  }
  process.on("exit", () => {
    const unread = script.book.map((s, i) => [i, s]).filter(([i, s]) => s && !used.has(i));
    if (!wanted.length) console.log(`${script.book.length - unread.length} of ${script.book.length} messages read`);
    if (process.env.UNREAD) for (const [i, s] of unread) console.log(i, s.replace(/\n/g, " "));
    process.exitCode = +!!failed; });
} else parentPort.on("message", job => parentPort.postMessage(run(job)));
