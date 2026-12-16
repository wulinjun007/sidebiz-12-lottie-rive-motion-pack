# -*- coding: utf-8 -*-
import json, html, base64, sys, gzip
from pathlib import Path
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from _content import REPOS, EXCLUDED
from _sections import S, RISKS, MODELS, EXTRA
E = html.escape
BT = chr(96)
C = dict(paper="#f4ecd8", paper2="#e3d8bd", ink="#1d2b6b", green="#2a4bbf", green2="#c4176f", red="#c2264f", muted="#56608a", rule="#9aa3c7", ok="#1b7f5a", yellow="#e8318a")

repos = []
for i, r in enumerate(REPOS):
    name, sha, date, stars, lic, fit, collab, track, maint, status, mech, borrow, where, ev, cmd, ctrl = r
    repos.append(dict(name=name, sha=sha, date=date, stars=stars, lic=lic, fit=fit, collab=collab, track=track, maint=maint,
                      score=fit+collab+track+maint, status=status, mech=mech, borrow=borrow, where=where, ev=ev, cmd=cmd, ctrl=ctrl))
repos.sort(key=lambda x: (-x["score"], -x["stars"]))
for i, r in enumerate(repos, 1): r["rank"] = i
(ROOT/"samples"/"ranked-repos.json").write_text(json.dumps(repos, ensure_ascii=False, indent=1), encoding="utf-8")

def wrap(t, n):
    import re
    toks = re.findall(r'[A-Za-z0-9_.\-/+:()]+ ?|.', t)
    out, cur, w = [], "", 0.0
    for tk in toks:
        tw = sum(0.56 if ord(c) < 128 else 1 for c in tk)
        if w + tw > n and cur:
            out.append(cur.rstrip()); cur, w = "", 0.0
        cur += tk; w += tw
    if cur: out.append(cur.rstrip())
    return out

def repo_svg(r):
    lanes = [x.split("：", 1)[-1] for x in r["where"].split(" / ")]
    heads = ["制作", "打包", "播放", "回读"]
    st_col = C["ok"] if r["status"] == "实测通过" else (C["red"] if r["status"] == "实测受限" else C["muted"])
    g = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 300" role="img" aria-label="{E(r["name"])} 结构图" font-family="PingFang SC,Noto Sans SC,Microsoft YaHei,sans-serif">',
         f'<rect width="720" height="300" fill="{C["paper"]}"/>',
         f'<rect x="0" y="0" width="720" height="44" fill="{C["green"]}"/>',
         f'<text x="18" y="28" fill="#fffaf0" font-size="15" font-weight="600">#{r["rank"]:02d}  {E(r["name"])}</text>',
         f'<text x="702" y="28" fill="#ffd1e6" font-size="12" text-anchor="end" font-family="IBM Plex Mono,ui-monospace,monospace">{r["sha"]} · {r["date"]}</text>']
    for k in range(4):
        x = 18 + k * 176
        g.append(f'<rect x="{x}" y="62" width="156" height="104" fill="#fffaf0" stroke="{C["rule"]}" rx="4"/>')
        g.append(f'<text x="{x+10}" y="82" fill="{C["green2"]}" font-size="12" font-weight="700">{heads[k]}</text>')
        for j, ln in enumerate(wrap(lanes[k] if k < len(lanes) else "—", 11)[:4]):
            g.append(f'<text x="{x+10}" y="{102+j*17}" fill="{C["ink"]}" font-size="12">{E(ln)}</text>')
        if k < 3:
            g.append(f'<path d="M{x+158} 114 l14 0 m-5 -5 l5 5 l-5 5" stroke="{C["ink"]}" fill="none" stroke-width="1.4"/>')
    cx = 18
    for c in r["ctrl"]:
        w = 14 + len(c) * 7.2
        g.append(f'<rect x="{cx}" y="182" width="{w:.0f}" height="22" fill="none" stroke="{C["green2"]}"/>')
        g.append(f'<text x="{cx+7}" y="197" fill="{C["green2"]}" font-size="12" font-family="IBM Plex Mono,ui-monospace,monospace">{E(c)}</text>')
        cx += w + 8
    bars = [("适配", r["fit"], 40), ("协同", r["collab"], 30), ("追踪", r["track"], 20), ("维护", r["maint"], 10)]
    bx = 18
    for lab, v, mx in bars:
        g.append(f'<text x="{bx}" y="232" fill="{C["muted"]}" font-size="11">{lab} {v}/{mx}</text>')
        g.append(f'<rect x="{bx}" y="240" width="120" height="8" fill="{C["paper2"]}"/><rect x="{bx}" y="240" width="{120*v/mx:.0f}" height="8" fill="{C["green2"]}"/>')
        bx += 140
    g.append(f'<text x="590" y="250" fill="{C["ink"]}" font-size="26" font-weight="700" font-family="IBM Plex Mono,ui-monospace,monospace">{r["score"]}</text>')
    g.append(f'<rect x="560" y="262" width="142" height="26" fill="none" stroke="{st_col}" stroke-width="2" transform="rotate(-3 631 275)"/>')
    g.append(f'<text x="631" y="280" fill="{st_col}" font-size="13" font-weight="700" text-anchor="middle" transform="rotate(-3 631 275)">{E(r["status"])}</text>')
    g.append(f'<text x="18" y="282" fill="{C["muted"]}" font-size="11">★{r["stars"]} · {E(r["lic"])}</text>')
    g.append('</svg>')
    return "\n".join(g)

