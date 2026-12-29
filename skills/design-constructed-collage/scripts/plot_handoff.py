"""Turn measured samples into a local interactive timing sheet (Python 3.9+).
Use the same path CSV and optional --joins as measure_handoff.py. Missing
rows, occlusion, bad confidence and shot changes terminate the current run.
The reader has no external dependencies or auto playback. It shows exact
sample timing by default. Interpolation and duration alignment are labelled.
"""
import importlib.util,json,csv,sys,argparse,math
from pathlib import Path
from collections import defaultdict
home=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('meter',home/'measure_handoff.py')
meter=importlib.util.module_from_spec(spec)
spec.loader.exec_module(meter)
def chart(rows,requests=None):
    events,spans=meter.calc(rows)
    if not spans:raise ValueError('no continuous pair of frames')
    pairs=meter.joins(spans,requests)if requests else []
    angle={key:[v.get('angle')for n,t,v in seq]for key,seq in meter.groups(rows)}
    source=defaultdict(list)
    for i,event in enumerate(events):
        k=tuple(event[t]for t in ('source','shot','anchor','run'))
        source[k].append(event)
    start={};end={}
    for j,item in enumerate(spans):
        k=tuple(item[t]for t in ('source','shot','anchor','run'))
        start[k[:3]+(item['f0'],)]=j
        end[k[:3]+(item['f1'],)]=j
        seq=source[k]
        t0=seq[0]['t0'];row=[[0,0,0,0]]
        for x in seq:
            a=row[-1]
            row.append([x['t1']-t0,a[1]+x['px_step'],a[2]+x['dx'],a[3]+x['dy']])
        item['samples']=row
        if all(x is not None for x in angle[k]):item['angle']=angle[k]
        item['time']=t0
        item.pop('local_maxima_raw',None)
    cuts=[]
    for r in pairs:
        a=end[r['source'],r['exit'],r['out_key'],int(r['last'])]
        b=start[r['source'],r['enter'],r['in_key'],int(r['first'])]
        cuts.append([a,b,r['turn_deg'],r['out_last_100ms_px'],r['in_first_100ms_px'],r['unassigned_frames']])
    return dict(tracks=spans,cuts=cuts)
def html(data):
    blob=json.dumps(data,separators=(',',':'),allow_nan=False,ensure_ascii=True).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
    return TEMPLATE.replace('__RAW__',blob)
def selftest():
    def r(i,t,x,ok='ok',shot='测点'):
        return dict(source='test',shot=shot,anchor='A',frame=i,t=t,x=x,y=0,status=ok)
    rows=[r(8,.2,0),r(9,.225,5),r(10,.3,0),r(11,.4,0,'hidden'),r(12,.5,9),r(13,.6,9),r(14,.7,1,shot='open'),r(15,.8,-1,shot='open')]
    out=chart(rows,[dict(source='test',exit=rows[0]['shot'],out_key='A',last=13,enter='open',in_key='A',first=14)])
    x=out['tracks'];assert len(x)==3 and x[0]['drift']==0 and x[0]['path']==10
    assert abs(x[0]['samples'][1][0]-.025)<1.e-7 and x[1]['first_100ms_share'] is None and out['cuts'][0][:3]==[1,2,None]
    assert '</script>测点' not in html({'probe':'</script>测点'}) and html(out).count('</script>')==2
    try:chart([r(2,.4,0),r(3,.3,7)])
    except ValueError:pass
    else:raise AssertionError('non-increasing time')
    print('自检通过。variable PTS, broken runs, stationary subject, matched cut, safe embedding')
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('track',nargs='?',type=Path)
    ap.add_argument('--joins',type=Path)
    ap.add_argument('--out',type=Path)
    ap.add_argument('--selftest',action='store_true')
    args=ap.parse_args()
    if args.selftest:return selftest()
    if not args.track or not args.out:ap.error('supply a tracking CSV and --out file.html')
    if args.out.suffix.lower() not in ('.html','.htm'):ap.error('output must be an HTML file')
    if args.out.is_symlink()or args.out.resolve()in[p.resolve()for p in (args.track,args.joins)if p]:ap.error('unsafe output path')
    req=None
    if args.joins:
        with args.joins.open('r',encoding='utf-8-sig',newline='')as f:req=list(csv.DictReader(f))
        if not req:raise ValueError('empty pairs table')
    data=chart(meter.read(args.track),req)
    page=html(data)
    args.out.parent.mkdir(exist_ok=True,parents=True)
    args.out.write_text(page,encoding='utf8')
    print(len(data['tracks']),'paths',len(data['cuts']),'cuts')
