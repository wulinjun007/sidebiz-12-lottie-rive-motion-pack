# -*- coding: utf-8 -*-
"""Build the Motion Pack 12 site (index.html, research.html, pack-data.js, zip).

Run: python3 _gen_site.py
Data sources: pack/manifest.json, pack/*.json, trials/*_out.json, samples/*.json,
_content.py, _sections.py, _design_refs.py. No network access is required.
"""
import hashlib
import html
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from _content import REPOS, EXCLUDED
from _sections import S, RISKS, MODELS, EXTRA
from _design_refs import DESIGN_REFS, DESIGN_CATS

E = html.escape
REPO_URL = "https://github.com/wulinjun007/sidebiz-12-lottie-rive-motion-pack"
SITE_URL = "https://wulinjun007.github.io/sidebiz-12-lottie-rive-motion-pack/"

def asset_v(name):
    return hashlib.md5((ROOT / name).read_bytes()).hexdigest()[:8]

CSS_V = asset_v("styles.css")
JS_V = asset_v("app.js")

# ---------------------------------------------------------------- data
repos = []
for r in REPOS:
    (name, sha, date, stars, lic, fit, collab, track, maint, status,
     mech, borrow, where, ev, cmd, ctrl) = r
    repos.append(dict(name=name, sha=sha, date=date, stars=stars, lic=lic,
                      fit=fit, collab=collab, track=track, maint=maint,
                      score=fit + collab + track + maint, status=status,
                      mech=mech, borrow=borrow, where=where, ev=ev, cmd=cmd,
                      ctrl=ctrl))
repos.sort(key=lambda x: (-x["score"], -x["stars"]))
for i, r in enumerate(repos, 1):
    r["rank"] = i
(ROOT / "samples" / "ranked-repos.json").write_text(
    json.dumps(repos, ensure_ascii=False, indent=1), encoding="utf-8")

FULL = json.loads((ROOT / "samples" / "full-shas.json").read_text(encoding="utf-8"))
TR = {k: json.loads((ROOT / "trials" / f"{k}_out.json").read_text(encoding="utf-8"))
      for k in ["t1", "t2a", "t2b", "t3", "t4", "t5", "t6"]}
T1, T2A, T2B, T3, T4, T5, T6 = (TR[k] for k in ["t1", "t2a", "t2b", "t3", "t4", "t5", "t6"])
NEG = T5["negative_controls"]
NEG_REJECTED = sum(1 for x in NEG if x["rejected"])
MAN = json.loads((ROOT / "pack" / "manifest.json").read_text(encoding="utf-8"))
ITEMS = MAN["items"]
ITEM = {it["id"]: it for it in ITEMS}
FILES = {it["id"]: json.loads((ROOT / "pack" / it["file"]).read_text(encoding="utf-8"))
         for it in ITEMS}
(ROOT / "pack-data.js").write_text(
    "window.PACK=" + json.dumps(dict(manifest=MAN, files=FILES),
                                ensure_ascii=False, separators=(",", ":")) + ";",
    encoding="utf-8")

ROUNDS = json.loads((ROOT / "iterations" / "rounds.json").read_text(encoding="utf-8"))
DESIGN = json.loads((ROOT / "samples" / "design-repos.json").read_text(encoding="utf-8"))

N = len(ITEMS)
SZ = sorted(it["bytes"] for it in ITEMS)
GZ = T3["gzip_total"]
T6_240 = {r["renderer"]: r for r in T6["runs"] if r["n"] == 240}
T3_BY_ID = {x["id"]: x for x in T3["items"]}

# zip of the actual pack for one-click download
ZIP_PATH = ROOT / "pack" / "motion-pack-12.zip"
with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as z:
    for fn in ["manifest.json", "recolor.js", "LICENSE-草案.md"] + [it["file"] for it in ITEMS]:
        z.write(ROOT / "pack" / fn, "motion-pack-12/" + fn)
    z.writestr(
        "motion-pack-12/README.txt",
        "Motion Pack 12\n"
        "12 个原创 Lottie 微动效（manifest.json 写明帧数、标记段、输入与色槽）。\n"
        "recolor.js 可换 4 套主题；LICENSE-草案.md 为授权草案，正式使用前请确认。\n"
        "预览台：https://wulinjun007.github.io/sidebiz-12-lottie-rive-motion-pack/\n"
        "源码与质检：https://github.com/wulinjun007/sidebiz-12-lottie-rive-motion-pack\n"
    )

# ---------------------------------------------------------------- helpers
def kb(n):
    return f"{n / 1000:.1f} KB"

def stars_fmt(n):
    if n >= 100000:
        return f"{n / 1000:.0f}k"
    if n >= 1000:
        return f"{n / 1000:.1f}".rstrip("0").rstrip(".") + "k"
    return str(n)

def lic_fmt(lic):
    return {"NOASSERTION": "自定义", "未声明": "未声明"}.get(lic, lic)

def icon(name, cls=""):
    c = f' class="icon {cls}"' if cls else ' class="icon"'
    return f'<svg{c} aria-hidden="true"><use href="#i-{name}"></use></svg>'

SPRITE = """
<svg class="svg-sprite" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" focusable="false">
  <symbol id="i-arrow" viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"/></symbol>
  <symbol id="i-arrow-down" viewBox="0 0 24 24"><path d="M12 5v14M6 13l6 6 6-6"/></symbol>
  <symbol id="i-arrow-up" viewBox="0 0 24 24"><path d="M12 19V5M6 11l6-6 6 6"/></symbol>
  <symbol id="i-check" viewBox="0 0 24 24"><path d="M4.5 12.5l5 5L19.5 6.5"/></symbol>
  <symbol id="i-download" viewBox="0 0 24 24"><path d="M12 3v12M7 10l5 5 5-5M5 20h14"/></symbol>
  <symbol id="i-copy" viewBox="0 0 24 24"><rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2"/></symbol>
  <symbol id="i-search" viewBox="0 0 24 24"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></symbol>
  <symbol id="i-menu" viewBox="0 0 24 24"><path d="M4 7h16M4 12h16M4 17h16"/></symbol>
  <symbol id="i-close" viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></symbol>
  <symbol id="i-play" viewBox="0 0 24 24"><path d="M8 5.5l10 6.5-10 6.5z" fill="currentColor" stroke="none"/></symbol>
  <symbol id="i-replay" viewBox="0 0 24 24"><path d="M4 12a8 8 0 1 0 2.3-5.6L4 8.7M4 4v4.7h4.7"/></symbol>
  <symbol id="i-external" viewBox="0 0 24 24"><path d="M8 16L16 8M9 8h7v7"/></symbol>
  <symbol id="i-github" viewBox="0 0 24 24"><path fill="currentColor" stroke="none" d="M12 .3a12 12 0 0 0-3.8 23.4c.6.1.8-.3.8-.6v-2.2c-3.3.7-4-1.6-4-1.6-.5-1.4-1.3-1.8-1.3-1.8-1.1-.7.1-.7.1-.7 1.2.1 1.8 1.2 1.8 1.2 1 1.8 2.8 1.3 3.5 1 .1-.8.4-1.3.7-1.6-2.7-.3-5.5-1.3-5.5-5.9 0-1.3.5-2.4 1.2-3.2-.1-.3-.5-1.5.1-3.2 0 0 1-.3 3.3 1.2a11.5 11.5 0 0 1 6 0c2.3-1.5 3.3-1.2 3.3-1.2.6 1.7.2 2.9.1 3.2.8.8 1.2 1.9 1.2 3.2 0 4.6-2.8 5.6-5.5 5.9.4.4.8 1.1.8 2.2v3.3c0 .3.2.7.8.6A12 12 0 0 0 12 .3"/></symbol>
</svg>
"""

def favicon():
    svg = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'>"
           "<defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'>"
           "<stop offset='0' stop-color='%235b7cfa'/><stop offset='1' stop-color='%23ff5fa2'/>"
           "</linearGradient></defs><rect width='64' height='64' rx='16' fill='url(%23g)'/>"
           "<path d='M20 20l12 12-12 12M34 20l12 12-12 12' fill='none' stroke='white' stroke-width='6' stroke-linecap='round' stroke-linejoin='round'/></svg>")
    return "data:image/svg+xml," + svg

def head(title, desc, page):
    return f"""<!doctype html>
<html lang="zh-CN" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="theme-color" content="#070708">
<meta property="og:type" content="website">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{SITE_URL}{'' if page == 'index' else 'research.html'}">
<meta property="og:image" content="{SITE_URL}og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="750">
<meta property="og:locale" content="zh_CN">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{SITE_URL}og.png">
<link rel="icon" href="{favicon()}">
<script>document.documentElement.className='js';setTimeout(function(){{if(!window.__mpReady)document.documentElement.classList.add('no-reveal')}},1800);</script>
<link rel="stylesheet" href="styles.css?v={CSS_V}">
</head>
"""

