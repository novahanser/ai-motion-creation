"""Measure velocity at each side of an edit. Python 3.9+, standard library.
Input is a UTF-8 CSV, one point per displayed frame. Units are px and seconds.
Columns source,shot,anchor,frame,t,x,y,status. 'ok' means a measured point.
Use anonymous short IDs for source, shot and anchor. Assign a separate ID
for a designed pivot, estimated track or inferred path. Only the declared
columns can enter exported results.
Optional columns span,angle measure the visible width and the UNWRAPPED angle.
All numbers refer to the same centre, not a changing bounding box. Missing
frames/occlusion/bad confidence break a run rather than creating a long jump.
"""
import argparse,csv,math,json,sys
from collections import defaultdict
from pathlib import Path
FIELDS='source shot anchor frame t x y status'.split()
def finite(v):
    z=float(v)
    if not math.isfinite(z):raise ValueError('non-finite sample')
    return z
def read(path):
    with path.open(encoding='utf-8-sig',newline='')as fp:
        r=csv.DictReader(fp)
        if not r.fieldnames or any(k not in r.fieldnames for k in FIELDS):
            raise ValueError('need '+','.join(FIELDS))
        return list(r)
def label(value):
    text=(value or '').strip()
    if (not text or len(text)>80 or not text.isprintable()
            or any(c in text for c in '/\\:@') or text[0] in '=+-'):
        raise ValueError('use a short, anonymous label without paths or contact details')
    return text
def groups(rows):
    tracks=defaultdict(list);seen=set()
    for row in rows:
        key=tuple(label(row[k]) for k in FIELDS[:3])
        n=int(row['frame']);stamp=finite(row['t'])
        if (key,n)in seen:raise ValueError('two observations for the same frame')
        seen.add((key,n))
        status=row['status'].strip().lower()
        if not status:raise ValueError('status must be explicit')
        vals={k:finite(row[k]) for k in ('x','y','span','angle') if row.get(k,'')!=''} if status=='ok' else {}
        if status=='ok' and not all(k in vals for k in ('x','y')):raise ValueError('need x and y')
        if 'span'in vals and vals['span']<=0:raise ValueError('width must be positive')
        tracks[key].append((n,stamp,vals))
    for key,points in tracks.items():
        run=[];last=None;counter=0
        for n,t,vals in sorted(points):
            if last and t<=last[1]:raise ValueError('non-increasing presentation time')
            if (last and n>last[0]+1) or not vals:
                if run:
                    counter+=1
                    yield key+(counter,),run
                run=[]
            if vals:run.append((n,t,vals))
            last=n,t
        if run:yield key+(counter+1,),run
def calc(rows):
    spans=[];events=[]
    for key,P in groups(rows):
        if len(P)<2:continue
        base=dict(zip(('source','shot','anchor','run'),key))
        distances=[];speeds=[];T=[];dirs=[];last=None
        for (n,t,a),(m,u,b) in zip(P,P[1:]):
            dt=u-t
            dx=b['x']-a['x'];dy=b['y']-a['y'];s=math.hypot(dx,dy)
            vx=dx/dt;vy=dy/dt;speed=s/dt
            tmid=(t+u)/2
            rot=None
            if speed>1.e-9 and last and last[0]>1.e-9:
                rot=math.degrees(math.atan2(last[1]*vy-last[2]*vx,last[1]*vx+last[2]*vy))
            more={}
            if 'span' in a and 'span' in b:
                more.update(width_per_s=(b['span']-a['span'])/dt,log_scale_per_s=math.log(b['span']/a['span'])/dt)
            if 'angle' in a and 'angle' in b:more['deg_per_s']=(b['angle']-a['angle'])/dt
            if last:more['accel_px_s2']=(speed-last[0])/(tmid-last[3])
            events.append(dict(**base,f0=n,f1=m,t0=t,t1=u,dx=dx,dy=dy,px_step=s,vx=vx,vy=vy,px_s=speed,turn_deg=rot,**more))
            last=(speed,vx,vy,tmid);T.append((t,u));distances.append(s);speeds.append(speed);dirs.append((vx,vy))
        total=sum(distances)
        def at(t):
            if not total:return None
            return sum(d*min(1.,max(0.,(t-a)/(b-a)))for d,(a,b)in zip(distances,T))/total
        t0,t1=P[0][1],P[-1][1];dur=t1-t0
        net=math.dist((P[0][2]['x'],P[0][2]['y']),(P[-1][2]['x'],P[-1][2]['y']))
        peaks=[P[j][0]for j in range(1,len(speeds)-1)if speeds[j-1]<speeds[j]>speeds[j+1]]
        spans.append(dict(**base,f0=P[0][0],f1=P[-1][0],s=dur,path=total,drift=net,first_px_s=speeds[0],last_px_s=speeds[-1],
            first_v=dirs[0],last_v=dirs[-1],max_px_s=max(speeds),peak_step_start=P[speeds.index(max(speeds))][0],
            first_100ms_share=at(t0+.1)if dur>=.1-1e-8 else None,last_100ms_share=(1.-at(t1-.1))if total and dur>=.1-1e-8 else None,
            q1=at(t0+dur*.25),q2=at(t0+dur*.5),q3=at(t0+dur*.75),local_maxima_raw=peaks))
    return events,spans
