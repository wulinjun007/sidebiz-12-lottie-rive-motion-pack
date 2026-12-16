/* Motion Pack 12 · recolor.js（MIT 同包授权）
 * 把素材里的默认色槽替换成你的主题色。用法：
 *   const data = MP12.recolor(json, { primary: '#00A389' });  // 只传要改的槽
 *   lottie.loadAnimation({ container, animationData: data, renderer: 'svg' });
 */
(function (root) {
  var SLOTS = { primary: '#2F5BEA', accent: '#FF4F9A', ok: '#1FA971', danger: '#E5484D', ink: '#1E2430', neutral: '#C9CED8', paper: '#FFFFFF' };
  var THEMES = {
    '联邦蓝（默认）': {},
    '荧光粉': { primary: '#E8318A', accent: '#2F5BEA' },
    '墨色单色': { primary: '#1E2430', accent: '#1E2430', ok: '#1E2430', danger: '#1E2430', neutral: '#D5D2CA' },
    '座舱夜间': { primary: '#6FA8FF', accent: '#FFB547', ok: '#45C08A', danger: '#FF6B6B', ink: '#E8ECF3', neutral: '#3A4252', paper: '#11151C' }
  };
  function rgb(h) { return [1, 3, 5].map(function (i) { return Math.round(parseInt(h.slice(i, i + 2), 16) / 255 * 1000) / 1000; }); }
  function key(a) { return a.slice(0, 3).map(function (x) { return x.toFixed(3); }).join(','); }
  function recolor(json, map) {
    var lut = {}; Object.keys(map || {}).forEach(function (k) { if (SLOTS[k] && map[k]) lut[key(rgb(SLOTS[k]))] = rgb(map[k]); });
    var out = JSON.parse(JSON.stringify(json));
    (function walk(o, parentKey) {
      if (Array.isArray(o)) { o.forEach(function (x) { walk(x, parentKey); }); return; }
      if (!o || typeof o !== 'object') return;
      if ((o.ty === 'fl' || o.ty === 'st') && o.c) {
        var c = o.c;
        if (c.a === 0 && Array.isArray(c.k)) { var n = lut[key(c.k)]; if (n) c.k = n.concat(c.k[3] == null ? 1 : c.k[3]); }
        else if (c.a === 1) c.k.forEach(function (kf) { if (kf.s) { var m = lut[key(kf.s)]; if (m) kf.s = m.concat(kf.s[3] == null ? 1 : kf.s[3]); } });
      }
      Object.keys(o).forEach(function (k) { if (typeof o[k] === 'object') walk(o[k], k); });
    })(out);
    return out;
  }
  var api = { SLOTS: SLOTS, THEMES: THEMES, recolor: recolor };
  if (typeof module === 'object' && module.exports) module.exports = api; else root.MP12 = api;
})(typeof self !== 'undefined' ? self : this);
