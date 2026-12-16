// t5：用 Lottie 官方规范（lottie-spec 1.0.1）的 JSON Schema + Ajv 2020 校验 12 个素材
import Ajv2020 from 'ajv/dist/2020.js';
import { readFileSync, writeFileSync } from 'node:fs';
const schema = JSON.parse(readFileSync('lottie.schema.1.0.1.json', 'utf8'));
const ajv = new Ajv2020({ allErrors: true, strict: false });
const t0 = performance.now(); const validate = ajv.compile(schema); const compileMs = +(performance.now() - t0).toFixed(1);
const man = JSON.parse(readFileSync('../pack/manifest.json', 'utf8'));
const items = man.items.map(it => { const d = JSON.parse(readFileSync('../pack/' + it.file, 'utf8')); const ok = validate(d);
  return { id: it.id, valid: ok, errors: ok ? [] : [...new Set(validate.errors.map(e => e.instancePath.replace(/\/\d+/g, '/#') + ' ' + e.message))].slice(0, 6) }; });
// 反向对照：故意改坏 3 份，确认校验器真的会报错
const base = JSON.parse(readFileSync('../pack/success-check.json', 'utf8'));
const bad = [['删除 op', d => { delete d.op; }], ['图层 ty 改成字符串', d => { d.layers[0].ty = 'shape'; }], ['关键帧缺 t', d => { delete d.layers[1].shapes[0].it[2].s.k[0].t; }]].map(([nm, f]) => { const d = JSON.parse(JSON.stringify(base)); f(d); return { case: nm, rejected: !validate(d) }; });
const out = { negative_controls: bad, spec: '1.0.1', schema_url: 'https://lottie.github.io/lottie-spec/1.0.1/lottie.schema.json', ajv: JSON.parse(readFileSync('node_modules/ajv/package.json', 'utf8')).version, compileMs, valid: items.filter(x => x.valid).length, total: items.length, items };
writeFileSync('t5_out.json', JSON.stringify(out, null, 1));
console.log(JSON.stringify(bad), JSON.stringify({ valid: out.valid, total: out.total, compileMs }), JSON.stringify(items.filter(x => !x.valid)).slice(0, 2500));
