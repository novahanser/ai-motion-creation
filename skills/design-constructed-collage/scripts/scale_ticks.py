"""Check whether printed tick marks survive resizing. Python, OpenCV, NumPy.

Inputs are aligned lossless RGB PNGs and a layout describing the geometry
at source size. Coordinates begin at the outer top-left corner. Pixel centers
are i + 0.5. Lines are sampled against two neighboring half-pitch gaps.
Choose a contrast threshold for the intended display, then check visually.
A passing probe is NOT a claim about legibility or viewer attention.
"""
import argparse, json, math
from pathlib import Path
import numpy as np
import cv2


def paths(spec):
    n=spec['count']
    if type(n) is not int or not 2<=n<=4096:
        raise ValueError('count must be an integer in [2,4096]')
    count=spec.get('samples',7)
    if type(count) is not int or not 2<=count<=128:
        raise ValueError('samples must be an integer in [2,128]')
    x,y=map(float,spec['origin'])
    deg=math.radians(float(spec.get('degrees',0)))
    u0,u1=map(float,spec['span'])
    if u0>=u1:raise ValueError('span must increase')
    ticks=np.arange(n,dtype=float)[:,None]
    span=np.linspace(u0,u1,count)[None,:]
    if spec.get('polarity') not in ['light','dark']:
        raise ValueError('polarity must be light or dark')
    for delta in [0,-.5,.5]:
        if spec['type']=='line':
            pitch=float(spec['pitch'])
            if pitch<=0:raise ValueError('line pitch must be positive')
            s=(ticks+delta)*pitch
            xx=x+np.cos(deg)*s-np.sin(deg)*span
            yy=y+np.sin(deg)*s+np.cos(deg)*span
        elif spec['type']=='ring':
            if u0<=0:raise ValueError('positive radius needed')
            a=deg+(ticks+delta)*2*np.pi/n
            xx=x+np.cos(a)*span
            yy=y+np.sin(a)*span
        else:raise ValueError('type must be line or ring')
        if not (np.isfinite(xx).all() and np.isfinite(yy).all()):
            raise ValueError('Nonfinite probe geometry')
        yield xx,yy


def measure(img,src_wh,spec):
    sw,sh=src_wh; h,w=img.shape
    probes=[]
    for x,y in paths(spec):
        x=x*w/sw-.5;y=y*h/sh-.5
        if np.min(x)<0 or np.max(x)>w-1 or np.min(y)<0 or np.max(y)>h-1:
            raise ValueError('Center or gap probe is outside the reduced canvas')
        sample=cv2.remap(img,x.astype('float32'),y.astype('float32'),cv2.INTER_LINEAR)
        probes.append(sample.mean(axis=1))
    v=probes[0]-(probes[1]+probes[2])/2
    return v if spec['polarity']=='light' else -v