def header_html(is_research=False):
    def href(anchor):
        return f"index.html{anchor}" if is_research else anchor
    links = [("#pack", "动效"), ("#design", "细节"), ("#playground", "预览台"),
             ("#evidence", "质检"), ("#global", "生态"), ("#references", "50 参考"), ("#notes", "研究")]
    nav = "".join(f'<a class="nav-link" href="{href(a)}">{t}</a>' for a, t in links)
    mnav = "".join(f'<a href="{href(a)}">{t}</a>' for a, t in links)
    brand_href = "index.html" if is_research else "#top"
    return f"""
<a class="skip-link" href="#main">跳到正文</a>
<header class="site-header" id="siteHeader">
  <div class="wrap nav-inner">
    <a class="brand" href="{brand_href}" aria-label="Motion Pack 12 首页">
      <span class="brand-mark" aria-hidden="true">{icon("play")}</span>
      <span class="brand-name">Motion Pack <b>12</b></span>
    </a>
    <nav class="nav-links" aria-label="页面导航">{nav}</nav>
    <div class="nav-actions">
      <a class="nav-gh" href="{REPO_URL}" target="_blank" rel="noopener" aria-label="GitHub 仓库">{icon("github")}<span>GitHub</span></a>
      <a class="btn btn-primary btn-xs nav-dl" href="pack/motion-pack-12.zip" download>下载 .zip</a>
      <button class="menu-btn" id="menuBtn" type="button" aria-label="打开菜单" aria-expanded="false" aria-controls="mobileMenu">{icon("menu")}</button>
    </div>
  </div>
  <div class="scroll-progress" id="scrollProgress" aria-hidden="true"></div>
</header>
<div class="mobile-menu" id="mobileMenu" hidden>
  <nav aria-label="移动端导航">{mnav}</nav>
  <div class="mm-actions">
    <a class="btn btn-primary btn-lg" href="pack/motion-pack-12.zip" download>{icon("download")}下载素材包 .zip</a>
    <a class="btn btn-ghost btn-lg" href="{REPO_URL}" target="_blank" rel="noopener">{icon("github")}GitHub 仓库</a>
  </div>
</div>
"""

# ---------------------------------------------------------------- theme UI
THEMES_UI = [
    ("联邦蓝（默认）", "联邦蓝", ["#2F5BEA", "#FF4F9A", "#1FA971"]),
    ("荧光粉", "荧光粉", ["#E8318A", "#2F5BEA", "#1FA971"]),
    ("墨色单色", "墨色单色", ["#1E2430", "#6E6E73", "#D5D2CA"]),
    ("座舱夜间", "座舱夜间", ["#6FA8FF", "#FFB547", "#45C08A"]),
]

def swatch_dots(dots):
    return "".join(f'<i style="background:{c}"></i>' for c in dots)

# ---------------------------------------------------------------- hero
HERO_HTML = f"""
<main id="main">
<section class="hero" id="top">
  <div class="hero-bg" aria-hidden="true"></div>
  <div class="wrap hero-grid">
    <div class="hero-copy">
      <p class="eyebrow hero-eyebrow" data-reveal><span class="pulse-dot" aria-hidden="true"></span>MOTION PACK 12<span class="sep">/</span>可交互 Lottie 微动效</p>
      <h1 data-reveal style="--d:.06s">小动效，<br><span class="grad">大反馈。</span></h1>
      <p class="hero-lead" data-reveal style="--d:.12s">12 个为真实产品打磨的 Lottie 微动效。每个都带<b>输入定义</b>、<b>标记段</b>与<b>主题色</b>，过三道质检，gzip 合计只有 <b>5.7 KB</b>。</p>
      <div class="hero-cta" data-reveal style="--d:.18s">
        <a class="btn btn-primary btn-lg" href="#playground">打开预览台 {icon("arrow-down")}</a>
        <a class="btn btn-ghost btn-lg" href="#pack">先看 12 个动效</a>
      </div>
      <p class="hero-note" data-reveal style="--d:.22s">无需登录 · 本地运行 · 支持键盘与减少动态效果</p>
      <dl class="hero-facts" data-reveal style="--d:.28s">
        <div><dt>12</dt><dd>个原创动效<span>7 类触发方式</span></dd></div>
        <div><dt>5.7 KB</dt><dd>gzip 合计<span>单个 {kb(SZ[0])}–{kb(SZ[-1])}</span></dd></div>
        <div><dt>3 道</dt><dd>公开质检<span>原始数据可复跑</span></dd></div>
      </dl>
    </div>
    <div class="hero-visual" data-reveal style="--d:.14s">
      <div class="stage-main" id="heroStage" data-glow>
        <div class="stage-head">
          <span class="file-chip"><i aria-hidden="true"></i>like-heart.json</span>
          <span class="mono">Lottie · 60 fps</span>
        </div>
        <div class="stage-canvas">
          <div class="stage-aura" aria-hidden="true"></div>
          <button class="hero-heart" id="heroHeart" type="button" aria-label="点一下，播放点赞动效">
            <span class="hero-lottie" id="heroLottie" aria-hidden="true"></span>
            <span class="hero-tap-hint">{icon("play")}点一下 <em>trigger tap</em></span>
          </button>
          <span class="hero-count" id="heroCount" aria-live="polite">tap × 0</span>
        </div>
        <div class="stage-foot">
          <div class="spec"><span>输入</span><b>trigger · tap</b></div>
          <div class="spec"><span>时长</span><b>{ITEM["like-heart"]["ms"]} ms</b></div>
          <div class="spec"><span>体积</span><b>{kb(ITEM["like-heart"]["bytes"])}</b></div>
        </div>
      </div>
      <button class="float-toggle" id="heroToggle" type="button" role="switch" aria-checked="false" aria-label="切换开关 isOn">
        <span class="ft-lottie" id="heroToggleLottie" aria-hidden="true"></span>
        <span class="ft-copy"><span class="ft-kicker">boolean</span><strong>isOn</strong><span class="ft-state" id="heroToggleState">false</span></span>
        <span class="ft-switch" aria-hidden="true"><i></i></span>
      </button>
      <div class="float-badge">
        <span class="fb-check" aria-hidden="true">{icon("check")}</span>
        <span><b>12 / 12</b><small>schema 通过</small></span>
      </div>
      <p class="hero-caption">不是视频，也不是渲染图。上面是 <code>like-heart.json</code> 正在实时播放。</p>
    </div>
  </div>
  <div class="wrap">
    <ul class="proof-strip" data-reveal aria-label="质检摘要">
      <li><b>12 / 12</b><span>lottie-spec 1.0.1 schema</span></li>
      <li><b>0.980</b><span>双渲染器最低 IoU</span></li>
      <li><b>9 / 9</b><span>标记段读回一致</span></li>
      <li><b>0</b><span>浏览器页面错误</span></li>
    </ul>
  </div>
</section>
"""

# ---------------------------------------------------------------- mosaic
MOSAIC_ORDER = ["like-heart", "toggle-switch", "success-check", "error-cross",
                "load-dots", "load-ring", "empty-box", "hmi-charge-level",
                "icon-menu-close", "icon-play-pause", "hmi-attention", "hmi-voice"]
ACCENTS = {"加载": "blue", "成功": "mint", "失败": "red", "空状态": "violet",
           "开关": "blue", "点赞": "pink", "图标变形": "violet", "HMI 提示": "amber"}

def input_short(it):
    if not it["inputs"]:
        return "loop · 自动循环" if it["loop"] else "播放一次"
    t, name, _ = it["inputs"][0]
    return f"{t} · {name}"

tiles = []
for idx, aid in enumerate(MOSAIC_ORDER):
    it = ITEM[aid]
    acc = ACCENTS.get(it["cat"], "blue")
    span = " span-6" if aid in ("like-heart", "hmi-charge-level") else ""
    feat = " is-feature" if span else ""
    charge = ""
    if aid == "hmi-charge-level":
        charge = ('<div class="mc-range-wrap"><label for="mcCharge">level <output id="mcChargeO">60</output></label>'
                  '<input class="mc-range" id="mcCharge" type="range" min="0" max="100" step="1" value="60" aria-label="拖动电量 level"></div>')
    tiles.append(f"""
      <article class="motion-card{span}{feat} accent-{acc}" data-anim="{aid}" data-reveal style="--d:{(idx % 4) * 0.05:.2f}s">
        <button class="mc-btn" type="button" data-open-anim="{aid}" aria-label="在预览台打开：{E(it["name"])}"></button>
        <div class="mc-top"><span class="mc-cat"><i aria-hidden="true"></i>{E(it["cat"])}</span><span class="mc-dur">{it["ms"]} ms</span></div>
        <div class="mc-visual"><div class="mc-lottie" data-lottie="{aid}" aria-hidden="true"></div></div>
        {charge}
        <div class="mc-body">
          <div><h3 class="mc-name">{E(it["name"])}</h3><p class="mc-meta">{input_short(it)}<span class="sep">·</span><span class="mc-size">{kb(it["bytes"])}</span></p></div>
          <span class="mc-go" aria-hidden="true">{icon("arrow")}</span>
        </div>
      </article>""")

MOSAIC_HTML = f"""
<section class="section section-pack" id="pack">
  <div class="wrap">
    <header class="section-head split" data-reveal>
      <div>
        <p class="eyebrow"><span class="num">01</span>THE PACK</p>
        <h2 class="display">12 个瞬间，<br>一套系统。</h2>
      </div>
      <div class="head-aside">
        <p class="lead">从加载、成功、失败到开关、点赞与 HMI 提示。每一个都按<b>触发方式</b>设计，而不是一段只能从头播到尾的视频。</p>
        <p class="micro-hint"><span class="hint-dot" aria-hidden="true"></span>悬停或聚焦重播 · 点按进入预览台</p>
      </div>
    </header>
    <div class="mosaic" aria-label="12 个原创 Lottie 动效">
      {"".join(tiles)}
      <article class="motion-card span-6 cta-tile" data-reveal>
        <span class="cta-kicker">NO. 13?</span>
        <h3>没有第 13 个。<br>每一个都留下来。</h3>
        <p>不堆数量。12 个覆盖高频反馈，每个都能调、能停、能换色。</p>
        <a class="btn btn-primary btn-sm" href="#playground">进入预览台 {icon("arrow")}</a>
      </article>
    </div>
  </div>
</section>
"""

