# original sound: music + synthesized wind, drips, blower, hat landing
import numpy as np,subprocess as sp,wave
SR=48000; T=439/24; N=int(T*SR); rng=np.random.default_rng(5); t=np.arange(N)/SR
m=np.frombuffer(sp.run(['ffmpeg','-v','error','-ss','0.72','-i','music.mp3','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,2)
out=np.zeros((N,2)); L=min(N,len(m)); out[:L]+=m[:L]*.95
def band(lo,hi,n,seed):
    r=np.random.default_rng(seed); F=np.fft.rfft(r.standard_normal((n,2)),axis=0); f=np.fft.rfftfreq(n,1/SR)
    F*=(1/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4))[:,None]; x=np.fft.irfft(F,n,axis=0); return x/np.sqrt((x**2).mean())
def env(a,b,fi,fo): return np.clip((t-a)/fi,0,1)*np.clip((b-t)/fo,0,1)
out+=band(260,900,N,1)*(.030*(1+.5*np.sin(2*np.pi*.55*t))*env(0,3.6,.2,.25))[:,None]
out+=band(500,6500,N,2)*(.085*env(6.0,8.75,.07,.12)*(1+.12*np.sin(2*np.pi*9*t)))[:,None]
out+=band(700,5000,N,3)*(.018*env(8.7,11.35,.05,.3))[:,None]
def add(x,at,g,pan=.5):
    i=int(at*SR); x=x[:N-i]; out[i:i+len(x),0]+=x*g*(1-pan)*1.4; out[i:i+len(x),1]+=x*g*pan*1.4
def drip(f): u=np.arange(int(.09*SR))/SR; return np.sin(2*np.pi*(f*u+f*4.5*u*u))*np.exp(-u*45)*np.minimum(1,u*900)
for at,f,p in ((.55,900,.4),(1.25,1150,.6),(1.95,820,.45),(2.7,1050,.55),(3.9,980,.3),(4.62,1200,.35),(5.35,880,.3)): add(drip(f),at,.13,p)
u=np.arange(int(.28*SR))/SR; add(np.sin(2*np.pi*(95*u+90*(1-np.exp(-u*30))/30))*np.exp(-u*17)+band(300,2500,len(u),7)[:,0]*np.exp(-u*60)*.25,327/24+1.12,.32)
out*=np.clip((T-t)/.35,0,1)[:,None]; out=np.tanh(out*1.05); 
with wave.open('snd.wav','wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out.clip(-1,1)*32000).astype('<i2').tobytes())
