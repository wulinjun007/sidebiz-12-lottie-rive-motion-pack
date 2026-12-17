# Motion Pack 12 · 小动效，大反馈。

在线：https://wulinjun007.github.io/sidebiz-12-lottie-rive-motion-pack/

方向 12：12 个原创、可交互、带输入定义与质检数据的 Lottie 微动效素材包。
这一版把原来的长文研究报告重做成 Apple keynote 式的产品页：真实 Lottie 是主视觉，深度内容收进可展开的证据区和独立的研究档案页。

## 页面结构

- **首屏**：可点击的 `like-heart` 实播舞台 + 浮动开关；不是截图或 AI 配图。
- **12 个瞬间**：Bento 网格，12 个动效实播；开关 / 图标变形停在可识别状态，电量卡片可直接拖动 `level`。
- **轻，是设计出来的**（浅色）：82× 体积点阵、时长条、4 套主题实时换色、停车 / 行车降级、输入类型示意、4 条动效细节。
- **预览台**：12 个素材按类别筛选；触发 / 布尔 / 数值输入、主题、速度、循环、拖帧、Web / React / 小程序代码与当前主题下载。
- **质检数据**：KPI、5 步流水线、双渲染器 IoU、同屏压力测试与复跑命令。
- **全球坐标 + GitHub 20 项目**：LottieFiles / Rive / Apple HIG / Material · Fluent 定位、方案对照表、Top 3 试跑与可展开的 20 项排名。
- **50 个设计参考**（浅色）：设计规范、组件与无障碍、动效运行时、图标与视觉、工具与质量；分领域筛选 + 搜索。
- **研究档案**：`research.html` 收录需求重写、定价假设、四档年薪、第一性原理、100 倍分析、风险、思维模型、6 轮迭代与验证口径。

## 文件

- `index.html` / `research.html` / `styles.css` / `app.js`：站点（静态，无构建依赖；预览台用 `vendor/lottie_light.min.js` + `pack/recolor.js`）。
- `_gen_site.py`：生成两页、`pack-data.js` 与 `pack/motion-pack-12.zip`。
- `_design_refs.py` + `samples/design-repos.json`：50 个 GitHub 设计 / 组件 / 动效参考及 2026-12-17 的 Stars / 许可证快照。
- `_content.py` / `_sections.py`：GitHub 20 项目与研究档案内容数据。
- `pack/`：12 个 Lottie JSON、`manifest.json`、`recolor.js`、授权草案与打包 zip。
- `trials/`：t1–t6 原始输出、复跑脚本与 `audit_site.py` 静态检查。
- `src/pack-gen.mjs`：无第三方依赖的素材生成脚本。
- `iterations/`：6 轮迭代记录。

## 构建与检查

```bash
python3 _gen_site.py          # 生成 index.html / research.html / pack-data.js / zip
python3 trials/audit_site.py  # 锚点、本地资源、数量、过期文案检查
node --check app.js
```

## 部署

GitHub Pages 的来源是 `gh-pages` 分支的根目录，`main` 保留源码与记录。改完重新生成后，把同一份构建推到两个分支：

```bash
git add -A && git commit -m "…"
git push origin main
git push origin main:gh-pages
```

## 说明

- 素材授权见 `pack/LICENSE-草案.md`，正式上架前由本人确认；小程序示例未在微信开发者工具中实测；不含 `.riv` 文件。
- 设计参考 Stars 为 2026-12-17 快照；`Shopify/polaris` 与 `primer/design` 两个仓库已归档，页面中已标明，仅作规范参考。
- 预览台使用 lottie-web 的 light 构建（MIT），许可见 `vendor/LICENSE-lottie-web.md`。