# ---------------------------------------------------------------- design (light)
ratio_dots = '<i class="is-json"></i>' + '<i></i>' * 81
THEME_SWATCHES = "".join(
    f'<button class="swatch" type="button" data-demo-theme="{E(k)}" aria-pressed="{"true" if i == 0 else "false"}">'
    f'<span class="swatch-dots" aria-hidden="true">{swatch_dots(dots)}</span><span>{E(short)}</span></button>'
    for i, (k, short, dots) in enumerate(THEMES_UI))

CRAFT_CURVE = """
<svg viewBox="0 0 220 86" class="curve-svg" aria-hidden="true">
  <path d="M6 80H214M6 80V6" class="curve-axis"/>
  <path d="M6 80H62M6 80V24" class="curve-axis" opacity=".5"/>
  <path d="M6 80 C 42 6, 74 6, 214 6" class="curve-line"/>
  <circle cx="214" cy="6" r="4.5" class="curve-dot"/>
</svg>
"""

def timing_row(label, ms, pct, cls=""):
    return (f'<div class="timing-row {cls}"><span class="t-label">{label}</span>'
            f'<div class="t-track"><i style="width:{pct:.1f}%"></i></div>'
            f'<span class="t-val">{ms} ms</span></div>')

DESIGN_HTML = f"""
<section class="section theme-light section-design" id="design">
  <div class="wrap">
    <header class="section-head split" data-reveal>
      <div>
        <p class="eyebrow"><span class="num">02</span>DESIGNED TO SHIP</p>
        <h2 class="display">轻，是设计出来的。</h2>
      </div>
      <div class="head-aside">
        <p class="lead">小不是删出来的。体积、节奏、主题和驾驶场景，从生成时就被写进同一套 token。</p>
      </div>
    </header>

    <div class="design-grid">
      <article class="dcard dcard-size" data-reveal>
        <div class="dcard-head"><span class="dcard-tag">体积 / SIZE</span><span class="dcard-hint">同样 12 个动效</span></div>
        <div class="size-top">
          <div class="size-big" aria-label="82 倍">82<span>×</span></div>
          <div class="size-copy">
            <h3>比 GIF 轻 82 倍。</h3>
            <p>gzip 后的 JSON 合计 <b>5,669 字节</b>；同样的动效导出成 120px GIF，是 <b>466,612 字节</b>。</p>
          </div>
        </div>
        <div class="ratio-dots" aria-hidden="true">{ratio_dots}</div>
        <div class="ratio-legend">
          <span><i class="dot-json"></i>JSON · 5,669 B <em>gzip</em></span>
          <span><i class="dot-gif"></i>GIF · 466,612 B</span>
          <span class="ratio-note">每个点 ≈ GIF 体积的 1/82</span>
        </div>
      </article>

      <article class="dcard dcard-timing" data-reveal style="--d:.06s">
        <div class="dcard-head"><span class="dcard-tag">节奏 / TIMING</span><span class="dcard-hint">来自方向 08 motion token</span></div>
        <h3>先有反馈，<br>再有完整动画。</h3>
        <div class="timing" role="img" aria-label="时长：fast 120 毫秒，base 200 毫秒，slow 320 毫秒，HMI 上限 300 毫秒">
          {timing_row("fast", 120, 37.5)}
          {timing_row("base", 200, 62.5, "is-base")}
          {timing_row("HMI max", 300, 93.75, "is-hmi")}
          {timing_row("slow", 320, 100)}
        </div>
        <p class="dcard-foot">开关 200 ms · 成功 667 ms（主反馈在 200 ms 内出现）· 注意脉冲 300 ms × 2 后停住。</p>
      </article>

      <article class="dcard dcard-themes" data-reveal>
        <div class="dcard-head"><span class="dcard-tag">主题 / THEMES</span><span class="dcard-hint">实时换色</span></div>
        <h3>换一套颜色，<br>不用重做文件。</h3>
        <div class="theme-demo" id="themeDemo" style="--demo-bg:#FFFFFF;--demo-fg:#1E2430">
          <div class="theme-stage"><div class="theme-lottie" id="themeLottie" aria-hidden="true"></div></div>
          <div class="theme-info"><span class="theme-now" id="themeNow">联邦蓝</span><span class="theme-sub">like-heart · 实时 recolor</span></div>
        </div>
        <div class="theme-swatches" role="group" aria-label="选择主题色">{THEME_SWATCHES}</div>
        <p class="dcard-foot">7 个色槽 + <code>recolor.js</code>，只改 JSON 里的颜色，不重新导出动画。</p>
      </article>

      <article class="dcard dcard-hmi" data-reveal style="--d:.06s">
        <div class="dcard-head"><span class="dcard-tag">场景 / HMI</span><span class="dcard-hint">驾驶中可降级</span></div>
        <div class="hmi-grid">
          <div class="hmi-copy">
            <h3>该停的时候，<br>它会停。</h3>
            <p>停车时，注意脉冲播 2 次后停住；行车时，直接停在第 0 帧，用静态图标替代动效。</p>
            <ul class="chip-list">
              <li>不循环</li><li>不抖动</li><li>可静态</li>
            </ul>
            <p class="hmi-small">失败动效可去掉抖动段；电量用数值直接定位到帧。</p>
          </div>
          <div class="hmi-demo">
            <div class="hmi-stage" id="hmiStage">
              <div class="hmi-lottie" id="hmiLottie" aria-hidden="true"></div>
              <span class="hmi-state" id="hmiState">第 0 帧 · 静态</span>
            </div>
            <div class="hmi-controls">
              <div class="seg" role="group" aria-label="驾驶场景">
                <button class="seg-btn" type="button" data-hmi="park" aria-pressed="false">停车</button>
                <button class="seg-btn is-active" type="button" data-hmi="drive" aria-pressed="true">行车</button>
              </div>
              <button class="replay-btn" id="hmiReplay" type="button">{icon("replay")}重播</button>
            </div>
          </div>
        </div>
      </article>

      <article class="dcard dcard-inputs" data-reveal>
        <div class="dcard-head"><span class="dcard-tag">输入 / INPUTS</span><span class="dcard-hint">命名沿用 Rive 状态机规则</span></div>
        <div class="inputs-intro">
          <h3>不是一段视频，<br>是一组可以调用的状态。</h3>
          <p>买家常问「这个动效我怎么接、什么时候停」。答案写在文件旁边的 <code>manifest.json</code> 里。</p>
        </div>
        <div class="input-grid">
          <div class="input-item">
            <div class="iv iv-trigger" aria-hidden="true">
              <span class="iv-btn">tap</span><span class="iv-arrow">→</span>
              <span class="iv-track"><i></i><i></i><i></i><i></i></span>
            </div>
            <h4>Trigger <code>tap</code></h4>
            <p>按一下，从标记段起点播一次，停住。</p>
            <span class="iv-examples">点赞 · 成功 · 失败 · 提醒</span>
          </div>
          <div class="input-item">
            <div class="iv iv-boolean" aria-hidden="true">
              <span class="iv-switch"><i></i></span>
              <span class="iv-bool"><b>true</b><em>→ to-on</em><b>false</b><em>→ to-off</em></span>
            </div>
            <h4>Boolean <code>isOn</code></h4>
            <p>两态来回切，不跳帧、不重播整个动画。</p>
            <span class="iv-examples">开关 · 菜单 ↔ 关闭 · 播放 ↔ 暂停</span>
          </div>
          <div class="input-item">
            <div class="iv iv-number" aria-hidden="true">
              <span class="iv-num">level</span>
              <span class="iv-slider"><i style="width:60%"></i><b style="left:60%"></b></span>
              <span class="iv-num-val">60</span>
            </div>
            <h4>Number <code>level</code></h4>
            <p>数值 0–100 直接定位到帧，不播放过程。</p>
            <span class="iv-examples">充电电量 · 进度 · 音量</span>
          </div>
        </div>
      </article>
    </div>

    <div class="craft" data-reveal>
      <div class="craft-head">
        <p class="eyebrow"><span class="num">CRAFT</span>动效细节</p>
        <h3>克制，是动效的一部分。</h3>
      </div>
      <div class="craft-grid">
        <div class="craft-item">
          <div class="craft-visual">{CRAFT_CURVE}<code>cubic-bezier(0.16, 1, 0.3, 1)</code></div>
          <h4>曲线</h4>
          <p>入场快进慢停；按压缩到 0.97。不用夸张弹簧，不让装饰动画抢走注意力。</p>
        </div>
        <div class="craft-item">
          <div class="craft-big">200–600<small>ms</small></div>
          <h4>时长</h4>
          <p>悬停 180–240 ms，区块入场 600–800 ms；一次性提示播完即停，不循环。</p>
        </div>
        <div class="craft-item">
          <div class="craft-big">可中断</div>
          <h4>连点不排队</h4>
          <p>每次触发都从标记段起点重播，不等待上一遍结束，也不阻塞下一次操作。</p>
        </div>
        <div class="craft-item">
          <div class="craft-big">Reduce<br>Motion</div>
          <h4>可降级</h4>
          <p>检测到「减少动态效果」时直接显示结果帧；重要信息不靠动效单独传达。</p>
        </div>
      </div>
    </div>
  </div>
</section>
"""