for r in repos:
    (ROOT/"diagrams"/f"repo-{r['rank']:02d}.svg").write_text(repo_svg(r), encoding="utf-8")

NODES = {"in":(20,150,"需求清单|按触发方式"),"parse":(170,150,"token → 参数|来自方向 08"),"gen":(320,150,"remote LLM|改生成脚本草稿"),
         "val":(500,150,"质检|schema + 双渲染"),"gate":(660,150,"interrupt|人看节奏"),"out":(820,150,"打包|JSON + .lottie"),
         "local":(320,40,"fallback|沿用上一版脚本"),"regen":(500,270,"只重做|被退回的素材")}
EDGES = [("in","parse","n t r"),("parse","gen","n t r"),("gen","val","n r"),("val","gate","n t r"),("gate","out","n t r"),
         ("gen","local","t"),("local","val","t"),("gate","regen","r"),("regen","val","r")]
def branch_svg(inline=False):
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 340" role="img" aria-label="正常执行/模型超时/人工退回 三分支总图" class="branch-svg" font-family="PingFang SC,Noto Sans SC,sans-serif">',
         f'<rect width="960" height="340" fill="{C["paper"]}"/>']
    for a, b, cls in EDGES:
        x1, y1, _ = NODES[a]; x2, y2, _ = NODES[b]
        o.append(f'<line class="e {cls}" data-a="{a}" data-b="{b}" x1="{x1+120 if x2>x1 else x1+60}" y1="{y1+20 if x2>x1 else (y1 if y2<y1 else y1+40)}" x2="{x2 if x2>x1 else x2+60}" y2="{y2+20 if x2>x1 else (y2+40 if y2<y1 else y2)}" stroke="{C["rule"]}" stroke-width="2.5"/>')
    for k, (x, y, t) in NODES.items():
        o.append(f'<g class="nd" data-n="{k}"><rect x="{x}" y="{y}" width="120" height="40" rx="5" fill="#fffaf0" stroke="{C["rule"]}" stroke-width="1.6"/>')
        for j, ln in enumerate((t.split("|") if "|" in t else wrap(t, 9))[:2]):
            o.append(f'<text x="{x+60}" y="{y+17+j*15}" text-anchor="middle" font-size="12" fill="{C["ink"]}">{E(ln)}</text>')
        o.append('</g>')
    o.append(f'<text x="20" y="325" font-size="12" fill="{C["muted"]}">蓝＝正常 · 粉＝模型超时 · 虚线＝人工退回 ｜ 生成、质检、播放为本机实测（t1–t6）；模型只在改生成脚本时可选，素材本身由脚本确定性生成</text></svg>')
    return "\n".join(o)
(ROOT/"diagrams"/"branch-flows.svg").write_text(branch_svg(), encoding="utf-8")

def score_chart():
    h = 26 * len(repos) + 30
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {h}" role="img" aria-label="20 个项目加权得分" font-family="PingFang SC,Noto Sans SC,sans-serif">']
    cols = ["#2a4bbf", "#e8318a", "#8b9be0", "#f5a3c9"]
    for i, r in enumerate(repos):
        y = 10 + i * 26
        o.append(f'<text x="250" y="{y+14}" text-anchor="end" font-size="12" fill="{C["ink"]}" font-family="IBM Plex Mono,ui-monospace,monospace">{r["rank"]:02d} {E(r["name"])}</text>')
        x = 260
        for v, col in zip([r["fit"], r["collab"], r["track"], r["maint"]], cols):
            w = v * 5.6
            o.append(f'<rect x="{x:.1f}" y="{y+2}" width="{w:.1f}" height="16" fill="{col}"/>'); x += w
        o.append(f'<text x="{x+8:.1f}" y="{y+15}" font-size="12" fill="{C["ink"]}" font-weight="700">{r["score"]}</text>')
        sc = C["red"] if r["status"]=="实测受限" else (C["ok"] if r["status"]=="实测通过" else C["muted"])
        o.append(f'<text x="890" y="{y+15}" text-anchor="end" font-size="11" fill="{sc}">{E(r["status"])}</text>')
    y = 10 + len(repos) * 26
    for j, (lab, col) in enumerate(zip(["业务适配", "本地远程协同", "运行追踪恢复", "维护许可"], cols)):
        o.append(f'<rect x="{260+j*120}" y="{y+4}" width="10" height="10" fill="{col}"/><text x="{274+j*120}" y="{y+13}" font-size="11" fill="{C["muted"]}">{lab}</text>')
    o.append('</svg>')
    return "\n".join(o)

