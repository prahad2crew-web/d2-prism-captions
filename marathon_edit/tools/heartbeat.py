# Synthesized heartbeat SFX (no external samples): lub-dub at given BPM, 48 kHz stereo wav
import numpy as np, wave, sys
sr=48000; dur=float(sys.argv[2]); bpm=float(sys.argv[3]); t=np.arange(int(sr*dur))/sr; y=np.zeros_like(t)
def thump(t0,f,amp,dec):
    m=t>=t0; tt=t[m]-t0
    env=(1-np.exp(-tt*400))*np.exp(-tt*dec)
    y[m]+=amp*env*np.sin(2*np.pi*(f*tt-8*tt**2))  # slight pitch drop
k=0.0
while k<dur:
    thump(k,55,1.0,18); thump(k,110,0.25,40); thump(k+0.27,48,0.7,22)
    k+=60/bpm
y=np.tanh(1.6*y); y/=np.abs(y).max(); y*=0.9
fade=np.clip((dur-t)/0.4,0,1); y*=fade
s=(np.stack([y,y],1)*32767).astype(np.int16)
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(s.tobytes())
