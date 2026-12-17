"""Bit-exact tests of the expanded coefficient path in the assembled overlay."""
from machine import ROOT, L,END,new,extract
import re,random
rng=random.Random(1024035)
sym={k:int(s,16) for k,s in re.findall(r'^(\w+) = \$([0-9A-F]+)', (ROOT/'build/odsolve.lab').read_text(),re.M)}
block=(ROOT/'build/odsolve.bin').read_bytes()
m=new()
m.memory[L['FULLSLOT']:L['FULLSLOT']+len(block)]=block
m.set_breakpoint(L['TOOBIG'])
m.set_breakpoint(L['BADDIV'])
p=sym['OWX']
size=sym['OWWIDTH']
assert size==16
cap=(1<<127)-1
def trial(tag,a,b,want,r=None,fail=None):
    m.pc=sym[tag]
    m.sp=0xff00
    m.iy=0x89f0
    m.hl=p
    m.memory[p:p+size]=a.to_bytes(size,'little',signed=True)
    if tag=='OWSUM':
        m.de=p+size
        m.memory[p+size:p+size*2]=b.to_bytes(size,'little',signed=True)
    elif tag=='OWNUMBER':
        m.memory[L['RESULT']:L['ENDOUT']]=bytes([32])*600
        m.memory[L['OUTPTR']:L['OUTPTR']+2]=L['RESULT'].to_bytes(2,'little')
        m.memory[L['COL']]=m.memory[L['LINES']]=0
    else:m.de=b&0xffff
    for _ in range(30):
        m.run()
        if m.pc in (L['TOOBIG'],L['BADDIV'],END):break
    target=L[fail] if fail else L['TOOBIG'] if abs(want)>cap else END
    assert m.pc==target,(tag,a,b,want,hex(m.pc),hex(target))
    if m.pc!=END:return
    assert m.sp==0xff02 and m.iy==0x89f0
    q=int.from_bytes(m.memory[p:p+size],'little',signed=True)
    assert q==want,(tag,a,b,want,q)
    assert r==None or m.de==r,(tag,a,b,r,m.de)
    if tag=='OWNUMBER':
        result=bytes(m.memory[L['RESULT']:L['ENDOUT']]).decode().strip()
        assert result==str(a),(a,result)
if __name__=='__main__':
    for i in range(2300):
        a=rng.randrange(-cap,cap+1) if i>=8 else [0,1,-1,32767,256,-32768,cap,-cap][i]
        b=rng.randrange(-cap,cap+1)
        c=rng.randint(-32767,32767)
        d=rng.randint(1,32767)
        trial('OWSUM',a,b,a+b)
        trial('OWMULTIPLY',a,c,a*c)
        v=a//(1+abs(c))
        trial('OWMULTIPLY',v,c,v*c)
        trial('OWDIVIDE',a,d,abs(a)//d*(1 if a>=0 else -1),abs(a)%d)
        trial('OWNEGATIVE',a,0,-a)
        if i<100:trial('OWNUMBER',abs(a),0,abs(a))
    trial('OWDIVIDE',1,0,0,fail='BADDIV')
    trial('OWEXACT',7,3,0,fail='TOOBIG')
    print('11,500 signed 128-bit operations, 100 decimal outputs and two error paths checked')
