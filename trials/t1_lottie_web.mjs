// t1：lottie-web 5.13 在本机 Chrome 里逐个加载 12 个素材：读回帧数/标记、逐帧哈希、标记段播放、主题换色、导出中间帧 PNG（给 t3 对照）
import { chromium } from 'playwright-core';
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { createRequire } from 'node:module';
const req = createRequire(import.meta.url);
const LW = readFileSync(req.resolve('lottie-web/build/player/lottie.min.js'), 'utf8');
const RC = readFileSync('../pack/recolor.js', 'utf8');
const man = JSON.parse(readFileSync('../pack/manifest.json', 'utf8'));
mkdirSync('out', { recursive: true });
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const p = await b.newPage({ viewport: { width: 400, height: 400 } });
const errs = []; p.on('pageerror', e => errs.push(String(e)));
await p.setContent('<div id="s" style="width:240px;height:240px"></div><div id="c" style="width:240px;height:240px"></div>');
await p.addScriptTag({ content: LW }); await p.addScriptTag({ content: RC });
const rows = [];
for (const it of man.items) {
  const data = JSON.parse(readFileSync('../pack/' + it.file, 'utf8'));
  const r = await p.evaluate(async ({ data, it }) => {
    const h = s => { let x = 0; for (let i = 0; i < s.length; i++) x = (x * 31 + s.charCodeAt(i)) | 0; return (x >>> 0).toString(16); };
    const s = document.getElementById('s'); s.innerHTML = '';
    const a = lottie.loadAnimation({ container: s, renderer: 'svg', loop: false, autoplay: false, animationData: data });
    await new Promise(r => a.isLoaded ? r() : a.addEventListener('DOMLoaded', r));
    const tf0 = a.totalFrames; const hashes = new Set(); const t0 = performance.now(); const N = 12;
    for (let k = 0; k < N; k++) { a.goToAndStop(Math.floor(k / (N - 1) * (a.totalFrames - 1)), true); hashes.add(h(s.innerHTML)); }
    const perFrame = (performance.now() - t0) / N;
    const markers = (a.markers || []).map(m => m.payload ? m.payload.name : m.name);
    let seg = null;
    if (markers.length) { const m0 = a.markers[0]; a.setSpeed(4); a.playSegments([m0.time, m0.time + m0.duration], true);
      await new Promise(r => setTimeout(r, Math.ceil(m0.duration / 60 * 1000 / 4) + 300)); seg = { marker: markers[0], end: Math.round(a.currentFrame + a.firstFrame), expect: m0.time + m0.duration }; }
    a.destroy();
    // 主题换色：座舱夜间
    const themed = MP12.recolor(data, MP12.THEMES['座舱夜间']);
    s.innerHTML = ''; const a2 = lottie.loadAnimation({ container: s, renderer: 'svg', loop: false, autoplay: false, animationData: themed });
    await new Promise(r => a2.isLoaded ? r() : a2.addEventListener('DOMLoaded', r)); a2.goToAndStop(a2.totalFrames - 1, true);
    const fills = [...new Set([...s.querySelectorAll('[fill],[stroke]')].flatMap(e => [e.getAttribute('fill'), e.getAttribute('stroke')]).filter(x => x && x !== 'none'))];
    a2.destroy();
    // 画布渲染中间帧 → PNG
    const c = document.getElementById('c'); c.innerHTML = '';
    const a3 = lottie.loadAnimation({ container: c, renderer: 'canvas', loop: false, autoplay: false, animationData: data, rendererSettings: { clearCanvas: true } });
    await new Promise(r => a3.isLoaded ? r() : a3.addEventListener('DOMLoaded', r));
    const fr = Math.floor((a3.totalFrames - 1) / 2); a3.goToAndStop(fr, true);
    const png = c.querySelector('canvas').toDataURL('image/png'); a3.destroy();
    return { totalFrames: tf0, markers, distinct: hashes.size, perFrame: +perFrame.toFixed(2), seg, themedColors: fills, midFrame: fr, png };
  }, { data, it });
  writeFileSync('out/lw-' + it.id + '.png', Buffer.from(r.png.split(',')[1], 'base64')); delete r.png;
  rows.push(Object.assign({ id: it.id, expectFrames: it.frames }, r));
}
await b.close();
const out = { lottie_web: JSON.parse(readFileSync(req.resolve('lottie-web/package.json'), 'utf8')).version, page_errors: errs.length, errs, items: rows,
  frames_match: rows.filter(r => r.totalFrames === r.expectFrames).length, animated: rows.filter(r => r.distinct > 1).length,
  segments_ok: rows.filter(r => r.seg && Math.abs(r.seg.end - r.seg.expect) <= 1).length, segments_total: rows.filter(r => r.seg).length };
writeFileSync('t1_out.json', JSON.stringify(out, null, 1));
console.log(JSON.stringify({ v: out.lottie_web, errs: out.page_errors, frames_match: out.frames_match, animated: out.animated, seg: out.segments_ok + '/' + out.segments_total }));
console.log(rows.map(r => r.id + ' ' + r.distinct + ' ' + r.perFrame + 'ms ' + JSON.stringify(r.seg) + ' ' + r.themedColors.join(',')).join('\n'));