def render_blocks(blocks, md=False):
    out = []
    for b in blocks:
        t = b[0]
        if t == "h3": out.append(f"### {b[1]}" if md else f"<h3>{E(b[1])}</h3>")
        elif t == "p": out.append(b[1] if md else f"<p>{E(b[1])}</p>")
        elif t == "note": out.append(f"> {b[1]}" if md else f'<p class="note">{E(b[1])}</p>')
        elif t in ("ul", "ol"):
            if md: out.append("\n".join((f"{i+1}. " if t == "ol" else "- ") + x for i, x in enumerate(b[1])))
            else: out.append(f"<{t}>" + "".join(f"<li>{E(x)}</li>" for x in b[1]) + f"</{t}>")
        elif t == "table":
            hd, rows = b[1], b[2]
            if md:
                out.append("| " + " | ".join(hd) + " |\n|" + "---|" * len(hd) + "\n" + "\n".join("| " + " | ".join(str(c).replace("|", "/") for c in r) + " |" for r in rows))
            else:
                out.append('<div class="tw"><table class="ledger"><thead><tr><th class="n">#</th>' + "".join(f"<th>{E(h)}</th>" for h in hd) + "</tr></thead><tbody>" +
                           "".join(f'<tr><td class="n">{i+1:02d}</td>' + "".join(f"<td>{E(str(c))}</td>" for c in r) + "</tr>" for i, r in enumerate(rows)) + "</tbody></table></div>")
        md and out.append("")
    return "\n".join(out)






for key, fn in [("hero", "hero-riso-sm.jpg"), ("desk", "dev-desk-sm.jpg"), ("hmi", "cockpit-pulse-sm.jpg")]:
    b = base64.b64encode((ROOT/"assets"/fn).read_bytes()).decode()
    (ROOT/f"assets-data-{key}.js").write_text("window.IMG=window.IMG||{};window.IMG['" + key + "']='data:image/jpeg;base64," + b + "';", encoding="utf-8")
FULL = json.loads((ROOT/"samples"/"full-shas.json").read_text(encoding="utf-8"))
TR = {k: json.loads((ROOT/"trials"/f"{k}_out.json").read_text(encoding="utf-8")) for k in ["t1","t2a","t2b","t3","t4","t5","t6"]}
T1, T2A, T2B, T3, T4, T5, T6 = (TR[k] for k in ["t1","t2a","t2b","t3","t4","t5","t6"])
MAN = json.loads((ROOT/"pack"/"manifest.json").read_text(encoding="utf-8"))
FILES = {it["id"]: json.loads((ROOT/"pack"/it["file"]).read_text(encoding="utf-8")) for it in MAN["items"]}
(ROOT/"pack-data.js").write_text("window.PACK=" + json.dumps(dict(manifest=MAN, files=FILES), ensure_ascii=False, separators=(",", ":")) + ";", encoding="utf-8")
N = len(MAN["items"])
SZ = sorted(it["bytes"] for it in MAN["items"])
GZ = T3["gzip_total"]
RAWT = sum(it["bytes"] for it in MAN["items"])
t6max = [r for r in T6["runs"] if r["n"] == 240]
neg = T5["negative_controls"]

UNIFIED = dict(
  task=f"输入：一份动效清单（{N} 个，按触发方式分 7 类）和方向 08 的 motion token。处理：token 换算成帧数和缓动 → 脚本生成 Lottie JSON（带标记段和色槽）→ 官方 schema 校验 → lottie-web 与 rlottie 双渲染器对照 → 浏览器读回帧数、标记和主题颜色 → 打包 JSON 与 .lottie（主题 + 状态机）。可选：远程模型帮忙改生成脚本，超时就沿用上一版脚本；人看节奏时可以只退回单个素材。输出：素材包、manifest、预览页、接入示例。",
  deliver=[f"{N} 个 Lottie JSON（单个 {SZ[0]:,}–{SZ[-1]:,} 字节）","manifest.json：帧数、时长、标记段、输入类型、色槽","recolor.js：按色槽换主题","接入示例：Web / React / 微信小程序"],
  passc=["12/12 通过 lottie-spec 1.0.1 schema","两个渲染器中间帧轮廓 IoU ≥0.95","浏览器读回帧数、标记段与清单一致","换主题后读回的颜色等于主题色"])

rounds_path = ROOT/"iterations"/"rounds.json"
ROUNDS = json.loads(rounds_path.read_text(encoding="utf-8")) if rounds_path.exists() else []

