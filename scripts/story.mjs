#!/usr/bin/env node
// The whole pipeline in one tool. Run it with no arguments for help.
import { createServer } from "node:http";
import { readFile, writeFile, mkdir, cp, readdir } from "node:fs/promises";
import { existsSync } from "node:fs";
import { spawn, spawnSync } from "node:child_process";
import { extname, join, resolve, dirname, sep } from "node:path";
import { cpus } from "node:os";
import { fileURLToPath } from "node:url";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const STYLES = ["stick-figure", "minecraft"], FPS = 30;
const HELP = `node scripts/story.mjs <command> <project folder> [...]

  doctor                         check that everything needed is installed
  new     <dir>                  start a story folder from the working starter
  time    <dir>                  read the voice (or guess the pace without one) -> out/timing.json
  frames  <dir> <style> [t,t,..] contact sheet at these seconds; default: 3 moments of every shot
  shot    <dir> <style> <n>      close look at shot n, 12 moments
  render  <dir> <style>          picture + sound -> <dir>/<style>.mp4     (--workers 4)
  cover   <dir> <style> <sec>    cover image with the title -> <dir>/cover-<style>.jpg
  check   <dir> <style>          length, frozen or black frames, loudness

  styles: ${STYLES.join(", ")}`;

const argv = process.argv.slice(2), opt = {};
for (let i = 0; i < argv.length;) argv[i].startsWith("--") ? (opt[argv[i].slice(2)] = argv[i + 1], argv.splice(i, 2)) : i++;
const [cmd, dirArg, style, extra] = argv;
const die = (m) => { console.error("✗ " + m); process.exit(1); };
const run = (bin, args, o = {}) => { const r = spawnSync(bin, args, { encoding: "utf8", maxBuffer: 1 << 28, ...o }); if (r.error) die(`${bin} could not start: ${r.error.message}`); if (r.status) die(`${bin} failed\n${r.stderr || r.stdout || ""}`); return r; };
const PY = process.env.PYTHON || "python3";
const DIR = dirArg && resolve(dirArg), OUT = DIR && join(DIR, "out");

