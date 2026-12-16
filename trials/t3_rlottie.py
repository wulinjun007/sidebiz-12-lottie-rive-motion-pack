# t3：用 Samsung rlottie（rlottie-python 绑定）独立渲染 12 个素材，与 lottie-web 画布中间帧做轮廓 IoU 对照；并导出 GIF 比较体积
import json, time, os, gzip, io
from rlottie_python import LottieAnimation
from PIL import Image
import rlottie_python
man = json.load(open('../pack/manifest.json', encoding='utf-8'))
t1 = {r['id']: r for r in json.load(open('t1_out.json', encoding='utf-8'))['items']}
rows = []
for it in man['items']:
    a = LottieAnimation.from_file('../pack/' + it['file'])
    n = a.lottie_animation_get_totalframe(); fps = a.lottie_animation_get_framerate()
    fr = t1[it['id']]['midFrame']
    t0 = time.perf_counter(); im = a.render_pillow_frame(frame_num=fr, width=240, height=240); ms = (time.perf_counter() - t0) * 1000
    lw = Image.open('out/lw-' + it['id'] + '.png').convert('RGBA').resize((240, 240))
    A = [p > 20 for p in im.getchannel('A').getdata()]; B = [p > 20 for p in lw.getchannel('A').getdata()]
    inter = sum(1 for x, y in zip(A, B) if x and y); uni = sum(1 for x, y in zip(A, B) if x or y)
    im.save('out/rl-' + it['id'] + '.png')
    # GIF：120px，按原帧率逐帧，白底（GIF 不支持半透明）
    frames = [Image.alpha_composite(Image.new('RGBA', (120, 120), (255, 255, 255, 255)), a.render_pillow_frame(frame_num=k, width=120, height=120)).convert('P', palette=Image.ADAPTIVE, colors=64) for k in range(n)]
    buf = io.BytesIO(); frames[0].save(buf, format='GIF', save_all=True, append_images=frames[1:], duration=round(1000 / fps), loop=0, disposal=2)
    raw = open('../pack/' + it['file'], 'rb').read()
    rows.append(dict(id=it['id'], frames=n, fps=fps, mid=fr, iou=round(inter / uni, 3) if uni else None, render_ms=round(ms, 2), json_bytes=len(raw), json_gzip=len(gzip.compress(raw)), gif_bytes=buf.getbuffer().nbytes))
out = dict(rlottie_python='1.3.8', items=rows, iou_min=min(r['iou'] for r in rows), iou_mean=round(sum(r['iou'] for r in rows) / len(rows), 3),
           json_total=sum(r['json_bytes'] for r in rows), gzip_total=sum(r['json_gzip'] for r in rows), gif_total=sum(r['gif_bytes'] for r in rows))
out['gif_over_gzip'] = round(out['gif_total'] / out['gzip_total'], 1)
json.dump(out, open('t3_out.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in out.items() if k != 'items'}))
for r in rows: print(r['id'], r['frames'], r['iou'], r['render_ms'], r['json_gzip'], r['gif_bytes'])
