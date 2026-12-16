// t2a：用 dotlottie-js 把 2 个素材打成 .lottie（dotLottie 2.0），附「开关」布尔状态机和夜间主题；先用库自带的 valibot schema 校验
import { DotLottie, DotLottieStateMachineSchema, ThemeDataSchema } from '@dotlottie/dotlottie-js';
import { safeParse } from 'valibot';
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
mkdirSync('out', { recursive: true });
const toggle = JSON.parse(readFileSync('../pack/toggle-switch.json', 'utf8'));
const like = JSON.parse(readFileSync('../pack/like-heart.json', 'utf8'));
// 给心形填充加 slot id，让 dotLottie 主题能换色（lottie-web 会忽略这个字段）
const heartFill = like.layers[0].shapes[0].it.find(x => x.ty === 'fl'); heartFill.c.sid = 'accent';
like.slots = { accent: { p: { a: 0, k: heartFill.c.k } } };
const sm = { initial: 'off', inputs: [{ type: 'Boolean', name: 'isOn', value: false }], states: [
  { name: 'off', type: 'PlaybackState', animation: 'toggle', segment: 'to-off', autoplay: true, loop: false,
    transitions: [{ type: 'Transition', toState: 'on', guards: [{ type: 'Boolean', inputName: 'isOn', conditionType: 'Equal', compareTo: true }] }] },
  { name: 'on', type: 'PlaybackState', animation: 'toggle', segment: 'to-on', autoplay: true, loop: false,
    transitions: [{ type: 'Transition', toState: 'off', guards: [{ type: 'Boolean', inputName: 'isOn', conditionType: 'Equal', compareTo: false }] }] }],
  interactions: [{ type: 'Click', actions: [{ type: 'Toggle', inputName: 'isOn' }] }] };
const theme = { rules: [{ id: 'accent', type: 'Color', value: [1, 0.71, 0.28, 1] }] };
const v1 = safeParse(DotLottieStateMachineSchema, sm), v2 = safeParse(ThemeDataSchema, theme);
const dl = new DotLottie();
dl.addAnimation({ id: 'toggle', data: toggle }).addAnimation({ id: 'like', data: like })
  .addStateMachine({ id: 'toggle-sm', name: 'toggle-sm', data: sm }).addTheme({ id: 'night', data: theme });
await dl.build();
const buf = Buffer.from(await dl.toArrayBuffer());
writeFileSync('out/mp12-demo.lottie', buf);
writeFileSync('out/state-machine-toggle.json', JSON.stringify(sm, null, 1));
const raw = Buffer.byteLength(JSON.stringify(toggle)) + Buffer.byteLength(JSON.stringify(like));
writeFileSync('t2a_out.json', JSON.stringify({ dotlottie_js: JSON.parse(readFileSync('node_modules/@dotlottie/dotlottie-js/package.json', 'utf8')).version, sm_valid: v1.success, sm_issues: v1.success ? [] : v1.issues.map(i => i.message).slice(0, 5), theme_valid: v2.success, lottie_bytes: buf.length, raw_json_bytes: raw }, null, 1));
console.log(readFileSync('t2a_out.json', 'utf8'));
