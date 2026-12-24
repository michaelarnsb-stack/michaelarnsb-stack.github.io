"""Transcribe the finished mix and compare each narration line with the script."""
import sys,re,difflib; sys.path.insert(0,'src'); from edit import *
import soundfile as sf, numpy as np
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
x,sr=sf.read('out/film.wav'); print('peak',round(float(np.abs(x).max()),3),'clipped',int((np.abs(x)>.999).sum())); x=resample_poly(x.mean(1),1,3).astype('f4')
m=WhisperModel('base.en',compute_type='int8',cpu_threads=2); ends=np.load('out/ends.npy'); n=lambda s: re.sub(r'[^a-z ]','',s.lower()).split()
for (at,tx,_,_),e in zip(VO,ends):
    a=x[int(max(0,at-.4)*16000):int((e+.4)*16000)]; g=' '.join(s.text for s in m.transcribe(a,beam_size=3)[0]); r=difflib.SequenceMatcher(None,n(tx),n(g)).ratio(); print('OK ' if r>.99 else 'BAD',round(r,2),tx,'' if r>.99 else '=> '+g)
