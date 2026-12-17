"""Differential editing test through the TI OS and fast key paths.
Both paths use the program bytes. The editor reference below uses only
Python strings. Keyboard timing, interrupts and real debounce are not simulated.
"""
import random
from ui import Calc
from entry import marks
from interaction import invariant, val
from statistics import median
def apply(text,p,k):
    if k=='up':p=0
    elif k=='down':p=len(text)
    elif k=='left':p=max(p-1,0)
    elif k=='right':p=min(len(text),p+1)
    elif k=='del':
        if p:
            text=text[:p-1]+text[p:]
            p-=1
    else:
        token={'sin':'SIN(','cos':'COS(','ln':'LN(','sq':'^2','sqrt':'SQRT('}.get(k,k)
        assert len(token)+len(text)<=69
        text=text[:p]+token+text[p:]
        p+=len(token)
    return text,p
def test(seed=8431216,n=8192):
    rng=random.Random(seed)
    c1=Calc(apd=0).press('clear')
    c2=Calc(apd=0).press('clear')
    s='';p=0;fast=0;deletes=0;mid=0;gaps=0
    ticks=[]
    bag=['up','down','right','left','left','left','right']+['del']*7+list('1X23X45X6+-*/()')+['sin','ln','cos','sqrt','sq']
    for i in range(n):
        k=rng.choice(bag)
        if i%256<69:k='X' if len(s)<69 else 'left'
        elif i%256<139:k='del' if i%256!=69 else 'down'
        elif len(s)>=64:k=rng.choice(['up','down','del','del','left','right'])
        if k=='del' and p>0:
            deletes+=1
            if p<len(s):mid+=1
        s,p=apply(s,p,k)
        cached=val(c1,'editcache')
        raw=bool(cached and rng.randrange(7)>0)
        fast+=raw
        gaps+=not raw
        c1.m.ticks_to_stop=2000000
        c1.press(k,raw=raw)
        t=2000000-c1.m.ticks_to_stop
        assert 0<t<2000000
        if raw:ticks.append(t)
        c2.press(k)
        assert (c1.expr,val(c1,'cursor'))==(s,p)==(c2.expr,val(c2,'cursor')),(i,k,c1.expr,s,p)
        assert c1.display==c2.display,(i,k)
        marks(c1)
        invariant(c2)
    assert max(ticks)<80000
    assert fast>5000 and deletes>=2000 and mid>240
    assert c1.press('mode').done and c2.press('mode').done
    print(n,'events',fast,'fast',gaps,'idle',deletes,'deletions',mid,'in the middle. Raw editor T-states median, p95, max:',median(ticks),sorted(ticks)[int(.95*len(ticks))],max(ticks))
if __name__=='__main__':test()
