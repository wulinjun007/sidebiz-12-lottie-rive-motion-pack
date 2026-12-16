// t6：同屏实例数压力测试：12 / 48 / 120 / 240 个动画同时循环播放（lottie-web svg 与 canvas），测 2 秒内的帧率与长任务
import { chromium } from 'playwright-core';
import { readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const req = createRequire(import.meta.url);
const LW = readFileSync(req.resolve('lottie-web/build/player/lottie.min.js'), 'utf8');
const man = JSON.parse(readFileSync('../pack/manifest.json', 'utf8'));
const DATA = man.items.map(it => JSON.parse(readFileSync('../pack/' + it.file, 'utf8')));
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const runs = [];
for (const renderer of ['svg', 'canvas']) for (const n of [12, 48, 120, 240]) {
  const p = await b.newPage({ viewport: { width: 1280, height: 900 } });
  await p.setContent('<div id="g" style="display:flex;flex-wrap:wrap"></div>'); await p.addScriptTag({ content: LW });
  const r = await p.evaluate(async ({ DATA, n, renderer }) => {
    const g = document.getElementById('g'); const anims = [];
    const t0 = performance.now();
    for (let i = 0; i < n; i++) { const d = document.createElement('div'); d.style.cssText = 'width:64px;height:64px'; g.appendChild(d);
      anims.push(lottie.loadAnimation({ container: d, renderer, loop: true, autoplay: true, animationData: DATA[i % DATA.length] })); }
    const initMs = performance.now() - t0;
    let long = 0; try { new PerformanceObserver(l => { long += l.getEntries().length; }).observe({ entryTypes: ['longtask'] }); } catch (e) {}
    await new Promise(r => setTimeout(r, 500));
    let frames = 0; const s = performance.now(); await new Promise(r => { const f = () => { frames++; performance.now() - s < 2000 ? requestAnimationFrame(f) : r(); }; requestAnimationFrame(f); });
    const fps = frames / ((performance.now() - s) / 1000);
    const heap = performance.memory ? Math.round(performance.memory.usedJSHeapSize / 1048576) : null;
    anims.forEach(a => a.destroy());
    return { initMs: +initMs.toFixed(1), fps: +fps.toFixed(1), longTasks: long, heapMB: heap };
  }, { DATA, n, renderer });
  runs.push(Object.assign({ renderer, n }, r)); await p.close();
}
await b.close();
writeFileSync('t6_out.json', JSON.stringify({ note: '无头 Chrome、本机单次；帧率上限受无头模式影响，只看相对变化', runs }, null, 1));
console.log(runs.map(r => [r.renderer, r.n, r.initMs, r.fps, r.longTasks, r.heapMB].join(' ')).join('\n'));
