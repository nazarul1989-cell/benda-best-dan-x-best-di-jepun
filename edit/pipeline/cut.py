import json, subprocess, numpy as np, sys
S=sys.argv[1]
SR=48000
raw=subprocess.run(["ffmpeg","-v","error","-i",f"{S}/media/voice.m4a","-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True).stdout
a=np.frombuffer(raw,np.float32)
win=int(0.01*SR); n=len(a)//win
env=20*np.log10(np.sqrt((a[:n*win].reshape(n,win)**2).mean(1))+1e-9)
segs=json.load(open(f"{S}/work/voice_med.json"))
words=[dict(w=w['w'].strip(),s=w['s'],e=w['e']) for s in segs for w in s['words']]
# drop list: (word, approx start)
drop=[("Toti",51.86),("Kalau",79.46),("memang",79.56),("Nah",84.52),("ni,",84.70),("ya",111.00)]
def isdrop(w): return any(w['w']==d and abs(w['s']-t)<0.05 for d,t in drop)
# caption text fixes
fix={(77.80):"Beg",(78.14):None,(79.04):"muat",(81.68):"beg",(94.88):"saja",(60.56):"Lima",
     (21.30):"325",(21.60):None,(21.76):None,(21.90):None,(22.04):None,(22.40):"km/j,",(22.78):None,(68.02):"Bukan",(68.26):"saja sesak,",(95.00):"dari"}
def caption(w):
    for t,v in fix.items():
        if abs(w['s']-t)<0.03: return v if v is not None else ""
    return w['w']
def runs(ws, gap=0.22):
    out=[];cur=[]
    for w in ws:
        if isdrop(w):
            if cur: out.append(cur); cur=[]
            continue
        if cur and w['s']-cur[-1]['e']>gap: out.append(cur);cur=[]
        cur.append(w)
    if cur: out.append(cur)
    return out
def refine(s,e,thr=-42):
    # trim trailing/leading silence inside [s,e]
    i0,i1=int(s*100),int(e*100)
    seg=env[i0:i1]
    loud=np.where(seg>thr)[0]
    if len(loud)==0: return s,e
    return max(s,(i0+loud[0])/100-0.04), min(e+0.05,(i0+loud[-1])/100+0.09)
def build(ws,gap=0.22):
    rs=[];
    for r in runs(ws,gap):
        s,e=refine(r[0]['s']-0.06, r[-1]['e']+0.04)
        rs.append(dict(s=s,e=e,words=r))
    return rs
teaser=[w for w in words if 97.80<=w['s']<=99.3]
main=[w for w in words if w['s']>=3.9]
T=build(teaser); M=build(main)
# keep a tiny breath between runs
GAP=0.07
timeline=[];t=0
for part,rs in (("teaser",T),("main",M)):
    for r in rs:
        d=r['e']-r['s']
        timeline.append(dict(part=part,src_s=round(r['s'],3),src_e=round(r['e'],3),dst=round(t,3),
          words=[dict(text=caption(w),s=round(t+w['s']-r['s'],3),e=round(t+w['e']-r['s'],3),orig=w["w"],src=w["s"]) for w in r['words']]))
        t+=d+GAP
    if part=="teaser": t+=1.2   # title smash room after teaser
json.dump(timeline,open(f"{S}/work/timeline.json","w"),indent=1,ensure_ascii=False)
print("orig 117.4s -> edited",round(t,2),"s; runs",len(timeline))
removed=sum(1 for _ in [])
# render audio: concat with 8ms fades
parts=[];
out=np.zeros(int((t+0.5)*SR),np.float32)
for r in timeline:
    s,e=int(r['src_s']*SR),int(r['src_e']*SR); seg=a[s:e].copy(); f=int(0.008*SR)
    seg[:f]*=np.linspace(0,1,f); seg[-f:]*=np.linspace(1,0,f)
    d=int(r['dst']*SR); out[d:d+len(seg)]+=seg
open(f"{S}/work/voice_cut.f32","wb").write(out.tobytes())
for r in timeline: print(f"{r['dst']:6.2f} [{r['src_s']:6.2f}-{r['src_e']:6.2f}] "+" ".join(w['text'] for w in r['words']))