# ---------------------------------------------------------------- playground
PLAYGROUND_HTML = f"""
<section class="section section-playground" id="playground">
  <div class="wrap">
    <header class="section-head split" data-reveal>
      <div>
        <p class="eyebrow"><span class="num">03</span>PLAYGROUND</p>
        <h2 class="display">亲手按一下。</h2>
      </div>
      <div class="head-aside">
        <p class="lead">选一个动效，切主题、调速度、拖帧、触发输入，再复制接入代码或下载当前主题的 JSON。全部在浏览器本地运行。</p>
      </div>
    </header>

    <noscript><p class="callout">预览台需要 JavaScript。素材文件仍可在 <a href="pack/manifest.json">manifest.json</a> 与 <a href="{REPO_URL}">GitHub 仓库</a> 查看。</p></noscript>

    <div class="studio" data-reveal>
      <aside class="picker-panel" aria-label="素材选择">
        <div class="picker-head">
          <div><span class="panel-kicker">素材库</span><h3>12 个动效</h3></div>
          <span class="count-pill" id="pickerCount" aria-live="polite">12</span>
        </div>
        <div class="filters pg-filters" id="pgFilters" role="group" aria-label="按类别筛选"></div>
        <div class="picker-grid" id="pickerGrid"></div>
      </aside>

      <div class="stage-card">
        <div class="stage-viewport" id="stageViewport">
          <div class="sv-top">
            <div class="sv-title"><span class="sv-cat" id="stageCat">点赞</span><h3 id="stageFileName">like-heart.json</h3></div>
            <div class="sv-meta mono" id="stageMeta">36 帧 · 600 ms</div>
          </div>
          <button class="stage-playarea" id="stagePlay" type="button" aria-label="播放当前动效">
            <span id="stage" aria-hidden="true"></span>
            <span class="stage-hint" id="stageHint">点按触发 tap</span>
          </button>
        </div>

        <div class="studio-controls">
          <div class="ctl-row ctl-themes">
            <span class="ctl-label">主题</span>
            <div class="theme-pills" id="pgThemes" role="group" aria-label="主题色"></div>
            <label class="switch"><input type="checkbox" id="loop"><span class="switch-track" aria-hidden="true"><i></i></span><span>循环</span></label>
          </div>

          <div class="ctl-row ctl-sliders">
            <label class="slider-field"><span>速度</span><input id="spd" type="range" min="0.25" max="2" step="0.25" value="1"><output id="spdO">1×</output></label>
            <label class="slider-field"><span>帧</span><input id="scrub" type="range" min="0" max="35" step="1" value="0"><output id="frO">0 / 36</output></label>
          </div>

          <div class="ctl-row ctl-inputs">
            <div class="inputs" id="inputs" aria-label="交互输入"></div>
            <p class="hmi-note" id="hmiNote"></p>
          </div>

          <div class="ctl-row ctl-actions">
            <div class="actions-left">
              <button class="btn btn-primary btn-sm" id="dl" type="button">{icon("download")}下载 JSON <span class="btn-sub">当前主题</span></button>
              <a class="btn btn-ghost btn-sm" href="pack/manifest.json" download>manifest.json</a>
              <a class="btn btn-ghost btn-sm" href="pack/recolor.js" download>recolor.js</a>
            </div>
            <span class="size-note mono" id="sizeNote"></span>
          </div>

          <div class="code-card">
            <div class="code-head">
              <div class="code-tabs" role="group" aria-label="接入代码">
                <button class="code-tab is-active" type="button" data-code="web" aria-pressed="true">Web</button>
                <button class="code-tab" type="button" data-code="react" aria-pressed="false">React</button>
                <button class="code-tab" type="button" data-code="mp" aria-pressed="false">微信小程序</button>
              </div>
              <button class="copy-btn" id="copy" type="button">{icon("copy")}<span>复制</span></button>
            </div>
            <pre tabindex="0" aria-label="接入代码"><code id="snippet"></code></pre>
          </div>
        </div>
      </div>
    </div>
    <p class="studio-footnote">小程序示例未在微信开发者工具中实测；本包不含 Rive 的 <code>.riv</code> 文件。 <a href="#evidence">查看质检数据 {icon("arrow-down")}</a></p>
  </div>
</section>
"""

# ---------------------------------------------------------------- evidence
def iou_rows():
    rows = []
    for it in ITEMS:
        d = T3_BY_ID[it["id"]]
        iou = d["iou"]
        w = max(8.0, min(100.0, (iou - 0.95) / 0.05 * 100))
        rows.append(
            f'<div class="iou-row" title="{E(it["id"])} · IoU {iou:.3f}">'
            f'<span class="iou-name">{E(it["name"])}</span>'
            f'<span class="iou-track"><i style="width:{w:.1f}%"></i></span>'
            f'<b class="iou-val">{iou:.3f}</b></div>')
    return "".join(rows)

T6_MAP = {(r["renderer"], r["n"]): r for r in T6["runs"]}
stress_rows = ""
for n in [12, 48, 120, 240]:
    s, c = T6_MAP[("svg", n)], T6_MAP[("canvas", n)]
    hl = ' class="is-max"' if n == 240 else ""
    stress_rows += (f'<tr{hl}><th scope="row">{n} 个</th>'
                    f'<td>{s["fps"]:.1f} fps<small>{s["initMs"]:.1f} ms 初始化</small></td>'
                    f'<td>{c["fps"]:.1f} fps<small>{c["initMs"]:.1f} ms 初始化</small></td>'
                    f'<td>{s["longTasks"]} / {c["longTasks"]}</td></tr>')

EVIDENCE_HTML = f"""
<section class="section section-evidence" id="evidence">
  <div class="wrap">
    <header class="section-head split" data-reveal>
      <div>
        <p class="eyebrow"><span class="num">04</span>VERIFIED, NOT VIBES</p>
        <h2 class="display">不是渲染图，<br>是跑过的数据。</h2>
      </div>
      <div class="head-aside">
        <p class="lead">文件能不能播、颜色对不对、会不会只在一个播放器里正常——三道质检公开在 <code>trials/</code>，任何人都能复跑。</p>
      </div>
    </header>

    <div class="kpi-grid">
      <article class="kpi" data-reveal><b class="kpi-num">{T5["valid"]}<span> / {T5["total"]}</span></b><h3>通过 schema</h3><p>lottie-spec {E(T5["spec"])} · Ajv {E(T5["ajv"])}</p></article>
      <article class="kpi" data-reveal style="--d:.05s"><b class="kpi-num">{T3["iou_min"]:.3f}</b><h3>最低轮廓 IoU</h3><p>lottie-web × rlottie · 平均 {T3["iou_mean"]:.3f}</p></article>
      <article class="kpi" data-reveal style="--d:.10s"><b class="kpi-num">{T1["segments_ok"]}<span> / {T1["segments_total"]}</span></b><h3>标记段读回准确</h3><p>停在预期帧 ±1 · 帧数一致 {T1["frames_match"]}/{N}</p></article>
      <article class="kpi" data-reveal style="--d:.15s"><b class="kpi-num">{T1["page_errors"]}</b><h3>浏览器页面错误</h3><p>lottie-web {E(T1["lottie_web"])} · 逐帧有变化 {T1["animated"]}/{N}</p></article>
    </div>

    <ol class="pipeline" data-reveal aria-label="质检流程">
      <li><span class="pl-no">01</span><div><b>确定性生成</b><p><code>pack-gen.mjs</code> 从 token 生成</p></div></li>
      <li><span class="pl-no">02</span><div><b>Schema</b><p>lottie-spec {E(T5["spec"])} · {T5["valid"]}/{T5["total"]} 通过</p></div></li>
      <li><span class="pl-no">03</span><div><b>双渲染器</b><p>lottie-web × rlottie · IoU ≥ {T3["iou_min"]:.3f}</p></div></li>
      <li><span class="pl-no">04</span><div><b>浏览器读回</b><p>帧数 · 标记段 · 主题颜色</p></div></li>
      <li><span class="pl-no">05</span><div><b>打包交付</b><p>JSON · manifest · .lottie</p></div></li>
    </ol>

    <div class="evidence-grid">
      <article class="evidence-card" data-reveal>
        <div class="ec-head"><div><span class="dcard-tag">双渲染器对照</span><h3>同一份 JSON，两套独立渲染器。</h3></div><span class="pill pill-ok">{icon("check")}12 / 12 通过</span></div>
        <p class="ec-sub">lottie-web 与 rlottie 的中间帧轮廓重合度（IoU），刻度 0.95–1.00。最低 {T3["iou_min"]:.3f}，平均 {T3["iou_mean"]:.3f}。</p>
        <div class="iou-grid">{iou_rows()}</div>
      </article>

      <article class="evidence-card" data-reveal style="--d:.06s">
        <div class="ec-head"><div><span class="dcard-tag">同屏压力测试</span><h3>240 个一起播，仍然是约 60 fps。</h3></div><span class="pill pill-neutral">无头 Chrome · 单次</span></div>
        <p class="ec-sub">实例从 12 增到 240 的帧率与初始化耗时。帧率上限受无头模式影响，只看相对变化。</p>
        <div class="table-scroll" role="region" aria-label="同屏实例压力测试数据" tabindex="0">
          <table class="data-table stress-table">
            <thead><tr><th scope="col">实例</th><th scope="col"><i class="leg leg-blue"></i>SVG</th><th scope="col"><i class="leg leg-pink"></i>Canvas</th><th scope="col">长任务</th></tr></thead>
            <tbody>{stress_rows}</tbody>
          </table>
        </div>
        <p class="ec-foot">240 个实例初始化：SVG {T6_240["svg"]["initMs"]:.1f} ms · Canvas {T6_240["canvas"]["initMs"]:.1f} ms。数据来自 <a href="{REPO_URL}/blob/main/trials/t6_out.json" target="_blank" rel="noopener">t6_out.json</a>。</p>
      </article>
    </div>

    <details class="prose-details" data-reveal>
      <summary>复跑质检与原始数据 {icon("arrow-down")}</summary>
      <div class="details-body">
        <p>12 个素材、3 份核心检查（schema、双渲染器、浏览器读回）都在仓库里；命令在 <code>trials/</code> 下，依赖 Node 与 Python 3.11。</p>
        <pre><code>cd trials
node t1_lottie_web.mjs      # 浏览器读回：帧数、标记段、颜色
python t3_rlottie.py        # 第二渲染器 + GIF 体积
node t5_lottie_spec.mjs     # lottie-spec 1.0.1 schema</code></pre>
        <div class="link-row">
          <a class="text-link" href="{REPO_URL}/blob/main/trials/t1_out.json" target="_blank" rel="noopener">t1_out.json {icon("external")}</a>
          <a class="text-link" href="{REPO_URL}/blob/main/trials/t3_out.json" target="_blank" rel="noopener">t3_out.json {icon("external")}</a>
          <a class="text-link" href="{REPO_URL}/blob/main/trials/t5_out.json" target="_blank" rel="noopener">t5_out.json {icon("external")}</a>
          <a class="text-link" href="{REPO_URL}/tree/main/trials" target="_blank" rel="noopener">全部 trials/ {icon("external")}</a>
        </div>
      </div>
    </details>
  </div>
</section>
"""

