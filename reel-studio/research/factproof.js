#!/usr/bin/env node
/*
 * Fact proof from a website — cloud Chromium only, nothing on the user's devices.
 *
 *   node factproof.js <url> "<exact text on the page>" <out_dir> [--w 1080 --h 1920] [--secs 6]
 *
 * Makes:  <out_dir>/proof.png       screenshot with the fact highlighted (yellow marker + box)
 *         <out_dir>/proof_zoom.png  close crop around the highlight
 *         <out_dir>/proof.mp4       screen recording: page opens, scrolls to the fact, highlight
 *                                   draws in, slow zoom — ready to drop in as B-roll
 *         <out_dir>/proof.json      url, page title, time captured, matched text (for the credit line)
 */
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs'), path = require('path');

const arg = (n, d) => { const i = process.argv.indexOf(`--${n}`); return i > -1 ? process.argv[i + 1] : d; };
const [url, fact, outDir] = process.argv.slice(2);
if (!url || !fact || !outDir) { console.error('usage: node factproof.js <url> "<text>" <out_dir>'); process.exit(1); }
const W = +arg('w', 1080), H = +arg('h', 1920), SECS = +arg('secs', 6);
fs.mkdirSync(outDir, { recursive: true });

const HIGHLIGHT = (needle) => {
  // find the text node(s) containing the needle (case/space-insensitive) and wrap it in <mark>
  const norm = (s) => s.replace(/\s+/g, ' ').toLowerCase();
  const want = norm(needle);
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let node;
  while ((node = walker.nextNode())) {
    const t = node.nodeValue, i = norm(t).indexOf(want.slice(0, Math.min(want.length, 60)));
    if (i < 0 || !node.parentElement || node.parentElement.closest('script,style')) continue;
    const range = document.createRange();
    // map normalised index back (good enough when the text node has normal spacing)
    const start = t.toLowerCase().indexOf(needle.toLowerCase().slice(0, 30)) > -1
      ? t.toLowerCase().indexOf(needle.toLowerCase().slice(0, 30)) : i;
    range.setStart(node, start);
    range.setEnd(node, Math.min(t.length, start + needle.length));
    const mark = document.createElement('mark');
    mark.id = '__fact';
    mark.style.cssText = 'background:linear-gradient(90deg,#ffe600 0,#ffe600 0) no-repeat;background-size:0% 100%;' +
      'color:inherit;padding:2px 0;outline:4px solid rgba(255,40,40,0);border-radius:4px;transition:none';
    try { range.surroundContents(mark); } catch (e) { node.parentElement.id = '__fact'; }
    return true;
  }
  return false;
};

(async () => {
  const browser = await chromium.launch();
  // Portrait = phone layout with big readable text (CSS 432 px wide, 2.5x pixels); landscape = desktop.
  const portrait = H > W, scale = portrait ? W / 432 : 1;
  const ctx = await browser.newContext({
    viewport: { width: Math.round(W / scale), height: Math.round(H / scale) }, deviceScaleFactor: scale,
    isMobile: portrait, hasTouch: portrait, locale: 'en-US',
    userAgent: portrait
      ? 'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Mobile Safari/537.36'
      : 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36',
  });
  const page = await ctx.newPage();
  await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 60000 });
  await page.waitForTimeout(2500);
  // close common cookie banners
  for (const label of ['Accept all', 'Accept', 'I agree', 'Agree', 'Got it', 'OK']) {
    const b = page.getByRole('button', { name: label, exact: true });
    if (await b.count().catch(() => 0)) { await b.first().click({ timeout: 1500 }).catch(() => {}); break; }
  }
  // remove pop-ups, donation/cookie banners and sticky overlays that cover the page
  await page.evaluate(() => {
    const vw = innerWidth, vh = innerHeight;
    for (const el of document.querySelectorAll('body *')) {
      const cs = getComputedStyle(el);
      if (cs.position !== 'fixed' && cs.position !== 'sticky') continue;
      const r = el.getBoundingClientRect();
      if (r.width * r.height > vw * vh * 0.12) el.remove();
    }
    document.querySelectorAll('#siteNotice,.frb,.cn-fundraising,[id*="cookie" i],[class*="cookie" i],[class*="consent" i]').forEach((e) => e.remove());
    document.documentElement.style.overflow = 'auto'; document.body.style.overflow = 'auto';
  });
  const found = await page.evaluate(HIGHLIGHT, fact);
  const title = await page.title();
  // Screen recording built from crisp screenshots (15 fps -> 30 fps): page top, smooth scroll to
  // the fact, marker draws in, red box, hold.
  const FPS = 15, mp4 = path.join(outDir, 'proof.mp4');
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-',
    '-vf', `fps=30,scale=${W}:${H},zoompan=z='min(1+0.0012*on,1.10)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=${W}x${H}:fps=30`,
    '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', mp4], { stdio: ['pipe', 'inherit', 'inherit'] });
  const shot = async (n = 1) => { const b = await page.screenshot({ type: 'jpeg', quality: 92 });
    for (let i = 0; i < n; i++) if (!ff.stdin.write(b)) await new Promise((r) => ff.stdin.once('drain', r)); };
  await shot(FPS);                                   // 1 s on the page top
  if (found) {
    const target = await page.evaluate(() => { const r = document.getElementById('__fact').getBoundingClientRect();
      return Math.max(0, r.top + scrollY - innerHeight * 0.45); });
    const from = await page.evaluate(() => scrollY), steps = 22;
    for (let i = 1; i <= steps; i++) {               // eased scroll
      const k = 0.5 - Math.cos(Math.PI * i / steps) / 2;
      await page.evaluate((y) => window.scrollTo(0, y), from + (target - from) * k); await shot();
    }
    for (let p = 0; p <= 100; p += 8) {              // marker draws in
      await page.evaluate((p) => { document.getElementById('__fact').style.backgroundSize = p + '% 100%'; }, p); await shot();
    }
    await page.evaluate(() => { document.getElementById('__fact').style.outlineColor = 'rgba(255,40,40,.9)'; });
  }
  await shot(Math.round(FPS * Math.max(1.5, SECS - 3)));  // hold
  ff.stdin.end(); await new Promise((r) => ff.on('close', r));
  await page.screenshot({ path: path.join(outDir, 'proof.png') });
  if (found) {
    const box = await page.locator('#__fact').boundingBox();
    if (box) {
      const vw = page.viewportSize().width, vh = page.viewportSize().height, pad = 60;
      const x = Math.max(0, box.x - pad), y = Math.max(0, box.y - pad);
      await page.screenshot({ path: path.join(outDir, 'proof_zoom.png'),
        clip: { x, y, width: Math.min(vw - x, box.width + 2 * pad), height: Math.min(vh - y, box.height + 2 * pad) } });
    }
  }
  await ctx.close(); await browser.close();
  const meta = { url, title, captured: new Date().toISOString(), fact, found };
  fs.writeFileSync(path.join(outDir, 'proof.json'), JSON.stringify(meta, null, 2));
  console.log(JSON.stringify(meta));
})().catch((e) => { console.error(e.message); process.exit(1); });