// ------------------------------------------------------------------ page: engine + the project's scene file
const TYPE = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".woff2": "font/woff2", ".ttf": "font/ttf", ".jpg": "image/jpeg", ".png": "image/png", ".svg": "image/svg+xml", ".json": "application/json" };
async function page() {
  if (style === "stick-figure") return readFile(join(ROOT, "engine/stick-figure/index.html"), "utf8");
  const [kit, stage, runtime, scenes] = await Promise.all([...["kit.html", "stage.js", "runtime.js"].map((f) => readFile(join(ROOT, "engine/minecraft", f), "utf8")), readFile(join(DIR, "minecraft.js"), "utf8")]);
  return `${kit}\n${stage}\n${scenes}\n${runtime}</script></div></body></html>`;
}
const inside = (base, p) => { const f = resolve(base, p); if (!f.startsWith(base + sep)) throw Error("outside"); return f; };
const locate = (p) => p === "scenes.js" ? join(DIR, style + ".js") : p.startsWith("engine/") ? inside(join(ROOT, "engine"), p.slice(7)) : p.startsWith("three/") ? inside(join(ROOT, "node_modules/three"), p.slice(6)) : inside(join(DIR, "assets"), p.replace(/^assets\//, ""));
async function serve() {
  const srv = createServer(async (q, r) => {
    try {
      const p = decodeURIComponent(new URL(q.url, "http://x").pathname).slice(1);
      if (!p) return r.writeHead(200, { "content-type": "text/html" }).end(await page());
      r.writeHead(200, { "content-type": TYPE[extname(p)] ?? "application/octet-stream" }).end(await readFile(locate(p)));
    } catch { if (!r.headersSent) r.writeHead(404); r.end(); }
  }).listen(0, "127.0.0.1");
  await new Promise((r) => srv.once("listening", r)); return srv;
}
async function open(srv, timing) {
  let chromium; try { ({ chromium } = await import("playwright")); } catch { die("Playwright is missing. Run: npm install, then npx playwright install chromium"); }
  const args = ["--enable-gpu", "--ignore-gpu-blocklist", "--force-color-profile=srgb", ...(process.platform === "darwin" ? ["--use-angle=metal"] : ["--enable-unsafe-swiftshader"])];
  const b = await chromium.launch({ args }), p = await b.newPage({ viewport: { width: 1080, height: 1920 } }), errors = [];
  p.on("pageerror", (e) => errors.push(e.message + "\n" + (e.stack || "").split("\n").slice(1, 4).join("\n")));
  p.on("console", (m) => m.type() === "error" && !/404/.test(m.text()) && errors.push(m.text()));
  await p.addInitScript(() => addEventListener("webglcontextlost", () => { window.__lost = true; }, true));
  await p.route("**/*", (r) => new URL(r.request().url()).hostname === "127.0.0.1" || /^(data|blob):/.test(r.request().url()) ? r.continue() : r.abort());   // nothing is loaded from the internet
  await p.goto(`http://127.0.0.1:${srv.address().port}/`, { waitUntil: "networkidle" });
  try { await p.waitForFunction(() => window.__built === true && window.renderShot, null, { timeout: 60000 }); } catch { die(`the ${style} page did not start\n${errors.join("\n")}`); }
  await p.evaluate(([t, s]) => { window.__T = t; window.__STYLE = s; }, [timing, style]);
  await p.addScriptTag({ url: "/engine/overlay.js" }); await p.evaluate(() => window.__overlayReady);
  const go = async (t, mode) => {
    const lost = await p.evaluate(([t, m]) => new Promise((ok, no) => { try { window.seekStory(t, m); } catch (e) { no(e); } requestAnimationFrame(() => ok(window.__lost)); }), [t, mode]).catch((e) => die(`at ${t.toFixed(2)} s: ${e.message.split("\n").slice(0, 4).join("\n")}`));
    if (lost) die("the graphics context was lost: run again with fewer --workers"); if (errors.length) die(errors.join("\n"));
  };
  return { b, p, go };
}
const timingOf = async () => { if (!existsSync(join(OUT, "timing.json"))) await time(); return JSON.parse(await readFile(join(OUT, "timing.json"), "utf8")); };
async function time() { await mkdir(OUT, { recursive: true }); process.stdout.write(run(PY, [join(ROOT, "scripts/voice.py"), DIR]).stdout); }

async function sheet(times, name, cols) {
  const T = await timingOf(), srv = await serve(), { b, p, go } = await open(srv, T), files = [];
  for (const [i, t] of times.entries()) { await go(Math.min(t, T.total - 1e-3)); const f = join(OUT, `f-${name}-${String(i).padStart(2, "0")}.jpg`); await p.screenshot({ path: f, type: "jpeg", quality: 88 }); files.push(f); }
  await b.close(); srv.close();
  const o = join(OUT, `${name}.jpg`);
  run("ffmpeg", ["-v", "error", "-y", "-i", join(OUT, `f-${name}-%02d.jpg`), "-vf", `trim=end_frame=${times.length},scale=320:-1,tile=${cols}x${Math.ceil(times.length / cols)}:padding=4`, "-frames:v", "1", "-q:v", "3", o]);
  console.log(`✓ ${o}\n  seconds, left to right: ${times.map((t) => t.toFixed(2)).join("  ")}`);
}
async function render() {
  const T = await timingOf(), srv = await serve(), N = Math.round(T.total * FPS), W = Math.max(1, +(opt.workers ?? Math.min(4, Math.ceil(cpus().length / 3)))), t0 = Date.now(), part = (w) => `part-${style}-${w}.mp4`;
  await Promise.all(Array.from({ length: W }, async (_, w) => {
    const { b, p, go } = await open(srv, T), from = Math.round(N * w / W), to = Math.round(N * (w + 1) / W);
    const ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "image2pipe", "-framerate", FPS, "-c:v", "mjpeg", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "fast", "-crf", "13", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", join(OUT, part(w))].map(String), { stdio: ["pipe", "inherit", "inherit"] }), done = new Promise((r) => ff.on("close", r));
    for (let i = from; i < to; i++) { await go(i / FPS + 1e-5); const j = await p.screenshot({ type: "jpeg", quality: 95 }); if (!ff.stdin.write(j)) await new Promise((r) => ff.stdin.once("drain", r)); }
    ff.stdin.end(); if (await done) die("ffmpeg could not write the picture"); await b.close();
  }));
  srv.close(); await writeFile(join(OUT, `${style}.txt`), Array.from({ length: W }, (_, w) => `file '${part(w)}'`).join("\n"));
  console.log(`✓ ${N} frames in ${((Date.now() - t0) / 1000).toFixed(0)} s`); process.stdout.write(run(PY, [join(ROOT, "scripts/mix.py"), DIR, style]).stdout);
  const o = join(DIR, `${style}.mp4`);
  run("ffmpeg", ["-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", join(OUT, `${style}.txt`), "-i", join(OUT, `mix-${style}.wav`), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-profile:v", "high", "-preset", "medium", "-crf", "17", "-maxrate", "14M", "-bufsize", "28M", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", "-shortest", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", o]);
  console.log("✓ " + o);
}
async function check() {
  const f = join(DIR, `${style}.mp4`), T = await timingOf(); if (!existsSync(f)) die(`${f} does not exist yet: render it first`);
  const len = +run("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).stdout, log = run("ffmpeg", ["-hide_banner", "-nostats", "-i", f, "-vf", "freezedetect=n=0.0003:d=0.5,blackdetect=d=0.05", "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"]).stderr, all = (re) => [...log.matchAll(re)].map((m) => m[1]);
  const frozen = all(/freeze_start: ([\d.]+)/g), black = all(/black_start:([\d.]+)/g), loud = all(/I:\s+(-?[\d.]+) LUFS/g).pop(), peak = all(/Peak:\s+(-?[\d.]+) dBFS/g).pop();
  const say = (ok, m) => console.log((ok ? "✓ " : "✗ ") + m);
  say(Math.abs(len - T.total) < .1, `length ${len.toFixed(2)} s, planned ${T.total.toFixed(2)} s`); say(!frozen.length, frozen.length ? `picture stands still at ${frozen.join(", ")} s: move the camera or a character` : "no frozen picture"); say(!black.length, black.length ? `black at ${black.join(", ")} s` : "no black frames"); say(loud > -16 && loud < -12, `loudness ${loud} LUFS (aim for -14)`); say(peak < -.8, `peak ${peak} dB`); if (T.draft) say(false, "still on draft timing: no voice recording found");
}

// ------------------------------------------------------------------ commands
const needs = async (withStyle) => {
  if (!dirArg) die(HELP); if (!existsSync(join(DIR, "story.json"))) die(`${DIR} has no story.json (start one with: new)`); await mkdir(OUT, { recursive: true });
  if (withStyle) { if (!STYLES.includes(style)) die(`style must be one of: ${STYLES.join(", ")}`); if (!existsSync(join(DIR, style + ".js"))) die(`${DIR} has no ${style}.js with the shots`); }
};
if (cmd === "doctor") {
  const v = (n, bin, a, hint) => { const r = spawnSync(bin, a, { encoding: "utf8" }), ok = !r.error && r.status === 0; console.log(`${ok ? "✓" : "✗"} ${n}${ok ? "" : ": " + hint}`); return ok; };
  const ok = [v("Node 18 or newer", process.execPath, ["-e", "process.exit(+process.versions.node.split('.')[0]>=18?0:1)"], "update Node"), v("ffmpeg", "ffmpeg", ["-version"], "install ffmpeg"), v("ffprobe", "ffprobe", ["-version"], "comes with ffmpeg"), v("Python 3 with numpy", PY, ["-c", "import numpy"], "pip install numpy")];
  const three = existsSync(join(ROOT, "node_modules/three/build/three.module.js")); console.log(three ? "✓ three.js" : "✗ three.js: run npm install in " + ROOT); ok.push(three);
  let br = false; try { const { chromium } = await import("playwright"); const b = await chromium.launch(); await b.close(); br = true; } catch { } console.log(br ? "✓ Playwright browser" : "✗ Playwright browser: npm install, then npx playwright install chromium"); ok.push(br);
  v("stable-ts, for exact word timing (optional)", PY, ["-c", "import stable_whisper"], "pip install stable-ts. Without it, captions follow the phrases but words are estimated");
  process.exit(ok.every(Boolean) ? 0 : 1);
} else if (cmd === "new") {
  if (!dirArg) die(HELP); if (existsSync(DIR) && (await readdir(DIR)).length) die(`${DIR} is not empty`); await cp(join(ROOT, "templates/starter"), DIR, { recursive: true }); console.log(`✓ ${DIR}: a working three-shot story. Edit story.json and the scene files.`);
} else if (cmd === "time") { await needs(); await time(); }
else if (cmd === "frames") { await needs(true); const T = await timingOf(); await sheet(extra ? extra.split(",").map(Number) : T.shots.flatMap((s) => [.12, .5, .9].map((k) => s.cut + (s.next - s.cut) * k)), `frames-${style}`, 6); }
else if (cmd === "shot") { await needs(true); const T = await timingOf(), s = T.shots[+extra - 1]; if (!s) die(`there is no shot ${extra}`); await sheet(Array.from({ length: 12 }, (_, i) => s.cut + (s.next - s.cut) * (i + .02) / 12), `shot-${style}-${extra}`, 6); }
else if (cmd === "render") { await needs(true); await render(); }
else if (cmd === "check") { await needs(true); await check(); }
else if (cmd === "cover") { await needs(true); const T = await timingOf(), srv = await serve(), { b, p, go } = await open(srv, T), o = join(DIR, `cover-${style}.jpg`); await go(+(extra ?? 1), "cover"); await p.screenshot({ path: o, type: "jpeg", quality: 93 }); await b.close(); srv.close(); console.log("✓ " + o); }
else { console.log(HELP); process.exit(cmd ? 1 : 0); }