# ---------------------------------------------------------------- global + GitHub
GLOBAL_CARDS = [
    dict(key="lottiefiles", org="LottieFiles", tag="素材平台 / 运行时",
         title="把动效做成一条完整链路",
         body="素材库、Lottie Creator 与 dotLottie 运行时放在一起。海外开发者找动效、改动效、接动效，往往从这一站开始。",
         borrow="预览必须即时、可换色、能直接下载——不用先读文档。",
         href="https://lottiefiles.com/", link="lottiefiles.com",
         svg='<rect x="3" y="3" width="7" height="7" rx="2"/><rect x="14" y="3" width="7" height="7" rx="2"/><rect x="3" y="14" width="7" height="7" rx="2"/><rect x="14" y="14" width="7" height="7" rx="3.5"/>'),
    dict(key="rive", org="Rive", tag="交互运行时",
         title="把交互写进文件里",
         body="状态机、输入与实时渲染是核心。.riv 文件在 Rive 编辑器里制作，运行时负责把输入映射到状态切换。",
         borrow="输入按 Trigger / Boolean / Number 命名；本包用 Lottie 标记段实现同样的调用方式。",
         href="https://rive.app/", link="rive.app",
         svg='<circle cx="5" cy="12" r="2.5"/><circle cx="19" cy="6" r="2.5"/><circle cx="19" cy="18" r="2.5"/><path d="M7.5 11l9-4M7.5 13l9 4"/>'),
    dict(key="apple", org="Apple HIG · Motion", tag="设计规范",
         title="动效为反馈服务",
         body="有目的、短而准、可取消，并尊重系统的「减少动态效果」。动效不是装饰层，而是反馈的一部分。",
         borrow="一次性提示播完即停；开启 Reduce Motion 时直接给结果帧，不拿动效炫技。",
         href="https://developer.apple.com/design/human-interface-guidelines/motion", link="developer.apple.com",
         svg='<path d="M3 19h18M3 19V4"/><path d="M3 19C8 4 12 4 21 4"/>'),
    dict(key="tokens", org="Material 3 / Fluent 2", tag="设计系统",
         title="把节奏写成 token",
         body="用时长、缓动与层级 token 规范组件行为，让设计稿、代码与验收说同一种语言。",
         borrow="fast 120 / base 200 / slow 320 ms，直接来自方向 08 的 motion token。",
         href="https://m3.material.io/styles/motion/overview", link="m3.material.io",
         svg='<rect x="3" y="3" width="8" height="8" rx="2"/><rect x="13" y="3" width="8" height="8" rx="2"/><rect x="3" y="13" width="8" height="8" rx="2"/><path d="M13 17h8M17 13v8"/>'),
]

def global_card(c, i):
    return f"""
        <article class="global-card" data-reveal style="--d:{i * 0.05:.2f}s">
          <div class="gc-top">
            <span class="gc-icon" aria-hidden="true"><svg viewBox="0 0 24 24">{c["svg"]}</svg></span>
            <span class="gc-tag">{E(c["tag"])}</span>
          </div>
          <span class="gc-org">{E(c["org"])}</span>
          <h3>{E(c["title"])}</h3>
          <p>{E(c["body"])}</p>
          <p class="gc-borrow"><span>借走的</span>{E(c["borrow"])}</p>
          <a class="text-link" href="{c["href"]}" target="_blank" rel="noopener">{E(c["link"])} {icon("external")}</a>
        </article>"""

COMPARE_ROWS = [
    ("输入控制", "触发 / 布尔 / 数值 + 标记段", "需要自己封装 playSegments", "原生状态机与输入", "无"),
    ("换色", "4 套主题 + recolor.js", "改 JSON 色值或重新导出", "编辑器与运行时支持", "重新导出"),
    ("体积（同内容）", "5,669 B（gzip）", "约 5.7 KB（同原始 JSON）", "未做同内容实测", "466,612 B（120px GIF）"),
    ("接入", "Web / React / 小程序示例；多端可直接播 JSON", "播放器覆盖各端", "官方 Web / iOS / Android 运行时", "几乎所有环境"),
    ("交互逻辑", "标记段 + manifest 约定", "写在业务代码里", "内置在文件里", "无"),
    ("制作", "代码生成，脚本可查", "AE / Figma / Lottie Creator 等", "Rive 编辑器（闭源）", "任意动效工具"),
    ("质检", "schema + 双渲染器 + 浏览器读回，公开可复跑", "取决于素材作者", "编辑器预览与人工验收", "无"),
]
compare_html = "".join(
    f'<tr><th scope="row">{E(r[0])}</th><td class="is-us">{E(r[1])}</td><td>{E(r[2])}</td><td>{E(r[3])}</td><td>{E(r[4])}</td></tr>'
    for r in COMPARE_ROWS)

def repo_rows():
    out = []
    for r in repos:
        owner, _, short = r["name"].partition("/")
        st_cls = {"实测通过": "ok", "实测受限": "lim", "源码或文档可见": "doc"}.get(r["status"], "doc")
        extra = " is-extra" if r["rank"] > 6 else ""
        hidden_attr = " hidden" if r["rank"] > 6 else ""
        sha_full = FULL.get(r["name"], r["sha"])
        out.append(f"""
        <details class="repo-item{extra}"{hidden_attr}>
          <summary>
            <span class="repo-rank">{r["rank"]:02d}</span>
            <span class="repo-main">
              <span class="repo-title"><span class="repo-owner">{E(owner)} /</span> <b>{E(short)}</b><span class="pill pill-{st_cls}">{E(r["status"])}</span></span>
              <span class="repo-mech">{E(r["mech"])}</span>
            </span>
            <span class="repo-bar" aria-hidden="true" title="适配 {r["fit"]}/40 · 协同 {r["collab"]}/30 · 追踪 {r["track"]}/20 · 维护 {r["maint"]}/10">
              <i class="rb-fit" style="flex:{r["fit"]}"></i><i class="rb-collab" style="flex:{r["collab"]}"></i><i class="rb-track" style="flex:{r["track"]}"></i><i class="rb-maint" style="flex:{r["maint"]}"></i>
            </span>
            <span class="repo-score">{r["score"]}<small>/100</small></span>
            <span class="repo-chev" aria-hidden="true">{icon("arrow-down")}</span>
          </summary>
          <div class="repo-detail">
            <div><h4>可借用</h4><p>{E(r["borrow"])}</p></div>
            <div><h4>证据</h4><p>{E(r["ev"])}</p></div>
            <div><h4>位置与调度</h4><p>{E(r["where"])}</p></div>
            <div class="repo-cmd"><h4>仓库 · commit</h4><p><a class="text-link" href="https://github.com/{E(r["name"])}" target="_blank" rel="noopener">{E(r["name"])} {icon("external")}</a><br><a class="text-link muted" href="{REPO_URL}/commit/{E(sha_full)}" target="_blank" rel="noopener">commit {E(r["sha"])} · {E(r["date"])} {icon("external")}</a></p><h4>试跑</h4><pre><code>{E(r["cmd"])}</code></pre></div>
          </div>
        </details>""")
    return "".join(out)

EXCLUDED_HTML = "".join(f"<li><b>{E(k)}</b>：{E(v)}</li>" for k, v in EXCLUDED.items())

