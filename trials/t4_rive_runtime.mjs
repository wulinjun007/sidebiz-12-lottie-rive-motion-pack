// t4：Rive 运行时 @rive-app/canvas 在本机 Chrome 加载 Rive 官方文档示例 vehicles.riv，读回画板、状态机与输入类型，并驱动一个输入
// 说明：.riv 只能用 Rive 编辑器制作，本包没有自制 .riv；示例文件只用于运行时测试，不随素材包分发
import { chromium } from 'playwright-core';
import { readFileSync, writeFileSync } from 'node:fs';
const BASE = 'http://127.0.0.1:8812/';
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const p = await b.newPage({ viewport: { width: 500, height: 400 } });
const errs = []; p.on('pageerror', e => errs.push(String(e)));
await p.goto(BASE + 'out/');
await p.setContent('<canvas id="cv" width="400" height="300"></canvas>');
await p.addScriptTag({ url: BASE + 'node_modules/@rive-app/canvas/rive.js' });
const res = await p.evaluate(async (BASE) => {
  rive.RuntimeLoader.setWasmUrl(BASE + 'node_modules/@rive-app/canvas/rive.wasm');
  const t0 = performance.now();
  let r;
  await new Promise((ok, no) => { r = new rive.Rive({ src: BASE + 'out/vehicles.riv', canvas: document.getElementById('cv'), autoplay: true, onLoad: ok, onLoadError: e => no(new Error(String(e))) }); setTimeout(() => no(new Error('timeout')), 15000); });
  const loadMs = +(performance.now() - t0).toFixed(1);
  const sms = r.stateMachineNames || [];
  const T = { 56: 'Number', 59: 'Boolean', 58: 'Trigger' };
  const out = { loadMs, artboard: r.activeArtboard, animations: r.animationNames, stateMachines: sms, inputs: {} };
  if (sms.length) { r.play(sms[0]); await new Promise(x => setTimeout(x, 300));
    for (const n of sms) out.inputs[n] = (r.stateMachineInputs(n) || []).map(i => ({ name: i.name, type: T[i.type] || i.type, value: i.value }));
    const ins = r.stateMachineInputs(sms[0]) || [];
    const t = ins.find(i => i.type === 58), bo = ins.find(i => i.type === 59), nu = ins.find(i => i.type === 56);
    if (t) { t.fire(); out.fired = t.name; } if (bo) { bo.value = !bo.value; out.boolSet = [bo.name, bo.value]; } if (nu) { nu.value = 1; out.numSet = [nu.name, nu.value]; }
    await new Promise(x => setTimeout(x, 500)); out.playingSM = r.playingStateMachineNames;
  }
  r.cleanup();
  return out;
}, BASE);
await b.close();
const out = Object.assign({ rive_canvas: JSON.parse(readFileSync('node_modules/@rive-app/canvas/package.json', 'utf8')).version, file: 'https://cdn.rive.app/animations/vehicles.riv', errors: errs }, res);
writeFileSync('t4_out.json', JSON.stringify(out, null, 1));
console.log(JSON.stringify(out));
