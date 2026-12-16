# 方向 12｜Lottie / Rive 轻量可交互微动效素材包

在线：https://wulinjun007.github.io/sidebiz-12-lottie-rive-motion-pack/

- 素材：pack/ 下 12 个原创 Lottie JSON（加载、成功、失败、空状态、开关、点赞、图标变形、HMI 提示），manifest.json 写明帧数、时长、标记段、输入类型和色槽；recolor.js 按色槽换主题。
- 生成：node src/pack-gen.mjs（无第三方依赖；时长取自方向 08 的 motion token）。
- 预览台：index.html + app.js，用 vendor/lottie_light.min.js（lottie-web，MIT）播放。
- 试跑：trials/t1–t6（lottie-web 读回、dotLottie 打包与状态机、rlottie 对照与 GIF 体积、Rive 运行时、lottie-spec schema、同屏实例压力）。生成网站：python3 _gen_site.py。
- 授权：pack/LICENSE-草案.md 为草案，正式上架前由本人确认。Rive 测试用的官方示例 .riv 不在仓库里。