GLOBAL_GITHUB_HTML = f"""
<section class="section section-global" id="global">
  <div class="wrap">
    <header class="section-head split" data-reveal>
      <div>
        <p class="eyebrow"><span class="num">05</span>WORLDWIDE CONTEXT</p>
        <h2 class="display">同一个问题，<br>世界怎么做？</h2>
      </div>
      <div class="head-aside">
        <p class="lead">海外生态把动效拆成三层：<b>素材</b>、<b>运行时</b>、<b>规范</b>。本包站在素材与运行时之间：开源 Lottie 文件，加上状态机式的输入命名与可复跑的质检。</p>
      </div>
    </header>

    <div class="global-grid">
      {"".join(global_card(c, i) for i, c in enumerate(GLOBAL_CARDS))}
    </div>

    <div class="compare-card" data-reveal>
      <div class="compare-head">
        <div><span class="dcard-tag">定位对照</span><h3>一张表看清它站在哪里。</h3></div>
        <p>对比是定性定位；Rive 与 GIF 没有做同内容实测，因此不比较具体倍数。</p>
      </div>
      <div class="table-scroll" role="region" aria-label="动效方案对比" tabindex="0">
        <table class="compare-table">
          <thead><tr><th scope="col"></th><th scope="col" class="is-us"><span class="us-badge">本包</span>Motion Pack 12</th><th scope="col">普通 Lottie</th><th scope="col">Rive</th><th scope="col">GIF</th></tr></thead>
          <tbody>{compare_html}</tbody>
        </table>
      </div>
    </div>

    <div class="divider" aria-hidden="true"></div>

    <div class="subhead" id="github20" data-reveal>
      <div>
        <p class="eyebrow"><span class="num">05.B</span>GITHUB FIELD STUDY · 20</p>
        <h3 class="display display-sm">20 个关键项目，<br>按对交付的用处排序。</h3>
      </div>
      <div class="head-aside">
        <p class="sub-lead">2026-12-17 核验 · 每个项目取默认分支最新 commit · 7 个本机实测。</p>
        <div class="score-legend" aria-label="评分图例">
          <span><i class="lg-fit"></i>适配 40</span><span><i class="lg-collab"></i>协同 30</span><span><i class="lg-track"></i>追踪 20</span><span><i class="lg-maint"></i>维护 10</span>
        </div>
      </div>
    </div>

    <div class="trial-grid">
      <article class="trial-card" data-reveal>
        <div class="tc-top"><span class="pill pill-ok">{icon("check")}本机实测</span><span class="tc-tool">dotlottie-web {E(T2B["dotlottie_web"])} · dotlottie-js {E(T2A["dotlottie_js"])}</span></div>
        <h3>dotLottie 状态机</h3>
        <b class="tc-big">{T2B["loadMs"]:.0f}<small>ms 加载</small></b>
        <ul class="tc-list">
          <li><code>isOn = true</code> → 状态 on，停在第 {T2B["s1"][1]} 帧</li>
          <li><code>isOn = false</code> → 状态 off，停在第 {T2B["s2"][1]} 帧；点击切换成功</li>
          <li>主题切到夜间：心形像素 {tuple(T2B["heartDefault"][:3])} → {tuple(T2B["heartNight"][:3])}</li>
          <li>开关 + 点赞 7,042 B → 打包 .lottie 后 {T2A["lottie_bytes"]:,} B</li>
        </ul>
      </article>
      <article class="trial-card" data-reveal style="--d:.06s">
        <div class="tc-top"><span class="pill pill-ok">{icon("check")}本机实测</span><span class="tc-tool">lottie-web {E(T1["lottie_web"])}</span></div>
        <h3>浏览器读回</h3>
        <b class="tc-big">{T1["frames_match"]}<small> / {N} 帧数一致</small></b>
        <ul class="tc-list">
          <li>逐帧画面有变化 {T1["animated"]} / {N}</li>
          <li>标记段 {T1["segments_ok"]} / {T1["segments_total"]} 停在预期帧 ±1</li>
          <li>夜间主题颜色读回正确</li>
          <li>页面错误 {T1["page_errors"]}</li>
        </ul>
      </article>
      <article class="trial-card" data-reveal style="--d:.12s">
        <div class="tc-top"><span class="pill pill-ok">{icon("check")}本机实测</span><span class="tc-tool">lottie-spec {E(T5["spec"])} · Ajv {E(T5["ajv"])}</span></div>
        <h3>Schema 校验</h3>
        <b class="tc-big">{T5["valid"]}<small> / {T5["total"]} 通过</small></b>
        <ul class="tc-list">
          <li>schema 编译 {T5["compileMs"]} ms</li>
          <li>反向对照拒绝 {NEG_REJECTED} / {len(NEG)}</li>
          <li>「图层 ty 改成字符串」未被拒：schema 对未知图层宽松</li>
          <li>所以还要配合双渲染器与浏览器读回</li>
        </ul>
      </article>
    </div>

    <div class="repo-list" data-reveal>
      {repo_rows()}
    </div>
    <div class="repo-more">
      <button class="btn btn-ghost btn-sm" id="toggleRepos" type="button" aria-expanded="false">展开其余 {len(repos) - 6} 个项目 {icon("arrow-down")}</button>
    </div>

    <div class="repo-notes">
      <details class="prose-details">
        <summary>统一样题、交付物与通过标准 {icon("arrow-down")}</summary>
        <div class="details-body">
          <p>输入：一份动效清单（12 个，按触发方式分 7 类）和方向 08 的 motion token。处理：token 换算成帧数和缓动 → 脚本生成 Lottie JSON（带标记段和色槽）→ 官方 schema 校验 → lottie-web 与 rlottie 双渲染器对照 → 浏览器读回帧数、标记和主题颜色 → 打包 JSON 与 .lottie（主题 + 状态机）。可选：远程模型帮忙改生成脚本，超时就沿用上一版脚本；人看节奏时可以只退回单个素材。输出：素材包、manifest、预览页、接入示例。</p>
          <div class="two-col">
            <div><h4>交付物</h4><ul><li>12 个 Lottie JSON（单个 {SZ[0]:,}–{SZ[-1]:,} 字节）</li><li>manifest.json：帧数、时长、标记段、输入类型、色槽</li><li>recolor.js：按色槽换主题</li><li>接入示例：Web / React / 微信小程序</li></ul></div>
            <div><h4>通过标准</h4><ol><li>12/12 通过 lottie-spec 1.0.1 schema</li><li>两个渲染器中间帧轮廓 IoU ≥ 0.95</li><li>浏览器读回帧数、标记段与清单一致</li><li>换主题后读回颜色等于主题色</li></ol></div>
          </div>
          <p class="small">评分 = 业务适配 40 + 本地与远程协同 30 + 运行追踪与恢复 20 + 维护与许可 10。Stars 只在同分时排序；查询时间 2026-12-17 05:41–05:52（上海时间）。</p>
        </div>
      </details>
      <details class="prose-details">
        <summary>候选 26 个，实纳 20 个：排除了谁 {icon("arrow-down")}</summary>
        <div class="details-body"><ul>{EXCLUDED_HTML}</ul></div>
      </details>
    </div>
  </div>
</section>
"""

# ---------------------------------------------------------------- references (light)
CAT_DOTS = {"设计规范": 0, "组件与无障碍": 1, "动效运行时": 2, "图标与视觉": 3, "工具与质量": 4}
DESIGN_SORTED = [x for cat in DESIGN_CATS for x in sorted([d for d in DESIGN if d["cat"] == cat], key=lambda d: d["cat_rank"])]

def ref_card(it, active_cat):
    hidden = "" if it["cat"] == active_cat else " hidden"
    ci = CAT_DOTS[it["cat"]]
    archive = '<span class="ref-flag">已归档</span>' if it["archived"] else ""
    search = f'{it["repo"]} {it["cat"]} {it["note"]} {it["lang"]} {it["lic"]}'.lower()
    return f"""
        <a class="ref-item" href="{E(it["url"])}" target="_blank" rel="noopener" data-cat="{E(it["cat"])}" data-search="{E(search)}"{hidden}>
          <div class="ref-top"><span class="ref-cat"><i class="cat-dot cat-{ci}"></i>{E(it["cat"])}</span><span class="ref-stars" title="Stars，核验于 2026-12-17">★ {stars_fmt(it["stars"])}</span></div>
          <h3 class="ref-name"><span>{E(it["repo"])}</span>{archive}</h3>
          <p class="ref-note">{E(it["note"])}</p>
          <div class="ref-meta"><span>{E(lic_fmt(it["lic"]))}</span><span>{E(it["lang"] or "—")}</span></div>
        </a>"""

ref_tabs = "".join(
    f'<button class="ref-tab{" is-active" if cat == "设计规范" else ""}" type="button" data-ref-cat="{E(cat)}" aria-pressed="{"true" if cat == "设计规范" else "false"}">{E(cat)} <span>{sum(1 for d in DESIGN if d["cat"] == cat)}</span></button>'
    for cat in DESIGN_CATS)
ref_tabs += f'<button class="ref-tab" type="button" data-ref-cat="全部" aria-pressed="false">全部 <span>{len(DESIGN)}</span></button>'
ref_cards = "".join(ref_card(it, "设计规范") for it in DESIGN_SORTED)