VERIFY = [
 ("h3","这个网站的价值"),
 ("ul",[f"把方向 12 从「卖动效素材」改写成「带输入定义、可换色、质检过的交互动效小包」，并给出 7 天验证方法与止损线。",
        f"提供一个可用的预览台：按类别筛选 {N} 个原创素材，调速度、循环、主题，用触发 / 布尔 / 数值输入试交互，下载当前主题的 JSON，复制接入代码。",
        "每个素材都用开源工具做了三道检查（schema、双渲染器、浏览器读回），结果文件公开在 trials/。",
        "3 个 HMI 提示素材附驾驶场景用法，可直接放进 HMI 作品集。"]),
 ("h3","有效性怎么验证"),
 ("table",["要验证什么","指标","数据从哪里来","当前状态"],[
  ["文件合规",f"lottie-spec 1.0.1 schema {T5['valid']}/{T5['total']} 通过","trials/t5_out.json","已实测"],
  ["跨播放器一致",f"lottie-web 与 rlottie 轮廓 IoU 最低 {T3['iou_min']}","trials/t3_out.json","已实测"],
  ["交互可控",f"标记段 {T1['segments_ok']}/{T1['segments_total']} 停在预期帧；dotLottie 状态机布尔输入切换成功","t1_out.json、t2b_out.json","已实测"],
  ["体积优势",f"gzip 后 JSON 合计 {GZ:,} 字节；同内容 GIF {T3['gif_total']:,} 字节","t3_out.json","已实测"],
  ["真机 / 小程序","iOS、Android、微信开发者工具播放","待测记录","未开始"],
  ["有人愿意付费","7 天收藏 / 咨询 / 成交","平台后台（本人查看）","未上架"]]),
 ("h3","必要性怎么判断"),
 ("ul",["已知证据（需求原文，邻近外推，第三方榜单「累计已售」口径）：小红书绘画 / 设计素材 18 个商品累计已售 95,651，中位价 2.99 元；原创可商用底纹样本 7.9 元、累计已售约 1.5 万。",
        "未知：没有 Lottie / Rive 动效包的直接成交样本；国内开发者是否会搜索购买；海外平台需求未调研。",
        "成功线与止损线见 01 ④，都是建议值，不是已验证的市场数据。"]),
 ("h3","数据、许可证与隐私"),
 ("ul",[f"{N} 个素材全部由 src/pack-gen.mjs 从零生成，没有使用、参考任何现成动效库的文件。",
        "预览台里的授权文字是草案，不是法律意见；正式上架前由你本人确认。",
        "预览台用 lottie-web 的 lottie_light 版本（MIT），许可声明放在 vendor/。rlottie-python 为 LGPL，只在本机质检时使用，不打包。",
        f"Rive 测试用的是 Rive 官方文档示例文件 vehicles.riv，只在本机运行时测试，不放进仓库、不随素材包分发。"]),
 ("h3","证据口径"),
 ("ul",["GitHub 数据取自 2026-12-17 05:41–05:52（上海时间）的查询，Stars 会变化。",
        "试跑耗时为本机单次运行；帧率在无头 Chrome 中测得，换机器会有差异。",
        "定价、倍数和耗时估算都是建议值或推断，已在原处标注。"])
]

def H(s):
    return f'<header class="sh"><span class="no">{s["no"]}</span><div><h2>{E(s["title"])}</h2><p class="lead">{E(s["lead"])}</p></div></header>'
def stcls(s): return {"实测通过": "ok", "实测受限": "lim"}.get(s, "doc")

