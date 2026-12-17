# -*- coding: utf-8 -*-
"""50 个 GitHub 设计规范 / 组件 / 动效参考（按领域精选，Stars 核验于 2026-12-17）。
说明：repo 对应 samples/design-ranking-raw.json 中的快照；note 写「本站实际借用的那一点」。
"""
DESIGN_CATS = ["设计规范", "组件与无障碍", "动效运行时", "图标与视觉", "工具与质量"]

DESIGN_REFS = [
 # 设计规范 (10)
 ("microsoft/fluentui", "设计规范", "Fluent 2：Web 组件、主题 token 与无障碍的完整实现"),
 ("carbon-design-system/carbon", "设计规范", "IBM Carbon：企业级组件、图表与可访问性规范"),
 ("Shopify/polaris", "设计规范", "Polaris：电商后台的内容与组件规范（仓库已归档，仅作规范参考）"),
 ("primer/design", "设计规范", "Primer：GitHub 产品设计原则与界面规范（仓库已归档）"),
 ("adobe/react-spectrum", "设计规范", "Spectrum：Adobe 设计系统，内置无障碍与自适应布局"),
 ("ant-design/ant-design", "设计规范", "Ant Design：企业级中后台的设计语言与组件体系"),
 ("radix-ui/primitives", "设计规范", "无样式 + 可访问的交互原语，状态处理干净"),
 ("shadcn-ui/ui", "设计规范", "组件源码直接复制进项目，不给黑盒依赖"),
 ("chakra-ui/chakra-ui", "设计规范", "Theme 与 token 驱动的 React 组件库"),
 ("mantinedev/mantine", "设计规范", "100+ 组件与 hooks，默认样式完成度高"),
 # 组件与无障碍 (10)
 ("ariakit/ariakit", "组件与无障碍", "WAI-ARIA 合规的交互原语，键盘路径完整"),
 ("tailwindlabs/headlessui", "组件与无障碍", "无样式但行为完整的菜单、对话框与列表"),
 ("w3c/aria-practices", "组件与无障碍", "APG：组件键盘与读屏交互的权威范式"),
 ("w3c/wcag", "组件与无障碍", "WCAG：对比度、焦点可见、动效可关闭的底线"),
 ("mdn/content", "组件与无障碍", "MDN：Web 平台与可访问性的一手文档"),
 ("floating-ui/floating-ui", "组件与无障碍", "定位引擎：tooltip / popover 不溢出视口"),
 ("downshift-js/downshift", "组件与无障碍", "组合框、下拉与多选的键盘交互逻辑"),
 ("emilkowalski/sonner", "组件与无障碍", "Toast：进出场节奏与堆叠动画的细节样本"),
 ("emilkowalski/vaul", "组件与无障碍", "Drawer：手势拖拽、吸附与退出的细节样本"),
 ("pacocoursey/cmdk", "组件与无障碍", "⌘K 命令面板：快、可键盘操作、无多余装饰"),
 # 动效运行时 (12)
 ("airbnb/lottie-web", "动效运行时", "Lottie 的 Web 播放基线，本包预览台直接使用"),
 ("airbnb/lottie-ios", "动效运行时", "iOS 原生 Lottie 渲染（Core Animation 引擎）"),
 ("airbnb/lottie-android", "动效运行时", "Android 原生 Lottie 渲染"),
 ("LottieFiles/dotlottie-web", "动效运行时", "Rust + WASM 播放器，支持 .lottie 状态机与主题"),
 ("dotlottie/dotlottie-js", "动效运行时", ".lottie 打包、主题与状态机读写的 JS 工具"),
 ("rive-app/rive-wasm", "动效运行时", "Rive Web 运行时：输入 → 状态机 → 画板"),
 ("rive-app/rive-runtime", "动效运行时", "Rive 跨端共用的 C++ 运行时与渲染器"),
 ("Samsung/rlottie", "动效运行时", "独立 C++ 渲染器，本站用作第二播放器对照"),
 ("thorvg/thorvg", "动效运行时", "面向嵌入式的 SVG / Lottie 矢量图形引擎"),
 ("motiondivision/motion", "动效运行时", "Motion：弹簧、布局动画与手势的现代 API"),
 ("greensock/GSAP", "动效运行时", "复杂时间线与滚动编排的行业标准"),
 ("pmndrs/react-spring", "动效运行时", "声明式弹簧物理动画，适合可中断交互"),
 # 图标与视觉 (8)
 ("lucide-icons/lucide", "图标与视觉", "统一网格与圆角端点的开源图标集"),
 ("tabler/tabler-icons", "图标与视觉", "7000+ MIT 图标，覆盖全面、风格一致"),
 ("phosphor-icons/core", "图标与视觉", "多字重可切换的 Phosphor 图标源"),
 ("tailwindlabs/heroicons", "图标与视觉", "Tailwind 团队手工绘制的界面 SVG 图标"),
 ("iconify/iconify", "图标与视觉", "一个接口访问 200+ 图标集"),
 ("simple-icons/simple-icons", "图标与视觉", "品牌图标集合，CC0 协议"),
 ("google/fonts", "图标与视觉", "Google Fonts 字体源文件与许可"),
 ("rsms/inter", "图标与视觉", "为屏幕 UI 设计的高可读字体 Inter"),
 # 工具与质量 (10)
 ("tailwindlabs/tailwindcss", "工具与质量", "原子化 CSS 与设计 token 的工程化落地"),
 ("argyleink/open-props", "工具与质量", "一套开箱即用的 CSS 设计变量"),
 ("storybookjs/storybook", "工具与质量", "组件状态、交互与视觉回归的展示工作台"),
 ("microsoft/playwright", "工具与质量", "跨浏览器自动化与视觉 / 交互测试"),
 ("dequelabs/axe-core", "工具与质量", "自动无障碍扫描引擎"),
 ("GoogleChrome/lighthouse", "工具与质量", "性能、可访问性、SEO 的实验室审计"),
 ("GoogleChrome/web-vitals", "工具与质量", "真实用户 CLS / INP / LCP 指标"),
 ("design-tokens/community-group", "工具与质量", "DTCG：设计 token 的社区格式规范"),
 ("amzn/style-dictionary", "工具与质量", "token 跨平台构建与分发"),
 ("lottie/lottie-spec", "工具与质量", "Lottie 1.0.1 规范与 JSON Schema，上架第一道质检"),
]
assert len(DESIGN_CATS) == 5 and len(DESIGN_REFS) == 50 and len({r for r,_,_ in DESIGN_REFS}) == 50