REFERENCES_HTML = f"""
<section class="section theme-light section-refs" id="references">
  <div class="wrap">
    <header class="section-head split" data-reveal>
      <div>
        <p class="eyebrow"><span class="num">06</span>DESIGN INDEX · 50</p>
        <h2 class="display">站在 50 个开源规范上。</h2>
      </div>
      <div class="head-aside">
        <p class="lead">从设计系统、无障碍、动效运行时到图标与质量工具，按领域精选 50 个 GitHub 项目。每个都写了我们实际借用的那一点。</p>
        <p class="micro-hint">核验 2026-12-17 · Stars 为核验时数据 · 按领域精选，不代表绝对排名</p>
      </div>
    </header>

    <div class="ref-controls" data-reveal>
      <div class="ref-tabs" id="refTabs" role="group" aria-label="按领域筛选">{ref_tabs}</div>
      <label class="ref-search"><span class="sr-only">搜索设计参考</span>{icon("search")}<input id="refSearch" type="search" placeholder="搜索 50 个项目或关键词" autocomplete="off"><button id="refClear" type="button" hidden aria-label="清空搜索">{icon("close")}</button></label>
    </div>
    <div class="ref-count" id="refCount" aria-live="polite">显示 10 / 50 · 设计规范</div>

    <div class="ref-grid" id="refGrid">
      {ref_cards}
    </div>
    <p class="ref-empty" id="refEmpty" hidden>没有匹配的项目。换个关键词，或切回「全部」。</p>

    <div class="borrow-strip" data-reveal>
      <div class="borrow-head"><span class="eyebrow"><span class="num">→</span>落到本站</span><h3>借走的 5 个决定</h3></div>
      <ul class="borrow-list">
        <li><b>焦点可见</b><span>← W3C APG / WCAG</span><p>所有控件可键盘到达，焦点环对比度足够，不靠 hover 才能用。</p></li>
        <li><b>原生语义</b><span>← Radix / Ariakit</span><p>用真正的 button、switch、tab；ARIA 只在需要时加，不堆角色。</p></li>
        <li><b>克制的动效</b><span>← Motion / Apple HIG</span><p>悬停 180–240 ms，区块入场 600–800 ms；Reduce Motion 下直接给结果。</p></li>
        <li><b>token 先行</b><span>← DTCG / Open Props / Material</span><p>颜色、时长、圆角都是变量；改主题只换一组值。</p></li>
        <li><b>细节有据</b><span>← Sonner / Vaul / dotLottie</span><p>关掉的动画不占焦点，连点不排队；状态切换可被读回。</p></li>
      </ul>
    </div>
  </div>
</section>
"""

# ---------------------------------------------------------------- notes + footer
NOTES_HTML = f"""
<section class="section section-notes" id="notes">
  <div class="wrap">
    <header class="section-head split" data-reveal>
      <div>
        <p class="eyebrow"><span class="num">07</span>FIELD NOTES</p>
        <h2 class="display">一个周末产品的<br>7 天验证。</h2>
      </div>
      <div class="head-aside">
        <p class="lead">需求重写、定价假设、风险清单、20 个思维模型与 {len(ROUNDS)} 轮去 AI 味迭代。完整研究档案单独成页，给想看「为什么」的人。</p>
      </div>
    </header>

    <div class="notes-grid">
      <article class="note-card" data-reveal>
        <span class="note-kicker">7 DAYS</span>
        <b class="note-big">7 天</b>
        <h3>从样板到上架草稿</h3>
        <p>D1 出 6 个 → D2 补到 12 个并质检 → D3 预览页与接入示例 → D4 主题与授权 → D5 录 30 秒预览 → D6 决定是否发布 → D7 复盘。每天 ≤ 1.5 小时。</p>
      </article>
      <article class="note-card" data-reveal style="--d:.05s">
        <span class="note-kicker">GO / NO-GO</span>
        <b class="note-big">30 / 5</b>
        <h3>成功线与止损线</h3>
        <p>7 天收藏 ≥ 30 或咨询 ≥ 5，且至少 1 人问到商用授权，继续；收藏 &lt; 10 且咨询 0，就停。只看收藏、咨询和成交，不看浏览和点赞。</p>
        <span class="note-fine">建议值，不是已验证的市场数据</span>
      </article>
      <article class="note-card" data-reveal style="--d:.10s">
        <span class="note-kicker">ITERATIONS</span>
        <b class="note-big">{len(ROUNDS)} 轮</b>
        <h3>去 AI 味迭代</h3>
        <p>从播放方式、手机跳转、文案与数字口径，到对比度、键盘操作，再到这一版视觉重做与信息可扫读。每轮都有脚本或截图检查记录。</p>
      </article>
    </div>

    <div class="notes-cta" data-reveal>
      <div>
        <span class="eyebrow"><span class="num">ARCHIVE</span>完整研究档案</span>
        <h3>把「为什么」也摊开给你看。</h3>
        <p>需求重写、四档年薪的 AI 用法、第一性原理 7 问、100 倍能力分析、20 项风险、20 个思维模型、验证口径与全部迭代记录。</p>
      </div>
      <div class="notes-actions">
        <a class="btn btn-primary btn-lg" href="research.html">阅读研究档案 {icon("arrow")}</a>
        <a class="btn btn-ghost btn-lg" href="{REPO_URL}/tree/main/trials" target="_blank" rel="noopener">原始试跑数据 {icon("external")}</a>
      </div>
    </div>
  </div>
</section>
</main>
"""

FOOTER_HTML = f"""
<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div class="footer-brand">
        <a class="brand" href="#top" aria-label="回到顶部">
          <span class="brand-mark" aria-hidden="true">{icon("play")}</span>
          <span class="brand-name">Motion Pack <b>12</b></span>
        </a>
        <p>把反馈做成看得见的细节。</p>
        <span class="footer-meta">方向 12 · Lottie / Rive 微动效素材包</span>
      </div>
      <nav class="footer-col" aria-label="页面">
        <h4>页面</h4>
        <a href="#pack">12 个动效</a><a href="#design">动效细节</a><a href="#playground">预览台</a><a href="#evidence">质检数据</a>
      </nav>
      <nav class="footer-col" aria-label="生态">
        <h4>生态</h4>
        <a href="#global">全球坐标</a><a href="#github20">GitHub 20 项目</a><a href="#references">50 个设计参考</a><a href="{REPO_URL}" target="_blank" rel="noopener">GitHub 仓库</a>
      </nav>
      <nav class="footer-col" aria-label="档案">
        <h4>档案</h4>
        <a href="research.html">研究档案</a><a href="report.md">原始报告 report.md</a><a href="{REPO_URL}/tree/main/trials" target="_blank" rel="noopener">trials/ 原始数据</a><a href="pack/motion-pack-12.zip" download>下载素材包 .zip</a>
      </nav>
    </div>
    <div class="footer-bottom">
      <span>© 2026 wulinjun007 · 站点与 12 个素材由本人制作</span>
      <span>预览台使用 lottie-web（MIT）· 许可见 <a href="vendor/LICENSE-lottie-web.md">vendor/</a> · 素材授权为草案，正式使用前请确认</span>
    </div>
  </div>
</footer>
"""

def index_html():
    desc = ("Motion Pack 12：12 个带输入定义、可换色、过质检的原创 Lottie 微动效。"
            "实时预览台、Web / React / 小程序接入代码、公开质检数据、全球生态与 50 个开源设计参考。")
    body = f"""{header_html(False)}
{HERO_HTML}
{MOSAIC_HTML}
{DESIGN_HTML}
{PLAYGROUND_HTML}
{EVIDENCE_HTML}
{GLOBAL_GITHUB_HTML}
{REFERENCES_HTML}
{NOTES_HTML}
{FOOTER_HTML}
{SPRITE}
<script src="pack-data.js" defer></script>
<script src="pack/recolor.js" defer></script>
<script src="vendor/lottie_light.min.js" defer></script>
<script src="app.js?v={JS_V}" defer></script>
</body>
</html>
"""
    return head("Motion Pack 12 · 小动效，大反馈。", desc, "index") + body

