#!/usr/bin/env node
// Renders Katachi Mosh as frame-exact VJ loops.
//
//   node render/render.js                 all clips, H.264 .mp4
//   node render/render.js --hap           all clips, HAP .mov (VDMX / Resolume)
//   node render/render.js melt bloom      only clips whose name contains a word
//   node render/render.js --list          print the clip names
//
// Needs Node with Playwright (Chromium) and ffmpeg on the PATH. Every clip is
// 32 beats at 120 BPM (16 s, 960 frames at 60 fps), drawn at 960x540 and
// doubled to 1920x1080 with hard pixels. Clips start on a clean keyframe, so
// the loop point reads as a cut on the downbeat.
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

const BPM = 120, FPS = 60, BEATS = 32, W = 960, H = 540;
const SQ = 0, SL = 1, BA = 2, FR = 3, RI = 4, SH = 5;
const FLOW = { block: 1, resid: .4, chroma: .35, drift: .55, dct: .15 }; // melt and smear over noise

// A score is a list of [beat, method, ...args] calls on window.katachi.
const score = fn => { const ev = []; fn((beat, ...call) => ev.push([beat, ...call])); return ev; };
const drop = (at, beat, scene, inv = false) => { at(beat, 'mosh', 1); at(beat, 'cut', scene, inv); };
const clean = (at, beat, scene, inv = false) => { at(beat, 'freeze', 0); at(beat, 'mosh', 0, 1); at(beat, 'cut', scene, inv); };

// one bar each: clean scene A, keyframe dropped into scene B halfway through
const drops = (pairs, freezeBars = []) => score(at => pairs.forEach(([a, b, when = 2], bar) => {
  if (bar) clean(at, bar*4, a);
  drop(at, bar*4 + when, b);
  if (freezeBars.includes(bar)) at(bar*4 + 3.5, 'freeze', 1);
}));
// mosh held for the whole clip, a cut every `every` beats
const melt = (scenes, every, freezes = []) => score(at => {
  at(1, 'mosh', 1);
  scenes.forEach((s, i) => at((i + 1)*every, 'cut', s, false));
  for (const [on, off] of freezes) { at(on, 'freeze', 1); at(off, 'freeze', 0); }
});

const CLIPS = [
  ...['squares', 'slabs', 'bars', 'frames', 'rings', 'shards'].map((n, i) =>
    ({ name: `clean_${n}`, seed: 11 + i, scene: i, score: [] })),

  { name: 'drop_mono', mono: true, seed: 101, scene: SQ, P: { chroma: 0 },
    score: drops([[SQ, SL], [SL, SQ, 3], [SQ, FR], [FR, SL, 2.5], [SL, SH], [SH, SQ, 3], [SQ, SL], [SL, FR, 1]], [0, 3, 7]) },
  { name: 'drop_colour', seed: 102, scene: BA, P: { chroma: .6 },
    score: drops([[BA, FR], [FR, BA, 3], [BA, SQ], [SQ, BA, 2.5], [BA, RI], [RI, BA, 3], [BA, SL], [SL, BA, 1]], [1, 4, 7]) },
  { name: 'melt_mono', mono: true, seed: 103, scene: SQ, P: { chroma: 0, resid: .25, drift: .7 },
    score: melt([SL, SQ, FR, SL, SH, SQ, SL], 4, [[14, 16], [30, 32]]) },
  { name: 'melt_colour', seed: 104, scene: BA, P: { chroma: .7, resid: .3, drift: .6 },
    score: melt([FR, BA, SL, BA, RI, BA, FR], 4, [[6, 8], [22, 24]]) },
  { name: 'smear_bars', seed: 105, scene: BA, P: { chroma: .5, resid: .2, drift: .8 },
    score: melt([BA, BA, BA], 8, [[4, 8], [12, 16], [20, 24], [28, 32]]) },
  { name: 'bloom_rings', seed: 106, scene: RI, P: { chroma: .3, resid: .3 },
    score: score(at => { for (let b = 0; b < 32; b += 8) {
      if (b) clean(at, b, RI); drop(at, b + 2, SQ); at(b + 4, 'cut', RI, false); at(b + 6, 'cut', SL, false); at(b + 7, 'freeze', 1);
    } }) },
  { name: 'drag_pure', seed: 107, scene: FR, P: { chroma: .2, resid: 0, drift: .9, dct: 0 },
    score: melt([SL, FR, SH], 8, [[4, 8], [12, 16], [20, 24], [28, 32]]) },
  { name: 'stutter_mono', mono: true, seed: 108, scene: SQ, P: { chroma: 0, resid: .5 },
    score: score(at => { for (let b = 0; b < 32; b++) {
      drop(at, b, [SL, SQ, FR, SQ][b % 4]); at(b + .5, 'mosh', 0, 1);
    } }) },
  { name: 'forms_over', seed: 109, scene: SL, mask: 1, P: { chroma: .45, resid: .3, drift: .7 },
    score: melt([SH, SQ, FR, SL, SH, SQ, RI, SL, SH, SQ, FR, SL, SH, SQ, SL], 2, [[14, 16], [30, 32]]) },
  { name: 'window_cuts', seed: 110, scene: SQ, mask: 2, P: { chroma: .5, resid: .3, drift: .7 },
    score: score(at => { const s = [SL, BA, SH, SQ, FR, RI, SL, SQ];
      for (let i = 0; i < 16; i++) { if (i) at(i*2, 'mosh', 0, 1); drop(at, i*2 + .5, s[i % 8]); }
    }) },
];