def joins(spans, requests):
    """Explicit pairs only. Separate layers may overlap. Never estimate a cross-cut jump."""
    starts={(z['source'],z['shot'],z['anchor'],z['f0']):z for z in spans}
    ends={(z['source'],z['shot'],z['anchor'],z['f1']):z for z in spans}
    results=[]
    for row in requests:
        try:
            r={k:label(row[k]) for k in ('source','exit','out_key','enter','in_key')}
            for key in ('first','last'):
                r[key]=str(int(row[key]))
            a=ends[r['source'],r['exit'],r['out_key'],int(r['last'])]
            b=starts[r['source'],r['enter'],r['in_key'],int(r['first'])]
        except (KeyError,ValueError,TypeError):raise ValueError('join must name a measured end and a measured start') from None
        if a is b:raise ValueError('pair two different runs')
        ux,uy=a['last_v'];vx,vy=b['first_v']
        turn=None
        if math.hypot(ux,uy)>1.e-9 and math.hypot(vx,vy)>1.e-9:
            turn=math.degrees(math.atan2(ux*vy-uy*vx,ux*vx+uy*vy))
        m=a['last_100ms_share'];n=b['first_100ms_share']
        results.append(dict(**r,unassigned_frames=b['f0']-a['f1']-1,
                            out_px_s=a['last_px_s'],in_px_s=b['first_px_s'],turn_deg=turn,
                            out_last_100ms_px=m*a['path'] if m!=None else None,
                            in_first_100ms_px=n*b['path'] if n!=None else None))
    return results
def audit():
    def one(n,t,x,y=0,shot='1',status='ok'):
        return dict(source='ink',shot=shot,anchor='edge',frame=n,t=t,x=x,y=y,status=status)
    P=[one(0,0,0),one(1,.05,5),one(2,.15,5,10),one(3,.19,'',status='hidden'),one(4,.23,9),one(5,.27,9),one(8,.36,77),one(9,.4,-32,shot='2')]
    e,s=calc(P)
    assert len(e)==3 and len(s)==2 and abs(e[1]['turn_deg']-90)<1.e-6 and s[1]['q2']==None
    assert abs(s[0]['first_100ms_share']-2/3)<1.e-6 and abs(e[1]['px_s']-100)<1e-5
    for z in [P[:2]+P[:1],[one(1,.1,3),one(2,.099,6)],[one(1,0,'nan')],[one(1,.04,5,status='')],[dict(one(0,.2,0),span=-.1)]]:
        try:calc(z)
        except ValueError:continue
        raise AssertionError(z)
    v,w=calc([one(1,0,0),one(2,.1,4),one(3,.2,400,3,shot='2'),one(4,.3,400,6,shot='2')])
    k=dict(source='ink',exit='1',enter='2',out_key='edge',in_key='edge',first=3,last=2)
    assert len(v)==2 and joins(w,[k])[0]['turn_deg']==90. and abs(joins(w,[k])[0]['in_first_100ms_px']-3)<.00001
    try:joins(w,[dict(k,first=4)])
    except ValueError:pass
    else:raise AssertionError('unobserved pair')
    print('自检通过。OK gaps, cuts, holds, variable PTS, rotation, invalid observations')
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('track',nargs='?',type=Path)
    parser.add_argument('--joins',type=Path,help='UTF-8 CSV source,exit,out_key,last,enter,in_key,first')
    parser.add_argument('--out',type=Path)
    parser.add_argument('--self-test','--selftest',action='store_true')
    args=parser.parse_args()
    if args.self_test:audit();return
    if not args.track:parser.error('provide the observations CSV')
    rows=read(args.track);events,spans=calc(rows)
    if not events:raise ValueError('no adjacent observed pair')
    paired=[]
    if args.joins:
        with args.joins.open(encoding='utf-8-sig',newline='')as fp:paired=joins(spans,list(csv.DictReader(fp)))
        if not paired:raise ValueError('empty pairs table')
    if args.out:
        for name in ('steps.csv','spans.json','joins.json'):
            if (args.out/name).resolve() in [p.resolve() for p in [args.track,args.joins] if p]:raise ValueError('output would overwrite input')
        args.out.mkdir(parents=True,exist_ok=True)
        names=list(dict.fromkeys(k for a in events for k in a))
        out=args.out/'steps.csv'
        if out.resolve()==args.track.resolve():raise ValueError('output would overwrite input')
        with out.open('w',encoding='utf-8-sig',newline='')as fp:
            w=csv.DictWriter(fp,names);w.writeheader();w.writerows(events)
        (args.out/'spans.json').write_text(json.dumps(spans,indent=2,ensure_ascii=False),encoding='utf8')
        if args.joins:(args.out/'joins.json').write_text(json.dumps(paired,indent=2,ensure_ascii=False),encoding='utf8')
        print(len(spans),'spans',len(events),'steps',len(paired),'joins')
    else:print(json.dumps((dict(spans=spans,joins=paired) if args.joins else spans),indent=2,ensure_ascii=False))
if __name__=='__main__':
    try:main()
    except (OSError,ValueError,KeyError,csv.Error,TypeError,AttributeError):
        print('Check the file, CSV fields, anonymous labels, timestamps and output location.',file=sys.stderr)
        sys.exit(2)