def page():
    sec = {s["id"]: s for s in S}
    gh = sec["github"]
    rows = "".join(f'<tr class="{"hot" if r["rank"]<=3 else ""}"><td class="n">{r["rank"]:02d}</td><td><a href="#r{r["rank"]:02d}">{E(r["name"])}</a><br><span class="small">★{r["stars"]} · {E(r["lic"])}</span></td><td class="mono">{r["sha"]}<br><span class="small">{r["date"]}</span></td><td class="mono b">{r["score"]}</td><td><span class="st st-{stcls(r["status"])}">{E(r["status"])}</span></td><td>{E(r["mech"])}</td></tr>' for r in repos)
    cards = "".join(f'<article class="card" id="r{r["rank"]:02d}"><object data="diagrams/repo-{r["rank"]:02d}.svg" type="image/svg+xml" aria-label="{E(r["name"])} 结构图"></object><dl><dt>仓库</dt><dd><a href="https://github.com/{r["name"]}">github.com/{E(r["name"])}</a> · <a href="https://github.com/{r["name"]}/commit/{FULL.get(r["name"], r["sha"])}">commit {r["sha"]}</a></dd><dt>核心机制</dt><dd>{E(r["mech"])}</dd><dt>可借用</dt><dd>{E(r["borrow"])}</dd><dt>位置与调度</dt><dd>{E(r["where"])}</dd><dt>证据</dt><dd>{E(r["ev"])}</dd><dt>试跑指令</dt><dd><code>{E(r["cmd"])}</code></dd></dl></article>' for r in repos)
    gh_html = H(gh) + f'''
<div class="unified"><h3>统一样题</h3><p>{E(UNIFIED["task"])}</p>
<div class="two"><div><h4>交付物</h4><ul>{"".join(f"<li>{E(x)}</li>" for x in UNIFIED["deliver"])}</ul></div>
<div><h4>通过标准</h4><ol>{"".join(f"<li>{E(x)}</li>" for x in UNIFIED["passc"])}</ol></div></div>
<ul class="small"><li>查询方式：按 Lottie 播放器、dotLottie、Rive 运行时、独立渲染器、小程序 / 跨端封装、格式规范、AI 生成七类列候选，再用 repo: 精确核验 Stars、许可证和归档状态，并用 listCommits 取最新 commit。</li><li>候选 26 个，实纳 20 个。排除 6 个：<ul>{"".join(f"<li>{E(k)}：{E(v)}</li>" for k, v in EXCLUDED.items())}</ul></li><li>评分：业务适配 40（对做、卖、接入动效包有多大用）+ 本地与远程协同 30（设计端生成 ↔ 开发端播放）+ 运行追踪与恢复 20（能否读回、校验、定位问题）+ 维护与许可 10。长期未更新、许可证不清或为 LGPL 的在最后一项扣分；Stars 只在同分时排序。</li></ul></div>
<h3>加权得分</h3><div class="chart">{score_chart()}</div>
<h3>排名总表</h3>
<div class="tw"><table class="ledger dense"><thead><tr><th class="n">#</th><th>项目</th><th>commit</th><th>得分</th><th>状态</th><th>核心机制</th></tr></thead><tbody>{rows}</tbody></table></div>
<h3>三分支总图</h3>
<div class="branch" id="branch"><div class="tabs" role="tablist">
<button class="on" data-b="n" role="tab">正常执行</button><button data-b="t" role="tab">模型超时</button><button data-b="r" role="tab">人工退回</button>
<button class="step" id="stepBtn">逐步播放 ▸</button></div>
<div class="svgwrap">{branch_svg(True)}</div>
<p id="branchNote" class="note"></p></div>
<h3>Top 3 试跑结果</h3>
<div class="tw"><table class="ledger"><thead><tr><th class="n">#</th><th>项目</th><th>做了什么</th><th>结果</th></tr></thead><tbody>
<tr><td class="n">01</td><td>dotlottie-web {E(T2B["dotlottie_web"])} + dotlottie-js {E(T2A["dotlottie_js"])}</td><td>把「开关」「点赞」打成 .lottie，附布尔状态机 isOn 和夜间主题；在本机 Chrome 里驱动状态机、切换主题</td><td><span class="st st-ok">实测通过</span> schema 校验通过；7,042 字节 JSON 打包后 {T2A["lottie_bytes"]:,} 字节；加载 {T2B["loadMs"]} ms；isOn=true → 状态 {T2B["s1"][0]}、第 {T2B["s1"][1]} 帧，false → {T2B["s2"][0]}、第 {T2B["s2"][1]} 帧；点击切换成功；主题切换后心形像素 {tuple(T2B["heartDefault"][:3])} → {tuple(T2B["heartNight"][:3])}</td></tr>
<tr><td class="n">02</td><td>lottie-web {E(T1["lottie_web"])}</td><td>逐个加载 {N} 个素材：读回帧数和标记、逐帧哈希、播放标记段、套用夜间主题后读回颜色</td><td><span class="st st-ok">实测通过</span> 帧数一致 {T1["frames_match"]}/{N}，逐帧有变化 {T1["animated"]}/{N}，标记段 {T1["segments_ok"]}/{T1["segments_total"]}（停在预期帧 ±1），页面错误 {T1["page_errors"]}</td></tr>
<tr><td class="n">03</td><td>lottie-spec 1.0.1 schema（Ajv {E(T5["ajv"])}）</td><td>校验 {N} 个素材；另把 1 个文件改坏 3 种方式做反向对照</td><td><span class="st st-ok">实测通过</span> {T5["valid"]}/{T5["total"]} 通过。反向对照拒绝 {sum(1 for x in neg if x["rejected"])}/{len(neg)}：「图层 ty 改成字符串」没有被拒，说明 schema 对未知图层宽松，只靠校验不够</td></tr>
<tr><td class="n">+</td><td>rlottie（rlottie-python 1.3.8）/ Rive 运行时 {E(T4["rive_canvas"])}</td><td>第二渲染器对照 + 导出 GIF；Rive 官方示例 vehicles.riv 读回状态机输入</td><td><span class="st st-ok">实测通过</span> 轮廓 IoU 最低 {T3["iou_min"]}、平均 {T3["iou_mean"]}；GIF 合计 {T3["gif_total"]:,} 字节，约是 gzip JSON 的 {T3["gif_over_gzip"]} 倍。Rive：加载 {T4["loadMs"]} ms，读回状态机 {E(", ".join(T4["stateMachines"]))}、Trigger 输入 {E(T4["fired"])} 并触发。<br><span class="st st-lim">实测受限</span> 自制 .riv 需要 Rive 编辑器，本包没有 Rive 版本</td></tr>
</tbody></table></div>
<p class="note">最值得移植的一项机制：<b>dotLottie / Rive 的「输入 → 守卫 → 状态（播放段）」状态机</b>。动效不再是一段视频，而是几个状态之间的过渡；交互逻辑写进文件，接入方只需要设置输入（触发、布尔、数值）。本包在普通 Lottie JSON 里用标记段实现同样的结构（manifest 写明每个输入对应哪个标记段），需要时再打包成带状态机的 .lottie。</p>
<h3>逐项图解与试跑指令</h3><div class="cards">{cards}</div>
'''
    risks_html = H(dict(no="07", title="20 项风险：方向 12 × HMI 主线", lead="每一项给出在本方向上的具体做法和可检测信号。")) + '<div class="tw"><table class="ledger dense"><thead><tr><th class="n">#</th><th>风险</th><th>本方向做法</th><th>检测信号</th></tr></thead><tbody>' + "".join(f'<tr><td class="n">{i+1:02d}</td><td class="b">{E(a)}</td><td>{E(b)}</td><td>{E(c)}</td></tr>' for i, (a, b, c) in enumerate(RISKS)) + "</tbody></table></div>"
    models_html = H(dict(no="08", title="20 个思维模型核对", lead="逐项对照网站内容；原清单缺少动效与交互状态专用的模型，补充 6 个。")) + '<div class="tw"><table class="ledger dense"><thead><tr><th class="n">#</th><th>模型</th><th>在方向 12 的落点</th><th>核对</th></tr></thead><tbody>' + "".join(f'<tr><td class="n">{i+1:02d}</td><td class="b">{E(a)}</td><td>{E(b)}</td><td class="mono">{E(c)}</td></tr>' for i, (a, b, c) in enumerate(MODELS)) + '</tbody></table></div><h3>补充模型</h3><div class="tw"><table class="ledger"><thead><tr><th class="n">+</th><th>模型</th><th>怎么用</th></tr></thead><tbody>' + "".join(f'<tr><td class="n">+{i+1}</td><td class="b">{E(a)}</td><td>{E(b)}</td></tr>' for i, (a, b) in enumerate(EXTRA)) + "</tbody></table></div>"
    rounds_html = H(dict(no="09", title="去 AI 味：5 轮迭代记录", lead="每轮写发现、改动和检查结果。检查由脚本或截图完成，原始记录见 iterations/ROUND_LOG.md。")) + '<ol class="rounds">' + "".join(f'<li><b>R{x["r"]} · {E(x["title"])}</b><p>发现：{E(x["found"])}</p><p>改动：{E(x["change"])}</p><p class="mono small">检查：{E(x["check"])} → {E(x["result"])}</p></li>' for x in ROUNDS) + "</ol>"
    cats = ["全部"] + list(dict.fromkeys(it["cat"] for it in MAN["items"]))
    tool_html = f'''<header class="sh"><span class="no">05</span><div><h2>素材预览台</h2><p class="lead">{N} 个原创 Lottie 微动效。按类别筛选，点开一个就能调速度、循环和主题色，用触发 / 开关 / 数值输入试它的交互，再下载当前主题的 JSON 或复制接入代码。全部在浏览器本地运行。</p></div></header>
<div class="filters" role="group" aria-label="按类别筛选">{"".join(f'<button class="chip" data-cat="{E(c)}" aria-pressed="{"true" if c == "全部" else "false"}">{E(c)}</button>' for c in cats)}</div>
<div class="desk">
<div class="grid" id="grid" aria-label="素材列表"></div>
<aside class="detail" id="detail" aria-label="素材详情">
<div class="stage" id="stage" aria-hidden="true"></div>
<div class="dhead"><h3 id="dName">—</h3><p class="small mono" id="dMeta" aria-live="polite"></p></div>
<div class="ctl">
<label>速度 <input id="spd" type="range" min="0.25" max="2" step="0.25" value="1"><output id="spdO">1×</output></label>
<label class="ck"><input id="loop" type="checkbox"> 循环</label>
<label>主题 <select id="theme"></select></label>
<label>帧 <input id="scrub" type="range" min="0" max="1" step="1" value="0"><output id="frO">0</output></label>
</div>
<div id="inputs" class="inputs" aria-label="交互输入"></div>
<p id="hmiNote" class="note"></p>
<div class="btns"><button id="dl" class="btn">下载 JSON（当前主题）</button><a class="btn ghost" href="pack/manifest.json" download>manifest.json</a><a class="btn ghost" href="pack/recolor.js" download>recolor.js</a></div>
<div class="code"><div class="tabs sm" role="tablist"><button class="on" data-code="web" role="tab">Web</button><button data-code="react" role="tab">React</button><button data-code="mp" role="tab">微信小程序</button><button id="copy" class="step">复制</button></div><pre><code id="snippet"></code></pre></div>
</aside>
</div>
<div class="rel"><h3>和方向 08 的关系</h3><p><a href="https://wulinjun007.github.io/sidebiz-08-micro-motion-spec-kit/">方向 08「微动效规范与组件母版」</a>给的是规范和参数：时长、缓动、驾驶中限制，以及用 Playwright 读回动画参数的方法。方向 12 给的是按这些参数做好的成品文件：本包的 200 ms 开关、300 ms 脉冲都直接来自 08 的 token，t1 的读回也沿用 08 的做法。组合售卖（建议值）：12 小包单卖 ¥19.9–29.9；08 规范 + 12 成品打包 ¥99–129，给需要「设计交付研发」的买家。</p></div>
<p class="small">授权（草案，建议值）：可用于你自己的 App、网站、小程序，以及单个客户项目；可改色、改尺寸。不可转售、再分发素材文件，不可作为素材再上架。接入问题只答「文件打不开、播不出来」。小程序示例未在微信开发者工具中实测。</p>'''
    toc = "".join(f'<a href="#{a}">{b}</a>' for a, b in [("tool","05 预览台"),("brief","01 需求"),("salary","02 年薪"),("github","03 GitHub"),("principles","04 七问"),("scale","06 百倍"),("risks","07 风险"),("models","08 模型"),("rounds","09 迭代"),("verify","10 验证")])
    body = [f'''<section id="top" class="hero"><div class="hero-txt"><p class="kicker">SIDEBIZ · 12 · RISO MOTION PACK</p>
<h1>按一下，<br>它就<span class="cu">动给你看</span>。</h1>
<p>独立开发者想给点赞、加载、开关加点反馈，可是 GIF 太大又不能控制，自己学 Lottie 太慢，素材站的授权又说不清。这里研究的是：一个<b>带输入定义、能换色、质检过的 Lottie 小包</b>能不能卖，并用 7 天验证有没有人愿意付钱。</p>
<ul class="facts"><li><b>{N}</b><span>个原创动效<br>gzip 合计 {GZ/1000:.1f} KB</span></li><li><b>{T3["gif_over_gzip"]:.0f}×</b><span>同内容 GIF<br>比 JSON 大</span></li><li><b>20</b><span>个 GitHub 项目<br>{sum(1 for r in repos if r["status"] == "实测通过")} 个本机实测</span></li></ul>
<nav class="toc">{toc}</nav></div>
<figure class="hero-img"><img data-img="hero" alt="米黄再生纸上，荧光粉和蓝两色孔版印刷的对勾、开关、心形、三点、播放暂停和电池图形" width="1280" height="720"><figcaption>示意图（AI 生成）</figcaption></figure></section>''']
    body.append(f'<section id="tool">{tool_html}</section>')
    body.append(f'<section id="brief">{H(sec["brief"])}{render_blocks(sec["brief"]["blocks"])}<figure class="inline-img"><img data-img="desk" alt="孔版印刷风格的书桌俯视图：笔记本电脑屏幕上是一格格小图标，旁边有咖啡杯和画着运动曲线的本子" width="720" height="540"><figcaption>买家是没有专职动效师的开发者（示意图，AI 生成；屏幕上的图标不是本包素材）</figcaption></figure></section>')
    body.append(f'<section id="salary">{H(sec["salary"])}{render_blocks(sec["salary"]["blocks"])}</section>')
    body.append(f'<section id="github">{gh_html}</section>')
    body.append(f'<section id="principles">{H(sec["principles"])}{render_blocks(sec["principles"]["blocks"])}</section>')
    body.append(f'<section id="scale">{H(sec["scale"])}{render_blocks(sec["scale"]["blocks"])}<figure class="inline-img"><img data-img="hmi" alt="孔版印刷风格的黄昏车内，中控屏上只有一个圆形脉冲提示和一个小电池图标" width="720" height="540"><figcaption>座舱里的提示动效要短、要会停（示意图，AI 生成）</figcaption></figure></section>')
    body.append(f'<section id="risks">{risks_html}</section>')
    body.append(f'<section id="models">{models_html}</section>')
    body.append(f'<section id="rounds">{rounds_html}</section>')
    body.append(f'<section id="verify" class="verify">{H(dict(no="10", title="价值、有效性与数据验证", lead="本页是全站唯一的验证说明页。"))}{render_blocks(VERIFY)}<p class="small">长文：<a href="report.md">report.md</a> · 素材：<a href="pack/manifest.json">manifest.json</a> / <a href="pack/recolor.js">recolor.js</a> / <a href="src/pack-gen.mjs">生成脚本</a> · 数据：<a href="samples/ranked-repos.json">ranked-repos.json</a> · <a href="samples/verified-repos.json">verified-repos.json</a> · 试跑：<a href="trials/t1_out.json">t1</a> / <a href="trials/t2a_out.json">t2a</a> / <a href="trials/t2b_out.json">t2b</a> / <a href="trials/t3_out.json">t3</a> / <a href="trials/t4_out.json">t4</a> / <a href="trials/t5_out.json">t5</a> / <a href="trials/t6_out.json">t6</a> · 状态机：<a href="trials/out/state-machine-toggle.json">state-machine-toggle.json</a> · 迭代：<a href="iterations/ROUND_LOG.md">ROUND_LOG.md</a></p></section>')
    return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>12 · Lottie / Rive 微动效素材包</title>
