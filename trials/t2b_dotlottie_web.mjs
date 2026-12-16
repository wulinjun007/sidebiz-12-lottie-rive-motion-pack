// t2b：dotlottie-web（Rust+WASM 播放器）在本机 Chrome 加载 t2a 生成的 .lottie：读回动画列表/帧数/标记，驱动布尔状态机，切换主题并取像素
import { chromium } from 'playwright-core';
import { readFileSync, writeFileSync } from 'node:fs';
const BASE = 'http://127.0.0.1:8812/';
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const p = await b.newPage({ viewport: { width: 400, height: 400 } });
const errs = []; p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
await p.goto(BASE + 'out/');
await p.setContent('<canvas id="cv" width="240" height="240" style="width:240px;height:240px"></canvas>');
const res = await p.evaluate(async (BASE) => {
  const { DotLottie } = await import(BASE + 'node_modules/@lottiefiles/dotlottie-web/dist/index.js');
  DotLottie.setWasmUrl(BASE + 'node_modules/@lottiefiles/dotlottie-web/dist/dotlottie-player.wasm');
  const t0 = performance.now();
  const dl = new DotLottie({ canvas: document.getElementById('cv'), src: BASE + 'out/mp12-demo.lottie', autoplay: false, loop: false });
  await new Promise((ok, no) => { dl.addEventListener('load', ok); dl.addEventListener('loadError', e => no(new Error('loadError ' + JSON.stringify(e)))); setTimeout(() => no(new Error('timeout')), 15000); });
  const loadMs = +(performance.now() - t0).toFixed(1);
  const wait = ms => new Promise(r => setTimeout(r, ms));
  const out = { loadMs, animations: (dl.manifest && dl.manifest.animations || []).map(a => a.id), themes: (dl.manifest && dl.manifest.themes || []).map(t => t.id), stateMachines: (dl.manifest && dl.manifest.stateMachines || []).map(s => s.id), totalFrames: dl.totalFrames, markers: (dl.markers() || []).map(m => m.name) };
  out.smLoad = dl.stateMachineLoad('toggle-sm'); out.smStart = dl.stateMachineStart();
  await wait(500); out.s0 = [dl.stateMachineGetCurrentState(), Math.round(dl.currentFrame)];
  dl.stateMachineSetBooleanInput('isOn', true); await wait(600); out.s1 = [dl.stateMachineGetCurrentState(), Math.round(dl.currentFrame), dl.stateMachineGetBooleanInput('isOn')];
  dl.stateMachineSetBooleanInput('isOn', false); await wait(600); out.s2 = [dl.stateMachineGetCurrentState(), Math.round(dl.currentFrame)];
  dl.stateMachinePostClickEvent(120, 120); await wait(600); out.s3click = [dl.stateMachineGetCurrentState(), dl.stateMachineGetBooleanInput('isOn')];
  dl.stateMachineStop();
  // 主题：心形中心像素
  dl.loadAnimation('like'); await wait(400); dl.setFrame(30); await wait(200);
  const px = () => { const c = document.getElementById('cv'); const g = document.createElement('canvas'); g.width = c.width; g.height = c.height; const x = g.getContext('2d'); x.drawImage(c, 0, 0); return [...x.getImageData(120, 115, 1, 1).data]; };
  out.heartDefault = px(); out.setTheme = dl.setTheme('night'); dl.setFrame(30); await wait(300); out.heartNight = px();
  return out;
}, BASE);
await b.close();
const out = Object.assign({ dotlottie_web: JSON.parse(readFileSync('node_modules/@lottiefiles/dotlottie-web/package.json', 'utf8')).version, errors: errs }, res);
writeFileSync('t2b_out.json', JSON.stringify(out, null, 1));
console.log(JSON.stringify(out));
