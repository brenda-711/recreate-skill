import sys, wave, numpy as np
def load(p):
    w=wave.open(p); sr=w.getframerate(); y=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768; return y,sr
def analyze(p):
    y,sr=load(p); hop=256; n=1024
    fr=np.lib.stride_tricks.sliding_window_view(y,n)[::hop]*np.hanning(n)
    S=np.abs(np.fft.rfft(fr,axis=1)); S=np.log1p(100*S)
    flux=np.maximum(0,np.diff(S,axis=0)).sum(1); flux=np.r_[0,flux]
    flux=(flux-flux.mean())/(flux.std()+1e-9); fps=sr/hop
    ac=np.correlate(flux,flux,'full')[len(flux)-1:]
    lo,hi=int(fps*60/180),int(fps*60/70)
    lag=lo+np.argmax(ac[lo:hi]); bpm=60*fps/lag; per=lag
    # phase
    best=max(range(per),key=lambda ph: flux[ph::per].sum())
    beats=np.arange(best,len(flux),per)/fps
    # onsets: peaks above 1.5 std
    pk=[i for i in range(1,len(flux)-1) if flux[i]>1.5 and flux[i]>=flux[i-1] and flux[i]>flux[i+1]]
    ons=[];last=-1
    for i in pk:
        t=i/fps
        if t-last>0.12: ons.append(round(t,2)); last=t
    return round(bpm,1), np.round(beats,2).tolist(), ons, round(len(y)/sr,2)
for p in sys.argv[1:]:
    bpm,b,o,d=analyze(p); print(p,'dur',d,'bpm',bpm); print('  beats',b); print('  onsets',o)
