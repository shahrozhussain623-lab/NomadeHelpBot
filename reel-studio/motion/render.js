#!/usr/bin/env node
/*
 * HTML animation -> video (free; cloud Chromium + ffmpeg, nothing on the laptop).
 *
 *   node render.js <template.html> <out.mov|out.mp4|out.png> [--w 1080 --h 1920 --fps 30 --dur 3]
 *                  [--params '{"text":"3 GALTIYAN","color":"#FFD400"}']
 *
 * .mov  -> transparent background (PNG codec, alpha) — overlay it on the reel as an animation.
 * .mp4  -> solid background — use as a full-screen B-roll / intro / outro.
 *
 * Template contract: the page defines window.seek(t) (t in seconds) that draws the frame for t,
 * and reads window.PARAMS (plus window.W / window.H) for its text, colours, model url, etc.
 * seek(t) may return a Promise (3D scenes waiting for a model).
 */
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');

function arg(name, def) {
  const i = process.argv.indexOf(`--${name}`);
  return i > -1 ? process.argv[i + 1] : def;
}

(async () => {
  const [tpl, out] = process.argv.slice(2);
  if (!tpl || !out) {
    console.error('usage: node render.js <template.html> <out.mov|out.mp4> [--w --h --fps --dur --params]');
    process.exit(1);
  }
  const W = +arg('w', 1080), H = +arg('h', 1920), FPS = +arg('fps', 30), DUR = +arg('dur', 3);
  const pf = arg('params-file', '');
  const params = pf ? JSON.parse(require('fs').readFileSync(pf, 'utf8')) : JSON.parse(arg('params', '{}'));
  const alpha = out.toLowerCase().endsWith('.mov');
  const still = /\.(png|jpg|jpeg)$/i.test(out);

  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--allow-file-access-from-files'] });
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  await page.addInitScript(([p, w, h]) => { window.PARAMS = p; window.W = w; window.H = h; }, [params, W, H]);
  page.on('pageerror', (e) => console.error('page error:', e.message));
  page.on('console', (m) => m.type() === 'error' && console.error('page console:', m.text()));
  await page.goto('file://' + path.resolve(tpl));
  await page.waitForFunction(() => typeof window.seek === 'function' && window.READY !== false, null, { timeout: 60000 });
  await page.evaluate(() => document.fonts && document.fonts.ready);
  if (still) {  // single image: profile pic, post, thumbnail
    await page.evaluate((t) => window.seek(t), DUR);
    await page.screenshot({ path: out, type: out.toLowerCase().endsWith('.png') ? 'png' : 'jpeg', omitBackground: out.toLowerCase().endsWith('.png') });
    await browser.close();
    console.log(JSON.stringify({ out, w: W, h: H, still: true }));
    return;
  }

  const enc = alpha
    ? ['-c:v', 'png', '-pix_fmt', 'rgba']
    : ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18'];
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(FPS),
    '-i', '-', ...enc, '-r', String(FPS), out], { stdio: ['pipe', 'inherit', 'inherit'] });

  const frames = Math.round(DUR * FPS);
  for (let f = 0; f < frames; f++) {
    await page.evaluate((t) => window.seek(t), f / FPS);
    const png = await page.screenshot({ type: 'png', omitBackground: alpha });
    if (!ff.stdin.write(png)) await new Promise((r) => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await new Promise((r) => ff.on('close', r));
  await browser.close();
  console.log(JSON.stringify({ out, frames, w: W, h: H, alpha }));
})().catch((e) => { console.error(e); process.exit(1); });
