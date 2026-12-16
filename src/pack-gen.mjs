// 方向 12：用代码生成原创 Lottie 素材包（全部自制，不临摹任何现成动效库）
// 时长取自方向 08 的 motion token：fast 120ms / base 200ms / slow 320ms；60fps
import { writeFileSync, mkdirSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
const FR = 60, F = ms => Math.round(ms / 1000 * FR);
const TOK = { fast: 120, base: 200, slow: 320, hmiFeedbackMax: 300 };
export const SLOTS = { primary: '#2F5BEA', accent: '#FF4F9A', ok: '#1FA971', danger: '#E5484D', ink: '#1E2430', neutral: '#C9CED8', paper: '#FFFFFF' };
const rgb = h => [1, 3, 5].map(i => Math.round(parseInt(h.slice(i, i + 2), 16) / 255 * 1000) / 1000).concat(1);
const EZ = { standard: [0.2, 0, 0, 1], enter: [0, 0, 0.2, 1], exit: [0.4, 0, 1, 1], linear: [0, 0, 1, 1], spring: [0.3, 1.4, 0.5, 1] };
// keyframes: [[frame, value, easeName?], ...]
function anim(kfs) {
  return { a: 1, k: kfs.map(([t, s, e], i) => {
    const v = Array.isArray(s) ? s : [s];
    if (i === kfs.length - 1) return { t, s: v };
    const [x1, y1, x2, y2] = EZ[e || 'standard'];
    return { t, s: v, o: { x: [x1], y: [y1] }, i: { x: [x2], y: [y2] } };
  }) };
}
const st = v => ({ a: 0, k: v });
const val = v => Array.isArray(v) && Array.isArray(v[0]) ? anim(v) : st(v);
const tr = (o = {}) => ({ ty: 'tr', p: val(o.p || [0, 0]), a: val(o.a || [0, 0]), s: val(o.s || [100, 100]), r: val(o.r ?? 0), o: val(o.o ?? 100) });
const col = c => typeof c === 'string' ? st(rgb(SLOTS[c])) : anim(c.map(([t, n, e]) => [t, rgb(SLOTS[n]), e]));
const fl = (c, o = 100) => ({ ty: 'fl', c: col(c), o: val(o), r: 1 });
const sk = (c, w, o = 100) => ({ ty: 'st', c: col(c), o: val(o), w: val(w), lc: 2, lj: 2 });
const el = (size, p = [0, 0]) => ({ ty: 'el', p: val(p), s: val(size) });
const rc = (size, r = 0, p = [0, 0]) => ({ ty: 'rc', p: val(p), s: val(size), r: val(r) });
const tm = (s, e, o = 0) => ({ ty: 'tm', s: val(s), e: val(e), o: val(o), m: 1 });
// 路径：start 点 + 三次贝塞尔段 [c1, c2, end]；或者直线点列
function cub(start, segs, closed) {
  const v = [start], i = [[0, 0]], o = [];
  segs.forEach(([c1, c2, e], k) => { const p = v[v.length - 1]; o.push([c1[0] - p[0], c1[1] - p[1]]); if (closed && k === segs.length - 1) { i[0] = [c2[0] - e[0], c2[1] - e[1]]; } else { v.push(e); i.push([c2[0] - e[0], c2[1] - e[1]]); } });
  if (!closed) o.push([0, 0]);
  return { v, i, o, c: !!closed };
}
const poly = (pts, closed) => ({ v: pts, i: pts.map(() => [0, 0]), o: pts.map(() => [0, 0]), c: !!closed });
const sh = (d) => ({ ty: 'sh', ks: Array.isArray(d) ? anim(d.map(([t, p, e]) => [t, [p], e])) : st(d) });
const gr = (nm, items, t) => ({ ty: 'gr', nm, it: [...items, tr(t)] });
function layer(nm, shapes, o = {}) {
  return { ddd: 0, ind: o.ind || 1, ty: 4, nm, sr: 1, ao: 0, ip: 0, op: o.op, st: 0, bm: 0,
    ks: { o: val(o.o ?? 100), r: val(o.r ?? 0), p: val(o.p || [o.c, o.c, 0]), a: val([0, 0, 0]), s: val(o.s || [100, 100, 100]) }, shapes };
}
function comp(id, meta, layersFn, size = 120) {
  const op = meta.op, c = size / 2;
  const layers = layersFn({ op, c }).map((l, k) => Object.assign(l, { ind: k + 1, op }));
  return { meta: Object.assign({ id, fr: FR, frames: op, ms: Math.round(op / FR * 1000), size }, meta),
    json: { v: '5.12.0', fr: FR, ip: 0, op, w: size, h: size, nm: 'mp12-' + id, ddd: 0, assets: [], markers: (meta.markers || []).map(([cm, tm, dr]) => ({ cm, tm, dr })), layers } };
}
const A = [];
// 1 加载 · 三点
A.push(comp('load-dots', { cat: '加载', name: '三点跳动', op: 60, loop: true, hmi: '停车可用；驾驶中改用静态进度', inputs: [] }, ({ op, c }) => [
  layer('dots', [0, 1, 2].map(k => { const t0 = k * 8; return gr('dot' + k, [el([14, 14]), fl(k === 1 ? 'accent' : 'primary')], { p: [[0, [-22 + k * 22, 0], 'exit'], [t0, [-22 + k * 22, 0], 'exit'], [t0 + 12, [-22 + k * 22, -12], 'enter'], [t0 + 24, [-22 + k * 22, 0], 'linear'], [op, [-22 + k * 22, 0]]] }); }), { c })]));
// 2 加载 · 伸缩圆环（裁剪路径首尾错时）
A.push(comp('load-ring', { cat: '加载', name: '伸缩圆环', op: 72, loop: true, hmi: '停车可用', inputs: [] }, ({ op, c }) => [
  layer('ring', [gr('arc', [el([64, 64]), sk('primary', 8), tm([[0, 0, 'standard'], [24, 0, 'standard'], [op, 100]], [[0, 0, 'standard'], [48, 100, 'linear'], [op, 100]])], {}),
    gr('track', [el([64, 64]), sk('neutral', 8, 45)], {})], { c, r: [[0, 0, 'linear'], [op, 360]] })]));
// 3 成功 · 圆 + 对勾描边
A.push(comp('success-check', { cat: '成功', name: '对勾完成', op: 40, loop: false, hmi: '可用：总时长 667ms，关键反馈在 200ms 内出现', markers: [['in', 0, 40]], inputs: [['trigger', 'show', 'in']] }, ({ op, c }) => [
  layer('check', [gr('tick', [sh(poly([[-17, 1], [-5, 13], [18, -11]], false)), sk('paper', 8), tm(0, [[0, 0], [10, 0, 'standard'], [28, 100]])], {})], { c }),
  layer('disc', [gr('disc', [el([84, 84]), fl('ok')], { s: [[0, [0, 0], 'enter'], [F(TOK.base), [108, 108], 'standard'], [F(TOK.slow), [100, 100]]] })], { c })]));
// 4 失败 · 叉号 + 横向抖动
A.push(comp('error-cross', { cat: '失败', name: '叉号抖动', op: 48, loop: false, hmi: '驾驶中去掉抖动段（只播 0–22 帧）', markers: [['in', 0, 22], ['shake', 22, 26]], inputs: [['trigger', 'show', 'in'], ['trigger', 'shake', 'shake']] }, ({ op, c }) => [
  layer('x', [gr('a', [sh(poly([[-13, -13], [13, 13]])), sk('danger', 7), tm(0, [[0, 0], [8, 0, 'standard'], [18, 100]])], {}),
    gr('b', [sh(poly([[13, -13], [-13, 13]])), sk('danger', 7), tm(0, [[0, 0], [12, 0, 'standard'], [22, 100]])], {}),
    gr('ring', [el([80, 80]), sk('danger', 6), tm(0, [[0, 0, 'standard'], [14, 100]])], {})],
    { c, p: [[0, [c, c, 0]], [22, [c, c, 0], 'standard'], [26, [c - 6, c, 0], 'standard'], [31, [c + 6, c, 0], 'standard'], [36, [c - 4, c, 0], 'standard'], [41, [c + 3, c, 0], 'standard'], [op, [c, c, 0]]] })]));
// 5 空状态 · 空盒子漂浮
A.push(comp('empty-box', { cat: '空状态', name: '空盒子', op: 120, loop: true, hmi: '停车可用；驾驶中用第 0 帧静态图', inputs: [] }, ({ op, c }) => [
  layer('sparks', [0, 1, 2].map(k => gr('s' + k, [el([5, 5]), fl(k === 1 ? 'accent' : 'primary')], { p: [-14 + k * 14, -30], o: [[0, 0], [20 + k * 15, 0, 'enter'], [40 + k * 15, 100, 'exit'], [70 + k * 15, 0], [op, 0]] })), { c, p: [[0, [c, c - 2, 0], 'standard'], [op / 2, [c, c - 8, 0], 'standard'], [op, [c, c - 2, 0]]] }),
  layer('box', [gr('flapL', [sh(poly([[-26, -6], [-38, -16]], false)), sk('ink', 4)], {}), gr('flapR', [sh(poly([[26, -6], [38, -16]], false)), sk('ink', 4)], {}),
    gr('body', [rc([52, 36], 4, [0, 12]), sk('ink', 4), fl('paper')], {})], { c, p: [[0, [c, c + 6, 0], 'standard'], [op / 2, [c, c + 2, 0], 'standard'], [op, [c, c + 6, 0]]] }),
  layer('shadow', [gr('sh', [el([56, 8], [0, 38]), fl('neutral', 70)], { s: [[0, [100, 100], 'standard'], [op / 2, [86, 100], 'standard'], [op, [100, 100]]], a: [0, 38], p: [0, 38] })], { c })]));
// 6 开关 · 布尔输入
const tg = F(TOK.base);
A.push(comp('toggle-switch', { cat: '开关', name: '开关', op: tg * 2, loop: false, hmi: '可用：单次 200ms', markers: [['to-on', 0, tg], ['to-off', tg, tg]], inputs: [['boolean', 'isOn', 'true→to-on / false→to-off']] }, ({ op, c }) => [
  layer('knob', [gr('k', [el([26, 26]), fl('paper')], { p: [[0, [-14, 0], 'standard'], [tg, [14, 0], 'standard'], [op, [-14, 0]]] })], { c }),
  layer('track', [gr('t', [rc([64, 36], 18), fl([[0, 'neutral', 'standard'], [tg, 'primary', 'standard'], [op, 'neutral']])], {})], { c })]));
// 7 点赞 · 心形 + 粒子
const heart = cub([0, 18], [[[-10, 10], [-24, 2], [-24, -8]], [[-24, -17], [-17, -22], [-11, -22]], [[-5, -22], [-1, -18], [0, -14]], [[1, -18], [5, -22], [11, -22]], [[17, -22], [24, -17], [24, -8]], [[24, 2], [10, 10], [0, 18]]], true);
A.push(comp('like-heart', { cat: '点赞', name: '点赞爆开', op: 36, loop: false, hmi: '车机场景一般不用点赞反馈；App 和小程序里可重复点击', markers: [['tap', 0, 36]], inputs: [['trigger', 'tap', 'tap']] }, ({ op, c }) => [
  layer('heart', [gr('h', [sh(heart), fl('accent')], { s: [[0, [100, 100], 'exit'], [5, [78, 78], 'spring'], [16, [118, 118], 'standard'], [24, [100, 100]]] })], { c }),
  layer('burst', Array.from({ length: 6 }, (_, k) => { const a = k / 6 * Math.PI * 2 - Math.PI / 2, x = Math.cos(a), y = Math.sin(a);
    return gr('p' + k, [el([6, 6]), fl(k % 2 ? 'primary' : 'accent')], { p: [[0, [x * 18, y * 18], 'exit'], [8, [x * 18, y * 18], 'enter'], [26, [x * 44, y * 44]]], o: [[0, 0], [8, 0], [10, 100, 'exit'], [26, 0]] }); }), { c })]));
// 8 图标变形 · 菜单 ↔ 关闭
const mc = F(TOK.slow) - 5;
A.push(comp('icon-menu-close', { cat: '图标变形', name: '菜单变关闭', op: mc * 2, loop: false, hmi: '可用', markers: [['to-close', 0, mc], ['to-menu', mc, mc]], inputs: [['boolean', 'isOpen', 'true→to-close / false→to-menu']] }, ({ op, c }) => [
  layer('lines', [
    gr('top', [rc([40, 5], 2.5), fl('ink')], { p: [[0, [0, -12], 'standard'], [mc, [0, 0], 'standard'], [op, [0, -12]]], r: [[0, 0, 'standard'], [mc, 45, 'standard'], [op, 0]] }),
    gr('mid', [rc([40, 5], 2.5), fl('ink')], { s: [[0, [100, 100], 'standard'], [mc, [0, 100], 'standard'], [op, [100, 100]]], o: [[0, 100], [mc, 0], [op, 100]] }),
    gr('bot', [rc([40, 5], 2.5), fl('ink')], { p: [[0, [0, 12], 'standard'], [mc, [0, 0], 'standard'], [op, [0, 12]]], r: [[0, 0, 'standard'], [mc, -45, 'standard'], [op, 0]] })], { c })]));
// 9 图标变形 · 播放 ↔ 暂停（同顶点数路径插值）
const pp = F(TOK.base) + 2;
const L1 = poly([[-10, -14], [2, -7], [2, 7], [-10, 14]], true), R1 = poly([[2, -7], [14, 0], [14, 0], [2, 7]], true);
const L2 = poly([[-12, -14], [-4, -14], [-4, 14], [-12, 14]], true), R2 = poly([[4, -14], [12, -14], [12, 14], [4, 14]], true);
A.push(comp('icon-play-pause', { cat: '图标变形', name: '播放变暂停', op: pp * 2, loop: false, hmi: '可用：媒体控件', markers: [['to-pause', 0, pp], ['to-play', pp, pp]], inputs: [['boolean', 'isPlaying', 'true→to-pause / false→to-play']] }, ({ op, c }) => [
  layer('glyph', [gr('l', [sh([[0, L1, 'standard'], [pp, L2, 'standard'], [op, L1]]), fl('ink')], {}), gr('r', [sh([[0, R1, 'standard'], [pp, R2, 'standard'], [op, R1]]), fl('ink')], {})], { c, s: [200, 200, 100] })]));
// 10 HMI · 注意提示（两次脉冲后停止，不无限循环）
const pu = F(TOK.hmiFeedbackMax);
A.push(comp('hmi-attention', { cat: 'HMI 提示', name: '注意脉冲', op: pu * 2, loop: false, hmi: '面向驾驶场景：每次脉冲 300ms，只播 2 次后停住（建议值）', markers: [['pulse', 0, pu * 2]], inputs: [['trigger', 'notify', 'pulse']] }, ({ op, c }) => [
  layer('dot', [gr('d', [el([22, 22]), fl('accent')], { s: [[0, [100, 100], 'standard'], [6, [116, 116], 'standard'], [pu, [100, 100], 'standard'], [pu + 6, [116, 116], 'standard'], [op, [100, 100]]] })], { c }),
  layer('ring', [gr('r', [el([40, 40]), sk('accent', 4)], { s: [[0, [60, 60], 'exit'], [pu, [190, 190], 'linear'], [pu, [60, 60], 'exit'], [op, [190, 190]]], o: [[0, 100, 'exit'], [pu, 0, 'linear'], [pu, 100, 'exit'], [op, 0]] })], { c })]));
// 11 HMI · 语音聆听
A.push(comp('hmi-voice', { cat: 'HMI 提示', name: '语音聆听', op: 75, loop: true, hmi: '聆听段循环（0–60），结束段 60–75 收回', markers: [['listening', 0, 60], ['settle', 60, 15]], inputs: [['boolean', 'isListening', 'true→循环 listening / false→settle']] }, ({ op, c }) => [
  layer('bars', [0, 1, 2, 3].map(k => { const o = [0, 10, 5, 15][k], h = [[60, 30, 90, 30], [40, 100, 50, 30], [80, 40, 100, 30], [50, 90, 40, 30]][k];
    return gr('b' + k, [rc([8, 40], 4), fl(k % 3 ? 'primary' : 'accent')], { p: [-18 + k * 12, 0], s: [[0, [100, h[0]], 'standard'], [15 + o * 0.2, [100, h[1]], 'standard'], [30, [100, h[2]], 'standard'], [45 - o * 0.2, [100, h[1]], 'standard'], [60, [100, h[0]], 'standard'], [op, [100, 20]]] }); }), { c })]));
// 12 HMI · 充电电量（数值输入：帧号 = 电量百分比）
A.push(comp('hmi-charge-level', { cat: 'HMI 提示', name: '充电电量', op: 101, loop: false, hmi: '用数值输入定位到帧，不播放过程（驾驶中安全）', markers: [['level', 0, 100]], inputs: [['number', 'level 0–100', 'goToAndStop(level, true)']] }, ({ op, c }) => [
  layer('bolt', [gr('z', [sh(poly([[3, -11], [-6, 2], [0, 2], [-3, 11], [6, -2], [0, -2]], true)), fl('ink')], {})], { c }),
  layer('fill', [gr('f', [rc([44, 20], 3, [22, 0]), fl([[0, 'danger', 'linear'], [20, 'danger', 'linear'], [21, 'ok', 'linear'], [op, 'ok']])], { s: [[0, [0, 100], 'linear'], [100, [100, 100]]], p: [-22, 0] })], { c }),
  layer('shell', [gr('cap', [rc([5, 12], 2, [33, 0]), fl('ink')], {}), gr('box', [rc([56, 30], 6), sk('ink', 4)], {})], { c })]));

mkdirSync('pack', { recursive: true });
const manifest = { name: 'Motion Pack 12（示例小包）', version: '0.1.0', fps: FR, slots: SLOTS, tokens_from: '方向 08 motion token（fast 120 / base 200 / slow 320 / hmi feedback-max 300 ms）', items: [] };
for (const { meta, json } of A) {
  const s = JSON.stringify(json); writeFileSync('pack/' + meta.id + '.json', s);
  manifest.items.push(Object.assign({}, meta, { file: meta.id + '.json', bytes: Buffer.byteLength(s), gzip: gzipSync(s, { level: 9 }).length }));
}
writeFileSync('pack/manifest.json', JSON.stringify(manifest, null, 1));
console.log(JSON.stringify(manifest.items.map(x => [x.id, x.frames, x.ms, x.bytes, x.gzip])));
