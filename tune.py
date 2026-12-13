import numpy as np,subprocess as sp,scipy.io.wavfile as wav,scipy.signal as sig
from functools import lru_cache
from io import BytesIO
from zipfile import ZipFile
F=44100
@lru_cache(None)
def raw(n):
 with ZipFile('audio.zip') as source:
  sr, data=wav.read(BytesIO(source.read(n+'.wav')))
 if sr!=F: raise ValueError('Se requieren 44100 Hz')
 return data
def clip(n,t,d):
 i=round(t*F);return raw(n)[i:i+round(d*F)].copy()
def pitch(x,s):
 return sig.resample(x,round(len(x)/2**(s/12)),axis=0)
