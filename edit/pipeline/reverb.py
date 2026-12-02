import sys, numpy as np, subprocess
from scipy.signal import fftconvolve, butter, sosfilt
src, out = sys.argv[1], sys.argv[2]
SR=48000
raw=subprocess.run(["ffmpeg","-v","error","-i",src,"-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True).stdout
x=np.frombuffer(raw,np.float32).astype(np.float64)
rng=np.random.default_rng(7)
rt60=float(sys.argv[4]) if len(sys.argv)>4 else 0.55; n=int(SR*rt60*1.2); t=np.arange(n)/SR
pre=int(0.018*SR)
def ir():
    h=rng.standard_normal(n)*np.exp(-6.91*t/rt60)
    # early reflections
    for d,g in [(0.007,.5),(0.013,.4),(0.021,.33),(0.029,.25),(0.037,.2)]:
        h[int(d*SR)]+=g*rng.choice([-1,1])
    h=sosfilt(butter(2,[250,6500],btype='band',fs=SR,output='sos'),h)
    h=np.concatenate([np.zeros(pre),h]); return h/np.sqrt((h**2).sum())
L=fftconvolve(x,ir())[:len(x)]; R=fftconvolve(x,ir())[:len(x)]
wet=float(sys.argv[3]) if len(sys.argv)>3 else 0.16
y=np.stack([x+wet*L, x+wet*R],1)
y/=max(1e-9,np.abs(y).max())/0.9
open(out+".f32","wb").write(y.astype(np.float32).tobytes())