TEMPLATE=r'''<!doctype html>
<html lang="zh-Hans"><meta charset="utf-8"><title>路程与节拍</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src data:; base-uri 'none'; form-action 'none'">
<style>
:root{--ink:#122f34;--paper:#faf7ed;--a:#006f66;--b:#ba3b13;--key:#f4e886;--rule:#c4cac0;--mono:'Cascadia Mono',Consolas,monospace;--serif:Georgia,'Songti SC','Noto Serif CJK SC',SimSun,serif}*{box-sizing:border-box}body{margin:0;color:var(--ink);background:var(--paper);font:16px/1.55 system-ui,'Microsoft YaHei',sans-serif}main{max-width:1280px;margin:auto;padding:18px clamp(12px,4vw,60px) 45px}a{color:inherit;text-decoration-thickness:1px;text-underline-offset:4px}button,select,input{font:inherit;color:inherit;accent-color:var(--a)}button,select{min-height:38px;font-size:.94rem;border:1px solid var(--rule);background:transparent;padding:6px 12px;border-radius:3px;cursor:pointer}button[aria-pressed=true],button:hover,button.primary{background:var(--ink);color:var(--paper);border-color:var(--ink)}button.primary:hover{background:var(--a)}:focus-visible{outline:3px solid #685be8;outline-offset:2px}select{appearance:none;padding-right:32px;max-width:100%;overflow:hidden;text-overflow:ellipsis;background:linear-gradient(45deg,transparent 49%,currentColor 50% 69%,transparent 71%) calc(100% - 16px) center/6px 7px no-repeat,linear-gradient(135deg,transparent 30%,currentColor 32% 49%,transparent 51%) calc(100% - 10px) center/6px 7px no-repeat}option{color:var(--ink);background:var(--paper)}h1,h2,p{margin:0}h1{font:700 clamp(1.65rem,3.1vw,2.5rem)/1.35 var(--serif);letter-spacing:.04em}h2{font-size:1.04rem}.mast,.wrap,.heading,.read{display:flex;align-items:center;gap:10px;flex-wrap:wrap}.mast,.heading,.read{justify-content:space-between}.mast{padding:0 0 13px;border-bottom:2px solid}.mast small,.mono,output,.count,td{font:500 .91rem/1.5 var(--mono);font-variant-numeric:tabular-nums}.mast b{font:italic 700 1.6rem/1 Georgia}.mast small{letter-spacing:.07em}.mast .mono{font-weight:700}[hidden]{display:none!important}.lead{display:grid;grid-template-columns:auto 1fr;gap:16px;align-items:start;margin:14px 0 19px}.lead h2{font:700 1.15rem/1.6 var(--serif)}.lead p{max-width:80ch}.key{display:inline-block;background:var(--key);padding:1px 7px}.pick{display:grid;grid-template-columns:1fr 1fr;gap:22px}.pick label{display:flex;align-items:center;gap:9px;min-width:0}.pick select{background-color:#ffffff55;flex:1;min-width:0;font-weight:600}.pick strong{font:italic 700 1.65rem/1 Georgia}.ca{color:var(--a)}.cb{color:var(--b)}.panel{display:grid;grid-template-columns:minmax(0,1.72fr) minmax(295px,1fr);gap:clamp(17px,3vw,44px);margin-top:22px}.pane{min-width:0}.heading{min-height:40px}.heading .wrap{gap:5px}.seg{padding:4px 11px;min-height:34px}.unit{color:#465d59;font-size:.91rem}canvas{display:block;width:100%;height:clamp(230px,30vh,370px);margin:7px 0 0;touch-action:pan-y;cursor:crosshair}#line{width:100%;display:block;margin:0 0 0 0;height:26px;cursor:ew-resize}.play{display:flex;align-items:center;flex-wrap:wrap;gap:7px}.play select,.play button{min-height:37px}.play output{margin-left:auto}.track{margin:9px 0 11px;position:relative;display:flex;gap:6px;align-items:center;overflow:hidden}.track>div{width:100%;min-width:0}.track svg{height:98px;width:100%;display:block;overflow:visible}.track b,.cnt{font:600 .96rem/1.3 var(--mono)}.track .idx{font-family:var(--mono);font-size:.93rem}.read{gap:2px}.track+.track{padding-top:13px;border-top:1px solid var(--rule)}.read .lab{font-size:.94rem;font-weight:650}.blurb{margin-top:14px;font-size:.93rem;color:#465d59}.meter{margin-top:20px;padding:12px 0 15px;border-top:2px solid;border-bottom:1px solid}.meter .heading{min-height:30px}.measure{width:100%;border-collapse:collapse;text-align:right;margin:7px 0 0;table-layout:fixed}th,td{text-align:right;font-weight:normal;padding:5px 8px}th:first-child,td:first-child{text-align:left;width:7%}th{font-size:.88rem;line-height:1.2;color:#405652}td{font-size:1.02rem;font-weight:700}tr:nth-child(2n){background:#112f3407}.detail{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin:20px 0}.detail section{border-top:1px solid var(--rule);padding-top:10px}.detail p{margin:6px 0 0}.detail select{width:100%}#cutcanvas{display:block;width:100%;height:88px;margin:5px 0 0;cursor:default}.reading{font-size:.92rem}.num{font-variant-numeric:tabular-nums}
@media(max-width:850px){.panel{grid-template-columns:1fr}.tracks{display:grid;grid-template-columns:1fr 1fr;gap:22px}.tracks .heading,.tracks>.blurb{grid-column:1/-1}.tracks .heading{min-height:20px}.track,.track+.track{border:none;padding:0;margin:0}.tracks{gap:9px 24px}.lead{display:block}.lead h2{margin-bottom:7px}.pick{gap:11px}.detail{grid-template-columns:1fr}canvas{height:232px}.meter{margin-top:14px}th,td{padding:6px 4px}.tracks .blurb{margin-top:3px}.blurb{margin-top:10px}.panel{margin-top:14px}.track svg{height:91px}}
@media(max-width:570px){.mast small{display:none}.mast b{font-size:1.28rem}.mast .mono{font-size:.8rem}.play button,.play select,.seg{font-size:.885rem;min-height:34px}.play button,.seg{padding:4px 8px}.pick{grid-template-columns:1fr}.pick select{font-size:.91rem}.pick strong{width:18px}.tracks{gap:10px}.track svg{height:84px}.read{align-items:flex-start;flex-direction:column}.play{gap:6px}.play output{font-size:.85rem}.measure{table-layout:auto}.measure th{font-size:.855rem}.measure td{font-size:.925rem}.measure td,.measure th{padding:6px 2px}.measure th:first-child{width:12%;white-space:nowrap}.measure th{white-space:nowrap}.tracks .heading{flex-wrap:wrap}.tracks .heading .seg{padding:4px 7px}.qtr{display:none}.heading{gap:4px}.heading .wrap{flex-wrap:nowrap}.mast{gap:6px}.track b{font-size:.87rem}.cnt{font-size:.87rem}.lead{margin-bottom:13px}.panel{gap:14px}.read .lab,.unit{font-size:.88rem}canvas{height:214px}#tally{display:none}}
@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto}}@media print{.play,#line{display:none}body{background:white}.panel,.detail{break-inside:avoid}}
</style>
<main>
<header class="mast"><div class="wrap"><b>轨迹对照</b><small>Local comparison</small></div><h1>路程与节拍</h1><span id="tally" class="mono"></span></header>
<div class="lead"><h2 id="subject"></h2><p id="lesson"></p></div>
<div class="pick"><label class="ca"><strong>A</strong><select id="left" aria-label="轨迹 A"></select></label><label class="cb"><strong>B</strong><select id="right" aria-label="轨迹 B"></select></label></div>
<div class="panel">
<section class="pane">
<div class="heading"><div class="wrap" id="mode"><button class="seg" data-mode="speed">速度</button><button class="seg" data-mode="path">累计路程</button><button class="seg" data-mode="angle">转速</button></div><select id="sync" aria-label="时间对齐方式"><option value="ms">实际时间</option><option value="fraction">等比例时长</option></select></div>
<canvas id="graph" aria-label="两条轨迹。拖动图或下方时间尺检查。表格提供同一段的分位路程。"></canvas>
<input id="line" type="range" min="0" max="10000" step="1" value="0" aria-label="时间位置">
<div class="play"><button id="play" class="primary">播放</button><button id="prev" aria-label="上一个采样时刻">前一步</button><button id="next" aria-label="下一个采样时刻">后一步</button><select id="rate" aria-label="回放倍率"><option value="1">1×</option><option value=".5">½×</option><option value=".25">¼×</option><option value=".1">⅒×</option></select><output id="time"></output></div>
<p id="axis" class="blurb"></p>
</section>
<section class="pane tracks">
<div class="heading"><h2 id="viewTitle">移动轨迹</h2><div class="wrap"><button class="seg" id="rail" aria-pressed="false">等长直线</button><button class="seg" id="linear" aria-pressed="false">步间内插</button></div></div>
<div id="track0" class="track ca"></div><div id="track1" class="track cb"></div>
<div class="blurb" id="hand"></div>
</section></div>
<section class="meter"><div class="heading"><h2 id="summary">路程分布</h2><span class="unit" id="metric"></span></div>
<table class="measure"><thead><tr><th>轨迹</th><th>总量</th><th>首 100 ms</th><th class="qtr">¼ 时长</th><th>½ 时长</th><th class="qtr">¾ 时长</th><th>尾 100 ms</th></tr></thead><tbody id="stats"></tbody></table>
<p class="blurb" id="explain"></p></section>
<div class="detail">
<section id="cut" hidden><div class="heading"><h2>切口两侧的平移</h2><button class="seg" id="loadcut">比较这两段</button></div>
<select id="cuts" aria-label="选择切口"></select><canvas id="cutcanvas" aria-label="切口两侧运动方向"></canvas><div class="reading" id="compare"></div></section>
<section id="help"><h2>先用原速看，再逐步定位</h2><p>按空格播放，左右键走到任一轨迹的相邻采样点。整段短于 200 ms 时首尾两个测量窗可能重合，请改看分位路程。位置缺失时分段处理。横向取样不显示纵向信息。</p>
<p id="limits"></p></section></div>
</main>
<script type="application/json" id="data">__RAW__</script>
<script>
'use strict';
const $=id=>document.getElementById(id), data=JSON.parse($('data').textContent);
const V=data.tracks,J=data.cuts,C=['#006f66','#ba3b13'],clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const fmt=(x,d=1)=>Number.isFinite(x)?Number(x).toFixed(d).replace(/\.0+$/,''):'—',pct=v=>Number.isFinite(v)?fmt(v*100)+'%':'—',lab=(s,n=1)=>fmt(s,n);
const real=()=>$('sync').value==='ms';
function name(r){return [r.source,r.shot,r.anchor].join(' / ')}
function makeSelect(e,text,val){e.add(new Option(text,String(val)))}
let pos=0,mode='speed',linear=false,rail=false,points=[],playing=false,raf=0,stamp=0,forNow=0,total=0,active=[],steps=[],focus='',chart=null;
function feature(r){
 const turn=mode==='angle',v=r.samples,units=turn?'°':'px';
 let d=[0],c=[];
 for(let i=1;i<v.length;i++){
   const dx=turn?r.angle[i]-r.angle[i-1]:v[i][1]-v[i-1][1];
   d.push(d[i-1]+Math.abs(dx));c.push(dx/(v[i][0]-v[i-1][0]));
 }
 const z=d.at(-1);
 function portion(t){
   if(!z)return null;
   let i=at(v,t);if(i===v.length-1)return 1;
   return (d[i]+(d[i+1]-d[i])*clamp((t-v[i][0])/(v[i+1][0]-v[i][0])))/z
 }
 let start=portion(.1),end=portion(r.s-.1),ok=r.s>=.1-1e-8&&z>0;
 let stats=[ok?start:null,portion(r.s*.25),portion(r.s*.5),portion(r.s*.75),ok?1-end:null];
 let val=mode==='path'?d.map(v=>z?v/z:0):c;
 return {r,v,d,c,z,stat:stats,units,val};
}
function at(samples,t) {
 let lo=0,hi=samples.length;
 while(lo+1<hi){let m=(lo+hi)>>1;if(samples[m][0]<=t+1e-8)lo=m;else hi=m}return lo;
}
function stop(){playing=false;cancelAnimationFrame(raf);$('play').textContent='播放'}
function setPos(p){pos=clamp(p);$('line').value=Math.round(10000*pos);paint()}
function play(){
 if(playing){stop();return}
 if(pos>=1-1e-9)setPos(0);
 forNow=pos;stamp=performance.now();playing=true;$('play').textContent='暂停';
 const loop=t=>{if(!playing)return;setPos(forNow+(t-stamp)*.001*Number($('rate').value)/total);if(pos>=1)stop();else raf=requestAnimationFrame(loop)};
 raf=requestAnimationFrame(loop)
}
function shift(n){stop();let x=n<0?steps.findLast(p=>p<pos-1e-7):steps.find(p=>p>pos+1e-7);setPos(x??(n<0?0:1))}
function posOf(q,t){return t/(real()?total:q.r.s)}
function scaleCanvas(e){
 const w=e.clientWidth,h=e.clientHeight,k=clamp(window.devicePixelRatio||1,1,2);
 e.width=Math.round(w*k);e.height=Math.round(h*k);
 let g=e.getContext('2d');g.scale(k,k);return {g,w,h}
}
function plot(){
 const {g,w,h}=scaleCanvas($('graph')),u=mode==='path',ang=mode==='angle';
 let lo=0,hi=0;
 for(let q of points)for(let v of q.val){lo=Math.min(lo,v);hi=Math.max(hi,v)}
 let end=Math.max(Math.abs(lo),hi),mag=end?Math.pow(10,Math.floor(Math.log10(end))):1;
 hi=u?1:Math.max(mag/2,Math.ceil(hi*2/mag)*mag/2);lo=lo<0?Math.floor(lo*2/mag)*mag/2:0;
 if(w<92||h<65){chart=null;return}
 const L=w>460?66:55,R=w-14,T=27,E=h-33,x=f=>L+(R-L)*f,y=n=>E-(n-lo)/(hi-lo)*(E-T);
 g.font='13px Consolas,monospace';g.textAlign='left';g.fillStyle='#294744';
 g.fillText(u?'累计 %':ang?'° / s':'px / s',0,13);
 g.save();g.fillStyle='#dadfd4aa';const bin=.1/total;
 if(real()&&total>=.20){
   g.fillRect(L,T,x(bin)-L,E-T);
   if(Math.abs(points[0].r.s-points[1].r.s)<1e-6)g.fillRect(x(1-bin),T,R-x(1-bin),E-T)
 }
 g.restore();
 const n=w>=440?4:2;
 g.strokeStyle='#bdc7be';g.lineWidth=.8;g.fillStyle='#385650';
 for(let i=0;i<=4;i++){
   let a=lo+(hi-lo)*i/4;g.textAlign='right';g.fillText(u?pct(a):fmt(a,hi-lo>=40?0:2),L-7,y(a)+4);
   g.beginPath();g.moveTo(L,y(a));g.lineTo(R,y(a));g.stroke()
 }
 for(let i=0;i<=n;i++){
   let a=i/n;g.textAlign=i===n?'right':i===0?'left':'center';
   g.fillText(real()?lab(a*total*1000,0)+(i===n?' ms':''):pct(a),x(a),E+23);
   g.beginPath();g.moveTo(x(a),T);g.lineTo(x(a),E);g.stroke();
 }
 if(lo<0){g.strokeStyle='#567066';g.beginPath();g.moveTo(L,y(0));g.lineTo(R,y(0));g.stroke()}
 for(let idx of [1,0]){
   const q=points[idx];g.strokeStyle=C[idx];g.lineWidth=2.15;g.lineJoin='round';g.setLineDash(idx?[6,3]:[]);
   g.beginPath();g.moveTo(L,y(q.val[0]));
   for(let j=1;j<q.v.length;j++){
     let a=x(posOf(q,q.v[j][0]));
     if(!u)g.lineTo(a,y(q.val[j-1]));
     if(j<q.val.length)g.lineTo(a,y(q.val[j]));
   }
   g.stroke();g.setLineDash([]);g.fillStyle=C[idx];
   if(q.v.length<=180&&u)for(let j=0;j<q.v.length;j++){g.beginPath();g.arc(x(posOf(q,q.v[j][0])),y(q.val[j]),1.9,0,2*Math.PI);g.fill()}
 }
 const frozen=g.getImageData(0,0,$('graph').width,$('graph').height);
 chart={g,x,y,L,R,T,E,frozen};
}
const NS='http://www.w3.org/2000/svg';
function node(tag,at={},parent=null){const e=document.createElementNS(NS,tag);for(let k in at)e.setAttribute(k,at[k]);if(parent)parent.append(e);return e}
function buildGlyph(q,i){
 let h=$('track'+i);h.replaceChildren();
 const block=document.createElement('div');h.append(block);
 const top=document.createElement('div');top.className='read';
 const label=document.createElement('b');label.textContent=(i?'B':'A')+'   '+fmt(q.r.s*1000,1)+' ms';
 q.fr=document.createElement('span');q.fr.className='idx';top.append(label,q.fr);block.append(top);
 const g=node('svg',{viewBox:'0 0 340 96','aria-hidden':'true'});block.append(g);
 let X0=Infinity,X1=-Infinity,Y0=Infinity,Y1=-Infinity,ang=mode==='angle';
 const pairs=q.v.map((a,j)=>[a[2],a[3]]);
 for(let [a,b] of pairs){X0=Math.min(a,X0);X1=Math.max(a,X1);Y0=Math.min(b,Y0);Y1=Math.max(b,Y1)}
 const zoom=Math.min(286/Math.max(.0001,X1-X0),66/Math.max(.0001,Y1-Y0));
 q.xy=rail&&!ang?q.d.map(s=>[30+280*(q.z?s/q.z:0),48]):pairs.map(([x,y])=>[170+(x-(X0+X1)/2)*zoom,48+(y-(Y0+Y1)/2)*zoom]);
 if(ang){
   for(let t=0;t<360;t+=15){
     node('path',{d:'M170 6 v'+(t%90?4:7),stroke:'currentColor',transform:'rotate('+t+' 170 48)'},g)
   }
   node('circle',{cx:170,cy:48,r:33,fill:'none',stroke:'currentColor',opacity:.4},g)
   const hand=node('g',{},g);
   node('path',{d:'M170 48 V16 M164 24 L170 16 L176 24',stroke:'currentColor','stroke-width':2,fill:'none'},hand)
   node('circle',{cx:170,cy:48,r:4,fill:'#f4e886',stroke:'currentColor'},g)
   q.move=(j,a)=>hand.setAttribute('transform','rotate('+a+' 170 48)')
 }else{
   const d=q.xy.map(([x,y])=>fmt(x,2)+','+fmt(y,2)).join(' ');
   node('polyline',{points:d,fill:'none',stroke:'currentColor',opacity:.42,'stroke-width':1.3},g);
   q.xy.forEach(([x,y],j)=>{if(j===0||j===pairs.length-1||j%Math.ceil(pairs.length/60)===0)node('circle',{cx:x,cy:y,r:j===0||j===pairs.length-1?3.3:2,fill:j===0?'#faf7ed':'currentColor',stroke:'currentColor','stroke-width':1},g)});
   let marker=node('g',{},g);node('circle',{cx:0,cy:0,r:10,fill:'#f4e886',stroke:'currentColor','stroke-width':1.5},marker);node('circle',{cx:0,cy:0,r:3,fill:'currentColor'},marker)
   q.move=(j,a)=>{let x=q.xy[j],y=q.xy[j+1]||x;marker.setAttribute('transform','translate('+(x[0]+(y[0]-x[0])*a)+' '+(x[1]+(y[1]-x[1])*a)+')')}
 }
 let bot=document.createElement('div');bot.className='read';q.value=document.createElement('span');q.value.className='cnt';q.digit=document.createElement('span');q.digit.className='lab';
 bot.append(q.value,q.digit);block.append(bot)
}
function paint(){
 if(!chart)return;
 let {g,x,y,L,R,T,E,frozen}=chart;
 g.putImageData(frozen,0,0);
 g.beginPath();g.moveTo(x(pos),T-6);g.lineTo(x(pos),E+4);g.strokeStyle='#122f34';g.lineWidth=1.4;g.stroke();
 $('time').textContent=real()?fmt(pos*total*1000,1)+' ms':pct(pos);
 $('line').setAttribute('aria-valuetext',$('time').textContent);
 points.forEach((q,i)=>{
  const t=pos*(real()?total:q.r.s),j=at(q.v,Math.min(q.r.s,t)),done=j===q.v.length-1;
  let last=done?j-1:j, f=done?0:clamp((t-q.v[j][0])/(q.v[j+1][0]-q.v[j][0]));
  let u=linear?f:0,d=q.d[j]+(u?(q.d[j+1]-q.d[j])*u:0);
  q.fr.textContent='F'+(q.r.f0+j)+(u>1e-5?' + '+fmt(u,2):'')+(t>q.r.s+1e-8?' 已结束':'');
  let unit=mode==='angle'?'°/s':' px/s';
  q.value.textContent=(done?'末步 ':'')+fmt(q.c[last],1)+unit;
  q.digit.textContent=(q.z?pct(d/q.z):'静止')+'  ·  '+fmt(d,1)+(mode==='angle'?'°':' px');
  if(mode==='angle')q.move(j,q.r.angle[j]+(u?(q.r.angle[j+1]-q.r.angle[j])*u:0));else q.move(j,u);
  let a=mode==='path'?q.z?d/q.z:0:q.c[last];
  let m=mode==='path'&&!linear?q.v[j][0]:Math.min(q.r.s,t);
  g.beginPath();g.arc(x(posOf(q,m)),y(a),i?4.5:5.4,0,2*Math.PI);g.fillStyle=i?C[i]:'#faf7ed';g.fill();g.lineWidth=2;g.strokeStyle=i?'#faf7ed':C[i];g.stroke()
 })
}
function setup(){
 stop();
 active=[$('left'),$('right')].map(e=>V[+e.value]);
 let ang=active.every(q=>q.angle);
 document.querySelector('[data-mode=angle]').hidden=!ang;
 if(mode==='angle'&&!ang)mode='speed';
 document.querySelectorAll('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.mode===mode));
 $('rail').hidden=mode==='angle';points=active.map(feature);total=Math.max(...active.map(q=>q.s));
 steps=[...new Set(points.flatMap(q=>q.v.map(r=>posOf(q,r[0]))))].sort((a,b)=>a-b);
 const ratio=mode==='path',rotate=mode==='angle';
 $('axis').textContent=(real()?'横轴按各段首帧起算，较短的一段到末帧就停。':'横轴按时长归一，短片放慢至两段同时走完。')+(ratio?'线是累计比例，点是取样时刻。':'阶梯是每一小步的平均速度。')+(rotate?'顺逆方向按输入角度符号。':'');
 $('summary').textContent=rotate?'累计转角':'累计路程';
 $('metric').textContent=rotate?'取每步转角绝对值之和，单位 °':'取各步长度之和，单位 px';
 $('hand').textContent=(linear?'相邻样点之间匀速内插。':'图示按原始采样跳到下一格。')+(rotate?'指针表示朝向，零度在上。':rail?'将总路程拉直成同样长度，只看哪一段先走完。':'两条路径各自缩放以便看清方向。')+' 读数对应当前格到下一格。末帧沿用上一步。';
 $('viewTitle').textContent=rotate?'角度示意':rail?'同路程比较':'移动轨迹';
 $('explain').textContent='首尾两列各量一百毫秒，中间各列从起点累计。窗边落在两次采样之间时按时间插值。'+(points.some(q=>q.r.s<.2)?'此处有短段，优先比较时间分位。':'')+(points.some(q=>!q.z)?'静止段没有路程占比。':'');
 $('stats').replaceChildren();
 points.forEach((q,i)=>{
   buildGlyph(q,i);
   const tr=$('stats').insertRow();tr.className=i?'cb':'ca';
   [i?'B':'A',fmt(q.z,rotate?2:1),...q.stat.map(pct)].forEach((s,j)=>{let el=tr.insertCell();el.textContent=s;if(j===3||j===5)el.className='qtr'});
 });
 plot();setPos(pos);drawCut();
}
function drawCut(){
 if(!J.length||$('cut').hidden||!$('cutcanvas').clientWidth)return;
 const [a,b,turn,d,e,gap]=J[+$('cuts').value],p=V[a],q=V[b],cv=$('cutcanvas');
 const {g,w,h}=scaleCanvas(cv);
 g.font='14px Consolas,monospace';g.fillStyle='#122f34';g.textAlign='center';g.fillText(turn==null?'方向未知':fmt(Math.abs(turn))+'°',w/2,20);
 g.strokeStyle='#9caaa3';g.setLineDash([3,4]);g.beginPath();g.moveTo(w/2,25);g.lineTo(w/2,h);g.stroke();g.setLineDash([]);
 const scale=27/Math.max(1.e-9,p.last_px_s,q.first_px_s);
 [p.last_v,q.first_v].forEach(([u,v],j)=>{
   const x=w*(j?.78:.22),y=36,k=scale,dx=u*k,dy=v*k;
   g.save();g.translate(x,y);g.strokeStyle='#b1bdb5';g.lineWidth=1;
   g.beginPath();g.arc(0,0,28,0,2*Math.PI);g.stroke();
   g.fillStyle=C[j];g.textAlign='center';g.fillText(fmt(Math.hypot(u,v),0)+' px/s',0,46);g.strokeStyle=C[j];g.lineWidth=2.1;
   g.beginPath();g.moveTo(0,0);g.lineTo(dx,dy);g.stroke();
   g.beginPath();g.arc(0,0,2.7,0,2*Math.PI);g.fill();
   if(Math.hypot(dx,dy)>2){g.translate(dx,dy);g.rotate(Math.atan2(dy,dx));g.beginPath();g.moveTo(-7,-4);g.lineTo(0,0);g.lineTo(-7,4);g.stroke()}
   g.restore()
 });
 $('compare').textContent='出镜末 100 ms '+fmt(d)+' px，入镜首 100 ms '+fmt(e)+' px。'+(gap===0?'两侧相邻。':gap>0?'中间有 '+gap+' 帧未配对。':'两个时段重叠 '+(-gap)+' 帧。')+'分别取最后一步和第一步的向量，不连接两个镜头的位置。'
}
function custom(){
 $('cut').hidden=!J.length;$('help').style.gridColumn=J.length?'':'1 / -1';
 $('subject').textContent='双轨对看';$('lesson').textContent='先回答哪一条先到，哪一条还会继续。图中两段从各自的起点计时。切口的时间顺序单独读。';
}
function init(){
 $('tally').textContent=V.length+' 段  /  '+J.length+' 处接镜';
 V.forEach((r,i)=>{
    const text=name(r)+'   F'+r.f0+'–'+r.f1;
    makeSelect($('left'),text,i);makeSelect($('right'),text,i)
 });
 if(J.length){
  $('cut').hidden=false;
  J.forEach(([i,j],k)=>makeSelect($('cuts'),name(V[i])+' F'+V[i].f1+'  /  '+name(V[j])+' F'+V[j].f0,k));
  $('cuts').onchange=drawCut;
  $('loadcut').onclick=()=>{const [a,b]=J[+$('cuts').value];custom();$('left').value=a;$('right').value=b;pos=0;mode='speed';setup()}
 }else{
  $('help').style.gridColumn='1 / -1'
 }
 ['left','right'].forEach(k=>$(k).onchange=()=>{custom();pos=0;setup()});
 for(let b of document.querySelectorAll('[data-mode]'))b.onclick=()=>{mode=b.dataset.mode;setup()};
 $('rail').onclick=()=>{rail=!rail;$('rail').setAttribute('aria-pressed',rail);setup()};
 $('linear').onclick=()=>{linear=!linear;$('linear').setAttribute('aria-pressed',linear);setup()};
 $('sync').onchange=setup;$('rate').onchange=()=>{if(playing){stop();play()}};
 $('prev').onclick=()=>shift(-1);$('next').onclick=()=>shift(1);$('play').onclick=play;
 $('line').oninput=e=>{stop();setPos(+e.target.value/10000)};
 function seek(e){stop();setPos((e.clientX-$('graph').getBoundingClientRect().left-chart.L)/(chart.R-chart.L))}
 $('graph').onpointerdown=e=>{$('graph').setPointerCapture(e.pointerId);seek(e)};
 $('graph').onpointermove=e=>{if($('graph').hasPointerCapture(e.pointerId))seek(e)};
 document.addEventListener('keydown',event=>{
   if(event.ctrlKey||event.metaKey||event.altKey||event.target.tagName==='SELECT')return;
   if(event.code==='Space'&&event.target.tagName!=='BUTTON'){event.preventDefault();play()}
   if(event.key==='ArrowLeft'||event.key==='ArrowRight'){event.preventDefault();shift(event.key==='ArrowLeft'?-1:1)}
 });
 const observer=new ResizeObserver(()=>{if($('graph').isConnected&&$('graph').clientWidth){plot();paint();drawCut()}});observer.observe($('graph'));observer.observe($('cutcanvas'));
 document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});
 $('right').value=V.length>1?1:0;custom();$('limits').textContent='标签取自输入文件。若像素尺度、裁切比例或物件不同，优先比较累计比例。检查角度时需要两条轨迹都有逐帧的连续角度。';setup();
}
init();
</script></html>'''
if __name__=='__main__':
    try:main()
    except (OSError,ValueError,KeyError,csv.Error,OverflowError,TypeError,AttributeError):
        print('Check the CSV fields, anonymous labels, timestamps and output location.',file=sys.stderr);sys.exit(2)
