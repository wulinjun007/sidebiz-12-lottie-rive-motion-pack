/* 方向 12 · 素材预览台（无依赖，除 lottie_light 与 recolor.js） */
(function(){
'use strict';
var $=function(id){return document.getElementById(id);};
document.querySelectorAll('img[data-img]').forEach(function(im){var k=im.getAttribute('data-img');if(window.IMG&&IMG[k])im.src=IMG[k];});
var P=window.PACK,M=P.manifest,items=M.items,RM=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
var themeSel=$('theme'),cur=null,anim=null,tiles=[],state={};
Object.keys(MP12.THEMES).forEach(function(k){var o=document.createElement('option');o.value=k;o.textContent=k;themeSel.appendChild(o);});
function themed(id){return MP12.recolor(P.files[id],MP12.THEMES[themeSel.value]);}
function bg(){var t=MP12.THEMES[themeSel.value];return t.paper||'#FFFFFF';}
function bytes(s){return new TextEncoder().encode(s).length;}
function mk(name){return function(m){return (m.payload&&m.payload.name)||m.name;};}
function seg(a,name){var m=(a.markers||[]).filter(function(x){return mk()(x)===name;})[0];if(!m)return false;a.playSegments([m.time,m.time+m.duration],true);return true;}
// 网格
var grid=$('grid');
items.forEach(function(it){
 var b=document.createElement('button');b.className='tile';b.type='button';b.setAttribute('data-cat',it.cat);b.setAttribute('data-id',it.id);
 b.innerHTML='<div class="pv"></div><span class="nm"></span><span class="ct"></span>';
 b.querySelector('.nm').textContent=it.name;b.querySelector('.ct').textContent=it.cat+' · '+(it.bytes/1000).toFixed(1)+' KB';
 b.setAttribute('aria-label',it.name+'，'+it.cat+'，'+it.frames+' 帧');
 b.onclick=function(){open(it.id);if(window.matchMedia&&matchMedia('(max-width: 860px)').matches)$('detail').scrollIntoView({behavior:RM?'auto':'smooth',block:'start'});};
 grid.appendChild(b);tiles.push({el:b,it:it,a:null});
});
function drawTiles(){
 tiles.forEach(function(t){if(t.a)t.a.destroy();var pv=t.el.querySelector('.pv');pv.innerHTML='';t.el.style.setProperty('--tbg',bg());
  // 循环类素材在网格里循环；一次性素材只播一遍、停在最后一帧，鼠标移入或键盘聚焦时重播（和 HMI 用法一致：提示动效要会停）
  t.a=lottie.loadAnimation({container:pv,renderer:'svg',loop:!!t.it.loop,autoplay:!RM,animationData:themed(t.it.id)});
  if(RM)t.a.addEventListener('DOMLoaded',function(){t.a.goToAndStop(Math.max(0,t.a.totalFrames-1),true);});
  if(!t.it.loop&&!t.bound){t.bound=true;var re=function(){if(!RM&&t.a)t.a.goToAndPlay(0,true);};t.el.addEventListener('mouseenter',re);t.el.addEventListener('focus',re);}});
}
// 筛选
document.querySelectorAll('.chip').forEach(function(c){c.onclick=function(){var cat=c.getAttribute('data-cat');
 document.querySelectorAll('.chip').forEach(function(x){x.setAttribute('aria-pressed',x===c?'true':'false');});
 tiles.forEach(function(t){t.el.hidden=!(cat==='全部'||t.it.cat===cat);});
 var vis=tiles.filter(function(t){return !t.el.hidden;});if(vis.length&&(!cur||tiles.filter(function(t){return t.it.id===cur.id;})[0].el.hidden))open(vis[0].it.id);};});
// 详情
var stage=$('stage'),spd=$('spd'),loopEl=$('loop'),scrub=$('scrub');
function meta(){if(!cur)return;var s=JSON.stringify(themed(cur.id));$('dMeta').textContent=cur.frames+' 帧 · '+cur.fr+' fps · '+cur.ms+' ms · '+bytes(s).toLocaleString()+' 字节（gzip 约 '+cur.gzip.toLocaleString()+'，Node zlib -9）'+(cur.markers&&cur.markers.length?' · 标记 '+cur.markers.map(function(m){return m[0];}).join(' / '):'');}
function load(autoplay){
 if(anim)anim.destroy();stage.innerHTML='';stage.style.setProperty('--tbg',bg());
 anim=lottie.loadAnimation({container:stage,renderer:'svg',loop:loopEl.checked,autoplay:autoplay&&!RM,animationData:themed(cur.id)});
 anim.setSpeed(+spd.value);scrub.max=cur.frames-1;
 anim.addEventListener('enterFrame',function(){var f=Math.round(anim.currentFrame+(anim.firstFrame||0));scrub.value=f;$('frO').textContent=f;});
 anim.addEventListener('DOMLoaded',function(){if(RM||!autoplay){anim.goToAndStop(cur.inputs.length&&cur.inputs[0][0]==='number'?60:0,true);}});
}
function inputsUI(){
 var box=$('inputs');box.innerHTML='';state={};
 if(!cur.inputs.length){var s=document.createElement('span');s.className='tag';s.textContent='无输入：循环播放';box.appendChild(s);return;}
 cur.inputs.forEach(function(inp){var type=inp[0],name=inp[1],map=inp[2];
  if(type==='trigger'){var b=document.createElement('button');b.className='btn ghost';b.type='button';b.textContent='触发 '+name;b.onclick=function(){anim.loop=false;seg(anim,map);};box.appendChild(b);}
  else if(type==='boolean'){var mks=cur.markers.map(function(m){return m[0];});var t=document.createElement('button');t.className='btn ghost';t.type='button';t.setAttribute('aria-pressed','false');
   t.textContent=name+' = false';t.onclick=function(){var v=t.getAttribute('aria-pressed')!=='true';t.setAttribute('aria-pressed',String(v));t.textContent=name+' = '+v;
    if(mks[0]==='listening'){if(v){anim.loop=true;seg(anim,'listening');}else{anim.loop=false;seg(anim,'settle');}}
    else{anim.loop=false;seg(anim,v?mks[0]:mks[1]);}};box.appendChild(t);}
  else if(type==='number'){var l=document.createElement('label');l.innerHTML='<span class="tag"></span><input type="range" min="0" max="100" step="1" value="60"><output>60</output>';
   l.querySelector('.tag').textContent='数值 '+name;var r=l.querySelector('input'),o=l.querySelector('output');r.setAttribute('aria-label','电量 level');
   r.oninput=function(){o.textContent=r.value;anim.goToAndStop(+r.value,true);};box.appendChild(l);}
  var tg=document.createElement('span');tg.className='tag';tg.textContent=type+' → '+map;box.appendChild(tg);});
}
var codeTab='web';
function snippet(){
 var id=cur.id,mks=cur.markers||[],m0=mks[0],f=id+'.json',S;
 var segLine=m0?"// 标记段 '"+m0[0]+"' = 第 "+m0[1]+"–"+(m0[1]+m0[2])+" 帧\n":'';
 if(codeTab==='web')S='<div id="anim" style="width:120px;height:120px"></div>\n<'+'script src="https://cdn.jsdelivr.net/npm/lottie-web@5.13.0/build/player/lottie_light.min.js"></'+'script>\n<'+'script src="recolor.js"></'+'script>\n<'+'script>\nfetch("'+f+'").then(r => r.json()).then(json => {\n  const data = MP12.recolor(json, { primary: "#2F5BEA" }); // 换成你的品牌色\n  const a = lottie.loadAnimation({ container: document.getElementById("anim"), renderer: "svg", loop: '+(cur.loop?'true':'false')+', autoplay: '+(m0?'false':'true')+', animationData: data });\n'+(m0?'  '+segLine.trim()+'\n  const seg = n => { const m = a.markers.find(x => (x.payload ? x.payload.name : x.name) === n); a.playSegments([m.time, m.time + m.duration], true); };\n  document.getElementById("anim").onclick = () => seg("'+m0[0]+'");\n':'')+'});\n</'+'script>';
 else if(codeTab==='react')S="import Lottie from 'lottie-react';\nimport { useRef } from 'react';\nimport data from './"+f+"';\n\nexport function "+id.replace(/(^|-)(\w)/g,function(a,b,c){return c.toUpperCase();})+"() {\n  const ref = useRef(null);\n"+(m0?"  "+segLine.trim()+"\n  const play = () => ref.current.playSegments(["+m0[1]+", "+(m0[1]+m0[2])+"], true);\n":"")+"  return <div style={{ width: 120 }}"+(m0?" onClick={play}":"")+"><Lottie lottieRef={ref} animationData={data} loop={"+(cur.loop?'true':'false')+"} autoplay={"+(m0?'false':'true')+"} /></div>;\n}";
 else S="<!-- wxml -->\n<canvas id=\"c\" type=\"2d\" style=\"width:120px;height:120px\"></canvas>\n\n// js（未在微信开发者工具中实测）\nconst lottie = require('lottie-miniprogram');\nconst data = require('./"+id+".js'); // 把 JSON 存成 module.exports = {...}\nPage({ onReady() {\n  wx.createSelectorQuery().select('#c').node(res => {\n    const canvas = res.node; lottie.setup(canvas);\n    this.a = lottie.loadAnimation({ loop: "+(cur.loop?'true':'false')+", autoplay: "+(m0?'false':'true')+", animationData: data, rendererSettings: { context: canvas.getContext('2d') } });\n"+(m0?"    // 播放标记段：this.a.playSegments(["+m0[1]+", "+(m0[1]+m0[2])+"], true)\n":"")+"  }).exec();\n} });";
 $('snippet').textContent=S;
}
document.querySelectorAll('[data-code]').forEach(function(b){b.onclick=function(){codeTab=b.getAttribute('data-code');document.querySelectorAll('[data-code]').forEach(function(x){x.className=x===b?'on':'';});snippet();};});
$('copy').onclick=function(){var t=$('snippet').textContent;(navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){$('copy').textContent='已复制';setTimeout(function(){$('copy').textContent='复制';},1200);},function(){$('copy').textContent='请手动选择';});};
function open(id){
 cur=items.filter(function(x){return x.id===id;})[0];
 tiles.forEach(function(t){t.el.setAttribute('aria-current',t.it.id===id?'true':'false');});
 $('dName').textContent=cur.name+'（'+cur.cat+'）';loopEl.checked=!!cur.loop;
 load(!cur.inputs.length||cur.loop);meta();inputsUI();snippet();$('hmiNote').textContent='用法：'+cur.hmi;
}
spd.oninput=function(){$('spdO').textContent=spd.value+'×';if(anim)anim.setSpeed(+spd.value);};
loopEl.onchange=function(){if(anim){anim.loop=loopEl.checked;if(loopEl.checked)anim.play();}};
scrub.oninput=function(){if(anim){anim.goToAndStop(+scrub.value,true);$('frO').textContent=scrub.value;}};
themeSel.onchange=function(){drawTiles();load(!cur.inputs.length||cur.loop);meta();};
$('dl').onclick=function(){var s=JSON.stringify(themed(cur.id));var a=document.createElement('a');a.href=URL.createObjectURL(new Blob([s],{type:'application/json'}));
 a.download=cur.id+(themeSel.selectedIndex?'-'+themeSel.value.replace(/[（）\s]/g,''):'')+'.json';document.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(a.href);a.remove();},500);};