# ---------------------------------------------------------------- research page
VERIFY_BLOCKS = [
    ("h3", "这个网站的价值"),
    ("ul", [
        "把方向 12 从「卖动效素材」改写成「带输入定义、可换色、质检过的交互动效小包」，并给出 7 天验证方法与止损线。",
        "提供一个可用的预览台：按类别筛选 12 个原创素材，调速度、循环、主题，用触发 / 布尔 / 数值输入试交互，下载当前主题的 JSON，复制接入代码。",
        "每个素材都用开源工具做了三道检查（schema、双渲染器、浏览器读回），结果文件公开在 trials/。",
        "3 个 HMI 提示素材附驾驶场景用法，可直接放进 HMI 作品集。"]),
    ("h3", "有效性怎么验证"),
    ("table", ["要验证什么", "指标", "数据从哪里来", "当前状态"], [
        ["文件合规", f"lottie-spec 1.0.1 schema {T5['valid']}/{T5['total']} 通过", "trials/t5_out.json", "已实测"],
        ["跨播放器一致", f"lottie-web 与 rlottie 轮廓 IoU 最低 {T3['iou_min']}", "trials/t3_out.json", "已实测"],
        ["交互可控", f"标记段 {T1['segments_ok']}/{T1['segments_total']} 停在预期帧；dotLottie 状态机布尔输入切换成功", "t1_out.json、t2b_out.json", "已实测"],
        ["体积优势", f"gzip 后 JSON 合计 {GZ:,} 字节；同内容 GIF {T3['gif_total']:,} 字节", "t3_out.json", "已实测"],
        ["真机 / 小程序", "iOS、Android、微信开发者工具播放", "待测记录", "未开始"],
        ["有人愿意付费", "7 天收藏 / 咨询 / 成交", "平台后台（本人查看）", "未上架"]]),
    ("h3", "必要性怎么判断"),
    ("ul", [
        "已知证据（需求原文，邻近外推，第三方榜单「累计已售」口径）：小红书绘画 / 设计素材 18 个商品累计已售 95,651，中位价 2.99 元；原创可商用底纹样本 7.9 元、累计已售约 1.5 万。",
        "未知：没有 Lottie / Rive 动效包的直接成交样本；国内开发者是否会搜索购买；海外平台需求未调研。",
        "成功线与止损线见 01 ④，都是建议值，不是已验证的市场数据。"]),
    ("h3", "数据、许可证与隐私"),
    ("ul", [
        f"{N} 个素材全部由 src/pack-gen.mjs 从零生成，没有使用、参考任何现成动效库的文件。",
        "预览台里的授权文字是草案，不是法律意见；正式上架前由你本人确认。",
        "预览台用 lottie-web 的 lottie_light 版本（MIT），许可声明放在 vendor/。rlottie-python 为 LGPL，只在本机质检时使用，不打包。",
        "Rive 测试用的是 Rive 官方文档示例文件 vehicles.riv，只在本机运行时测试，不放进仓库、不随素材包分发。",
        "设计参考 50 项的 Stars、许可证与归档状态为 2026-12-17 的 GitHub API 快照，之后会变化。"]),
    ("h3", "证据口径"),
    ("ul", [
        "GitHub 数据取自 2026-12-17 05:41–05:52（上海时间）的查询，Stars 会变化。",
        "试跑耗时为本机单次运行；帧率在无头 Chrome 中测得，换机器会有差异。",
        "定价、倍数和耗时估算都是建议值或推断，已在原处标注。"]),
]

def render_block(b):
    t = b[0]
    if t == "h3":
        return f'<h3 class="prose-h3">{E(b[1])}</h3>'
    if t == "p":
        return f'<p>{E(b[1])}</p>'
    if t == "note":
        return f'<aside class="callout"><b>注</b><span>{E(b[1])}</span></aside>'
    if t == "ul":
        return '<ul class="prose-list">' + "".join(f"<li>{E(x)}</li>" for x in b[1]) + "</ul>"
    if t == "ol":
        return '<ol class="prose-list is-ol">' + "".join(f"<li>{E(x)}</li>" for x in b[1]) + "</ol>"
    if t == "table":
        hd, rows = b[1], b[2]
        ths = '<th scope="col" class="n">#</th>' + "".join(f'<th scope="col">{E(h)}</th>' for h in hd)
        trs = []
        for i, r in enumerate(rows, 1):
            tds = f'<td class="n">{i:02d}</td>' + "".join(f"<td>{E(str(c))}</td>" for c in r)
            trs.append(f"<tr>{tds}</tr>")
        return (f'<div class="table-scroll" role="region" aria-label="数据表" tabindex="0">'
                f'<table class="data-table research-table"><thead><tr>{ths}</tr></thead><tbody>{"".join(trs)}</tbody></table></div>')
    return ""

def research_sections():
    secs = []
    for s in S:
        if s["id"] == "github":
            secs.append(dict(id="github", no=s["no"], title=s["title"], lead=s["lead"], blocks=[
                ("callout", "统一样题、评分明细、Top 3 试跑与 20 个项目卡片在首页「生态」部分；这里保留原始检索时间与排名说明。"),
                ("p", "检索时间 2026-12-17 05:41–05:52（上海时间）。每个项目都用 listCommits 取到默认分支最新 commit，并按适配 40 / 协同 30 / 追踪 20 / 维护 10 加权排序。"),
            ]))
        else:
            secs.append(s)
    secs.append(dict(id="risks", no="07", title="20 项风险：方向 12 × HMI 主线",
                     lead="每一项给出在本方向上的具体做法和可检测信号。",
                     blocks=[("table", ["风险", "本方向做法", "检测信号"], RISKS)]))
    secs.append(dict(id="models", no="08", title="20 个思维模型核对",
                     lead="逐项对照网站内容；原清单缺少动效与交互状态专用的模型，补充 6 个。",
                     blocks=[("table", ["模型", "在方向 12 的落点", "核对"], MODELS),
                             ("h3", "补充模型"),
                             ("table", ["模型", "怎么用"], EXTRA)]))
    secs.append(dict(id="rounds", no="09", title="去 AI 味：迭代记录",
                     lead="每轮写发现、改动和检查结果。检查由脚本或截图完成，原始记录见 iterations/ROUND_LOG.md。",
                     blocks=[("rounds", ROUNDS)]))
    secs.append(dict(id="verify", no="10", title="验证与数据口径",
                     lead="这个网站的价值、有效性怎么验证、必要性怎么判断，以及数据、许可证与隐私。",
                     blocks=VERIFY_BLOCKS))
    return secs

def rounds_html(rounds):
    return '<ol class="round-list">' + "".join(
        f'<li><span class="round-no">R{x["r"]}</span><div><h4>{E(x["title"])}</h4>'
        f'<p><b>发现</b>{E(x["found"])}</p><p><b>改动</b>{E(x["change"])}</p>'
        f'<p class="round-check"><b>检查</b>{E(x["check"])} <span>→</span> {E(x["result"])}</p></div></li>'
        for x in rounds) + "</ol>"

def research_page():
    secs = research_sections()
    toc = "".join(f'<a href="#{s["id"]}" data-toc="{s["id"]}"><span>{s["no"]}</span>{E(s["title"].split("：")[0])}</a>' for s in secs)
    body_html = []
    for s in secs:
        if s["id"] == "github":
            blocks = (f'<div class="archive-callout"><p>{E(s["blocks"][0][1])}</p>'
                      f'<p>{E(s["blocks"][1][1])}</p>'
                      f'<a class="btn btn-primary btn-sm" href="index.html#global">查看 GitHub 20 项目 {icon("arrow")}</a></div>')
        elif s["id"] == "rounds":
            blocks = rounds_html(s["blocks"][0][1])
        else:
            blocks = "".join(render_block(b) for b in s["blocks"])
        body_html.append(f"""
      <section class="prose-section" id="{s["id"]}" data-reveal>
        <header class="prose-head"><span class="prose-no">{s["no"]}</span><div><h2>{E(s["title"])}</h2><p>{E(s["lead"])}</p></div></header>
        <div class="prose-body">{blocks}</div>
      </section>""")
    desc = "Motion Pack 12 研究档案：需求重写、定价假设、四档年薪的 AI 用法、第一性原理、100 倍能力分析、风险与思维模型、迭代记录与数据口径。"
    page = f"""{header_html(True)}
<main id="main" class="research-page">
  <div class="research-hero">
    <div class="wrap">
      <a class="back-link" href="index.html">{icon("arrow")}<span>返回 Motion Pack 12</span></a>
      <p class="eyebrow"><span class="num">FIELD NOTES</span>方向 12 · 研究档案</p>
      <h1>把「为什么」<br>也摊开给你看。</h1>
      <p class="research-lead">从需求重写、定价假设到风险清单、思维模型与 {len(ROUNDS)} 轮迭代。这里是首页背后的完整工作笔记；结论仍然只是建议值，证据和未知分开写。</p>
      <div class="research-meta">
        <span><b>12</b> 个动效</span><span><b>20</b> 个 GitHub 项目</span><span><b>50</b> 个设计参考</span><span><b>7</b> 天验证</span>
      </div>
    </div>
  </div>
  <div class="wrap research-layout">
    <aside class="research-toc" aria-label="目录">
      <span class="toc-title">目录</span>
      <nav>{toc}</nav>
      <a class="toc-back" href="index.html#playground">{icon("play")}打开预览台</a>
    </aside>
    <div class="research-main">
      {"".join(body_html)}
      <div class="research-end">
        <p>回到产品本身：12 个动效、实时预览台与全部质检数据都在首页。</p>
        <a class="btn btn-primary btn-lg" href="index.html">回到 Motion Pack 12 {icon("arrow")}</a>
      </div>
    </div>
  </div>
</main>
<footer class="site-footer">
  <div class="wrap">
    <div class="footer-bottom research-footer">
      <span>© 2026 wulinjun007 · 研究档案</span>
      <span><a href="index.html">首页</a> · <a href="report.md">report.md</a> · <a href="{REPO_URL}" target="_blank" rel="noopener">GitHub 仓库</a></span>
    </div>
  </div>
</footer>
{SPRITE}
<script src="app.js?v={JS_V}" defer></script>
</body>
</html>
"""
    return head("研究档案 · Motion Pack 12", desc, "research") + page

# ---------------------------------------------------------------- write
(ROOT / "index.html").write_text(index_html(), encoding="utf-8")
(ROOT / "research.html").write_text(research_page(), encoding="utf-8")
print(f"index.html: {(ROOT/'index.html').stat().st_size:,} bytes")
print(f"research.html: {(ROOT/'research.html').stat().st_size:,} bytes")
print(f"pack zip: {ZIP_PATH.stat().st_size:,} bytes · {len(DESIGN)} design refs · {len(repos)} repos · {len(ROUNDS)} rounds")