def grid_probes(rgb,groups,n):
    """Integer reductions only. Crop inside the frame and shift the sampling grid.
    All probes must be at least two reduction cells from each edge.
    """
    H,W=rgb.shape[:2]
    if type(n) is not int or not 2<=n<=8 or W%n or H%n or W//n<5 or H//n<5:
        raise ValueError('Grid check needs a common integer divisor 2..8 and at least 5x5 output')
    w,h=W-2*n,H-2*n
    buf={k:[] for k in groups}
    for oy in range(n):
        for ox in range(n):
            L=n+ox-n//2
            T=n+oy-n//2
            image=cv2.resize(rgb[T:T+h,L:L+w],(w//n,h//n),interpolation=cv2.INTER_AREA)
            gray=cv2.cvtColor(image,cv2.COLOR_RGB2GRAY)
            for key,spec in groups.items():
                x,y=spec['origin']
                moving=dict(spec, origin=(float(x)-L,float(y)-T))
                buf[key].append(measure(gray,(w,h),moving))
    return {k:np.array(v) for k,v in buf.items()}


def check(rgb_frames,layout,widths,cut,phase_divisor=None):
    if not math.isfinite(cut) or not 0<=cut<255:
        raise ValueError('Use a finite cutoff in [0,255)')
    W,H=layout['size']
    if type(W) is not int or type(H) is not int or W<=0 or H<=0:
        raise ValueError('Invalid integer source size')
    if not widths or any(type(w) is not int or w<2 or w>W or round(w*H/W)<2 for w in widths):
        raise ValueError('Check native width or smaller widths only')
    groups=layout['groups']
    if not isinstance(groups,dict) or not groups:raise ValueError('Missing groups')
    sizes=sorted(set(widths),reverse=True)
    bins={(w,k):[]for w in sizes for k in groups}
    grid={k:[]for k in groups}
    seen=0
    for rgb in rgb_frames:
        if rgb.dtype!=np.uint8 or rgb.shape!=(H,W,3):
            raise ValueError('Expected aligned opaque 8-bit RGB frames matching layout.size')
        if phase_divisor is not None:
            phase=grid_probes(rgb,groups,phase_divisor)
            for k in groups:grid[k].append(phase[k])
        seen+=1
        for w in sizes:
            raw=rgb if w==W else cv2.resize(rgb,(w,round(w*H/W)),interpolation=cv2.INTER_AREA)
            gray=cv2.cvtColor(raw,cv2.COLOR_RGB2GRAY)
            for k,spec in groups.items():
                bins[w,k].append(measure(gray,(W,H),spec))
    if not seen:raise ValueError('No frames')
    report={'frames':seen,'size':[W,H],'cut':cut,'comparison':'>','filter':'area then grayscale; bilinear samples',
            'units':'8-bit luma difference, stroke minus average gaps; sign reversed for dark strokes','groups':[]}
    for (w,k),data in bins.items():
        v=np.array(data); med=np.median(v,axis=0)
        report['groups'].append(dict(group=k,width=w,height=round(w*H/W),count=len(med),
          above_cut=int((med>cut).sum()),across_all_frames=int((v.min(axis=0)>cut).sum()),
          weakest_frame_count=int(np.min((v>cut).sum(axis=1))),
          frame_pass_counts=(v>cut).sum(axis=1).tolist(),tick_median=np.round(med,4).tolist(),
          tick_reversed=int((med<0).sum()),median_contrast=round(float(np.median(v)),3)))
    if phase_divisor is not None:
        test={'divisor':phase_divisor,'width':W//phase_divisor,
              'height':H//phase_divisor,'phases':phase_divisor**2,'groups':[]}
        for k,buf in grid.items():
            q=np.array(buf)
            worst=q.min(axis=(0,1))
            test['groups'].append(dict(group=k,samples=int(q.size),
                above_cut=int((q>cut).sum()),all_frames_all_phases=int((worst>cut).sum()),
                worst_by_tick=np.round(worst,4).tolist()))
        report['phase_check']=test
    return report


def from_file(f):
    blob=f.read_bytes()
    if blob[:8]!=b'\x89PNG\r\n\x1a\n':raise ValueError('Use PNG originals')
    if len(blob)<26 or blob[24]!=8 or blob[25]!=2:raise ValueError('Use 8-bit RGB PNGs')
    arr=cv2.imdecode(np.frombuffer(blob,np.uint8),cv2.IMREAD_UNCHANGED)
    if arr is None or arr.dtype!=np.uint8 or arr.ndim!=3 or arr.shape[2]!=3:
        raise ValueError('Please flatten to 8-bit RGB, no alpha')
    return cv2.cvtColor(arr,cv2.COLOR_BGR2RGB)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('layout',type=Path);p.add_argument('frames',type=Path,nargs='+')
    p.add_argument('--widths',type=int,nargs='+',required=True)
    p.add_argument('--cut',type=float,required=True)
    p.add_argument('--out',type=Path,help='JSON report')
    p.add_argument('--phase-divisor',type=int,help='Try every sampling-grid phase at this integer reduction (2..8)')
    a=p.parse_args()
    if a.out and (a.out.suffix.lower()!='.json' or a.out.resolve() in {x.resolve()for x in [a.layout]+a.frames}):
        p.error('Choose a separate .json file')
    try:
        layout=json.loads(a.layout.read_text('utf-8-sig'))
        report=check((from_file(f) for f in a.frames),layout,a.widths,a.cut,a.phase_divisor)
        report['files']=[f'frame-{i}' for i in range(1,len(a.frames)+1)]
        out=json.dumps(report,indent=2,allow_nan=False)
        if a.out:
            a.out.parent.mkdir(parents=True,exist_ok=True)
            a.out.write_text(out+'\n',encoding='utf8')
        print(out)
    except (ValueError,TypeError,KeyError,IndexError,OverflowError,AttributeError,OSError,cv2.error):p.error('Check the file, layout, sample bounds and output location.')
if __name__=='__main__':main()