async function render(page, clip, outDir, hap) {
  const frames = BEATS*FPS*60/BPM, perBeat = FPS*60/BPM;
  const byFrame = new Map();
  for (const [beat, ...call] of clip.score) {
    const f = Math.round(beat*perBeat);
    if (f < frames) byFrame.set(f, [...(byFrame.get(f) || []), call]);
  }
  const out = path.join(outDir, `katachi_${clip.name}.${hap ? 'mov' : 'mp4'}`);
  const codec = hap ? ['-c:v', 'hap', '-format', 'hap', '-chunks', '4']
    : ['-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-g', '30', '-bf', '0', '-pix_fmt', 'yuv420p', '-movflags', '+faststart'];
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'png', '-i', '-',
    '-vf', `scale=${W*2}:${H*2}:flags=neighbor:out_color_matrix=bt709`, '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
    ...codec, out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const done = new Promise((res, rej) => ff.on('close', c => c ? rej(new Error(`ffmpeg exited ${c}`)) : res()));

  await page.evaluate(o => window.katachi.begin(o),
    { w: W, h: H, seed: clip.seed, bpm: BPM, scene: clip.scene, inv: false, mask: clip.mask || 0, mono: !!clip.mono, P: { ...FLOW, ...clip.P } });
  for (let f = 0; f < frames; f++) {
    const url = await page.evaluate(calls => {
      for (const [m, ...a] of calls) window.katachi[m](...a);
      return window.katachi.frame();
    }, byFrame.get(f) || []);
    const buf = Buffer.from(url.slice(url.indexOf(',') + 1), 'base64');
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await done;
  return out;
}

(async () => {
  const args = process.argv.slice(2), hap = args.includes('--hap');
  const words = args.filter(a => !a.startsWith('--'));
  const clips = CLIPS.filter(c => !words.length || words.some(w => c.name.includes(w)));
  if (args.includes('--list')) { console.log(CLIPS.map(c => c.name).join('\n')); return; }
  const outDir = path.join(__dirname, '..', 'clips');
  fs.mkdirSync(outDir, { recursive: true });
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  page.on('pageerror', e => { console.error(e); process.exit(1); });
  await page.goto('file://' + path.join(__dirname, '..', 'index.html'));
  await page.waitForFunction(() => window.katachi);
  for (const clip of clips) {
    const t = Date.now();
    const out = await render(page, clip, outDir, hap);
    console.log(`${path.basename(out)}  ${(fs.statSync(out).size/1e6).toFixed(1)} MB  ${((Date.now() - t)/1000).toFixed(0)} s`);
  }
  await browser.close();
})();