<meta name="description" content="{N} 个原创 Lottie 微动效：带标记段与输入定义、4 套主题、Web / React / 小程序接入示例；schema、双渲染器、浏览器读回三道质检；20 个 GitHub 项目核验。">
<link rel="icon" href="data:,"><link rel="stylesheet" href="styles.css"></head><body>
{"".join(body)}
<footer><span>方向 12 · 2026-12-17 · 证据口径见 #verify</span><a href="#top">回到顶部 ↑</a></footer>
<script src="vendor/lottie_light.min.js"></script><script src="pack/recolor.js"></script><script src="pack-data.js"></script><script src="assets-data-hero.js"></script><script src="assets-data-desk.js"></script><script src="assets-data-hmi.js"></script><script src="app.js"></script></body></html>'''
(ROOT/"index.html").write_text(page(), encoding="utf-8")

md = ["# 方向 12｜Lottie / Rive 轻量可交互微动效素材包 — 完整报告", "", "在线：https://wulinjun007.github.io/sidebiz-12-lottie-rive-motion-pack/", ""]
for s in S:
    md.append(f"## {s['no']} {s['title']}"); md.append(s["lead"]); md.append("")
    if s["id"] == "github":
        md.append("### 统一样题"); md.append(UNIFIED["task"]); md.append(""); md.append("**交付物**"); md += [f"- {x}" for x in UNIFIED["deliver"]]
        md.append(""); md.append("**通过标准**"); md += [f"{i+1}. {x}" for i, x in enumerate(UNIFIED["passc"])]
        md.append("\n候选 26 个，排除：" + "；".join(f"{k}（{v}）" for k, v in EXCLUDED.items()) + "。实纳 20 个。\n")
        md.append("| # | 项目 | commit | 日期 | ★ | 许可 | 适配/协同/追踪/维护 | 总分 | 状态 |\n|---|---|---|---|---|---|---|---|---|")
        md += [f"| {r['rank']} | {r['name']} | {r['sha']} | {r['date']} | {r['stars']} | {r['lic']} | {r['fit']}/{r['collab']}/{r['track']}/{r['maint']} | {r['score']} | {r['status']} |" for r in repos]
        md.append(f"\n### Top 3 试跑\n- dotlottie-web {T2B['dotlottie_web']} + dotlottie-js {T2A['dotlottie_js']}：.lottie {T2A['lottie_bytes']} 字节；加载 {T2B['loadMs']} ms；状态机 {T2B['s0']} → {T2B['s1']} → {T2B['s2']}；点击 {T2B['s3click']}；主题像素 {T2B['heartDefault']} → {T2B['heartNight']}\n- lottie-web {T1['lottie_web']}：帧数 {T1['frames_match']}/{N}，逐帧变化 {T1['animated']}/{N}，标记段 {T1['segments_ok']}/{T1['segments_total']}，页面错误 {T1['page_errors']}\n- lottie-spec 1.0.1 schema：{T5['valid']}/{T5['total']} 通过；反向对照 " + "；".join(f"{x['case']} → {'拒绝' if x['rejected'] else '未拒绝'}" for x in neg) + f"\n- 加测 rlottie：IoU 最低 {T3['iou_min']} / 平均 {T3['iou_mean']}；GIF {T3['gif_total']} 字节 vs gzip JSON {T3['gzip_total']} 字节（{T3['gif_over_gzip']}×）\n- 加测 Rive 运行时 {T4['rive_canvas']}：vehicles.riv 加载 {T4['loadMs']} ms，状态机 {T4['stateMachines']}，输入 {T4['inputs']}；自制 .riv 受限（需 Rive 编辑器）\n- 同屏实例：" + "；".join(f"{x['renderer']} {x['n']} 个 {x['fps']} fps" for x in T6['runs']))
        for r in repos:
            md += ["", f"#### #{r['rank']:02d} {r['name']}", f"- 核心机制：{r['mech']}", f"- 可借用：{r['borrow']}", f"- 位置与调度：{r['where']}", f"- 证据：{r['ev']}", f"- 图：diagrams/repo-{r['rank']:02d}.svg", f"- 试跑：{BT}{r['cmd']}{BT}"]
        md.append("\n最值得移植：dotLottie / Rive 的「输入 → 守卫 → 状态（播放段）」状态机。三分支总图：diagrams/branch-flows.svg。\n")
    else:
        md.append(render_blocks(s["blocks"], md=True)); md.append("")
    if s["id"] == "principles":
        md.append("## 05 网站与预览台"); md.append(f"素材预览台：{N} 个原创 Lottie 素材，按 {len(set(it['cat'] for it in MAN['items']))} 类筛选；速度、循环、4 套主题、逐帧拖动；触发 / 布尔 / 数值输入；显示帧数、时长、字节数；下载当前主题 JSON；Web / React / 小程序接入代码。视觉：孔版印刷（米黄再生纸 + 荧光粉 + 联邦蓝两色套印，轻微错位与网点，平涂）。部署：gh-pages 分支，无自定义 Actions。\n")
md.append("## 07 20 项风险\n\n| # | 风险 | 做法 | 检测信号 |\n|---|---|---|---|"); md += [f"| {i+1} | {a} | {b} | {c} |" for i, (a, b, c) in enumerate(RISKS)]
md.append("\n## 08 思维模型\n\n| # | 模型 | 落点 | 核对 |\n|---|---|---|---|"); md += [f"| {i+1} | {a} | {b} | {c} |" for i, (a, b, c) in enumerate(MODELS)]
md.append("\n补充："); md += [f"- {a}：{b}" for a, b in EXTRA]
md.append("\n## 09 五轮迭代"); md += [f"- R{x['r']} {x['title']}：{x['change']}（检查：{x['check']} → {x['result']}）" for x in ROUNDS]
md.append("\n## 10 价值、有效性与数据验证\n"); md.append(render_blocks(VERIFY, md=True))
(ROOT/"report.md").write_text("\n".join(md), encoding="utf-8")
print("built", len(repos), N, GZ, (ROOT/"index.html").stat().st_size, (ROOT/"report.md").stat().st_size)
