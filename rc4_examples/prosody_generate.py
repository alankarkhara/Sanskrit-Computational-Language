"""Generate controlled acoustic fixtures; periodic synthetic samples are not speech."""
from array import array
from io import BytesIO
import json
import math
from pathlib import Path
import random
import re
import sys
import wave

TEXT="Have Maya read the report."
RATE=8000


def fixture(stressed=(), *, mode="tones", rate=RATE, gain=1.0):
    tokens=list(re.finditer("[A-Za-z]+",TEXT))
    samples=array("h",[0]*(rate//10))
    info=[]
    cursor=100
    rand=random.Random(41)
    for i,m in enumerate(tokens):
        length=round(math.sqrt(len(m.group()))*94)+(120 if i in stressed else 0)
        f0=192 if i in stressed else 133
        power=(5900 if i in stressed else 2750)*gain
        for b in range(length*rate//1000):
            if mode=="silence":s=0
            elif mode=="noise":s=rand.randrange(-2200,2201)
            else:
                t=b/rate
                s=round(power*(math.sin(2*math.pi*f0*t)+.20*math.sin(4*math.pi*f0*t)))
            samples.append(min(32767,max(-32768,s)))
        info.append(dict(start=m.start(),end=m.end(),start_ms=cursor,end_ms=cursor+length))
        samples.extend([0]*(rate//25))
        cursor+=length+40
    if sys.byteorder!="little":
        samples.byteswap()
    f=BytesIO()
    with wave.open(f,"wb") as w:
        w.setparams((1,2,rate,0,"NONE","not compressed"))
        w.writeframes(samples.tobytes())
    return f.getvalue(),dict(language="en",text=TEXT,words=info)


def main():
    folder=Path(__file__).resolve().parent
    for name,accent in (("actor",(1,)),("object",(4,)),("neutral",()),("ambiguous",(1,4))):
        pcm,align=fixture(accent)
        (folder/("prosody_"+name+".wav")).write_bytes(pcm)
        (folder/("prosody_"+name+".json")).write_text(json.dumps(align,indent=2)+"\n",encoding="utf8")


if __name__=="__main__":
    main()