drawTiles();open(items[0].id);
// 三分支图
var PATHS={n:['in','parse','gen','val','gate','out'],t:['in','parse','gen','local','val','gate','out'],r:['in','parse','gen','val','gate','regen','val','gate','out']};
var NOTE={n:'正常执行：按触发方式列清单 → 用方向 08 的 token 换算帧数和缓动 → （可选）模型帮忙改生成脚本 → 质检：schema 校验、lottie-web 与 rlottie 双渲染器对照、浏览器读回 → 人看节奏 → 打包 JSON 与 .lottie。',
 t:'模型超时：改脚本的请求失败或没有配置模型时，沿用上一版生成脚本和参数，照常生成和质检。本包的 12 个素材就是脚本确定性生成的，不依赖模型。',
 r:'人工退回：觉得某个素材节奏不对，只改它的参数重新生成，其他素材和清单不变；改完重新跑三道质检再进打包。'};
var svg=document.querySelector('.branch-svg'),bc='n',timer=null;
function lit(b,upto){var p=PATHS[b],n=upto==null?p.length:upto;
 svg.querySelectorAll('.e').forEach(function(e){e.setAttribute('class',e.getAttribute('class').replace(/ lit-\w/g,''));});
 svg.querySelectorAll('.nd').forEach(function(g){g.setAttribute('class','nd');});
 for(var i=0;i<n;i++){var g=svg.querySelector('.nd[data-n="'+p[i]+'"]');if(g)g.setAttribute('class','nd lit'+((p[i]==='local'||p[i]==='regen')?' warn':'')+(i===n-1&&upto!=null?' cur':''));
  if(i>0){var e=svg.querySelector('.e[data-a="'+p[i-1]+'"][data-b="'+p[i]+'"]');if(e)e.setAttribute('class',e.getAttribute('class')+' lit-'+b);}}
 $('branchNote').textContent=NOTE[b];}
document.querySelectorAll('#branch .tabs button[data-b]').forEach(function(btn){btn.onclick=function(){clearInterval(timer);bc=btn.getAttribute('data-b');document.querySelectorAll('#branch .tabs button[data-b]').forEach(function(x){x.className=x===btn?'on':'';});lit(bc);};});
$('stepBtn').onclick=function(){clearInterval(timer);var k=1;lit(bc,k);timer=setInterval(function(){k++;if(k>PATHS[bc].length){clearInterval(timer);lit(bc);return;}lit(bc,k);},700);};
lit('n');
})();
