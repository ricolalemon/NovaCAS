"""Direct Z80 property tests of the guard used at the Lambert W cut."""
from machine import ROOT,new,END,L,re
import math
import random
labels={k:int(addr,16) for k,addr in re.findall(r'^(\w+) = \$([0-9A-F]+)',(ROOT/'build/branch.lab').read_text(),re.M)}
m=new()
code=(ROOT/'build/branch.bin').read_bytes()
m.memory[L['MATHSLOT']:L['MATHSLOT']+len(code)]=code
def run(name,h,d,c=0):
    m.pc=labels[name]
    m.sp=0xff00
    m.hl,m.de,m.bc=h&0xffff,d,c&0xffff
    for _ in range(10):
        m.run()
        if m.pc==END:break
    assert m.pc==END and m.sp==0xff02,(h,d,c,hex(m.pc),hex(m.sp))
    return m.hl-65536 if m.hl>=32768 else m.hl
rng=random.Random(548353)
worst=(0,0,0)
for j in range(96000):
    a,b=rng.randint(1,32767),rng.randint(1,32767)
    if j<32767:a,b=j+1,1
    elif j<65534:a,b=32767,j-32766
    got=run('LGLOG',a,b)
    worst=max(worst,(abs(got-2048*math.log(a/b)),a,b))
    assert worst[0]<5,(worst,got)
print('96,000 rational ln intervals. Maximum Q11 error and input',worst)
n=0
for _ in range(60000):
    x,y,d=rng.randrange(-32767,32768),rng.randrange(-32767,32768),rng.randint(1,32767)
    v=math.trunc(x*y/d)
    if abs(v)>32767:continue
    assert run('LGSCALE',x,d,y)==v,(x,d,y,v)
    n+=1
print(n,'signed 32-bit products divided by positive denominators passed')
