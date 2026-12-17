"""Full-range factorials plus targeted base-100 convolution and carry tests."""
from machine import run, ROOT, CODE, L, new, END, word, os_call, extract
from math import factorial
from random import Random
import re
rng=Random(725650)
lab={k:int(s,16) for k,s in re.findall(r'^(\w+) = \$([0-9A-F]+)',(ROOT/'build/b.lab').read_text(),re.M)}
block=(ROOT/'build/b.bin').read_bytes()
def number(n):
    v=abs(n)
    nbytes=(len(str(v))+1)//2 if v else 0
    return bytes([int(n<0)])+nbytes.to_bytes(2,'little')+bytes(int(str(v).rjust(nbytes*2,'0')[2*k:2*k+2]) for k in reversed(range(nbytes)))
m=new()
m.memory[L['FULLSLOT']:L['FULLSLOT']+len(block)]=block
m.set_breakpoint(lab['BOVERFLOW'])
def mul(a,b):
    m.pc=lab['BSTARTMUL']
    m.sp=0xff00
    m.memory[m.sp:m.sp+2]=END.to_bytes(2,'little')
    m.ix=lab['BSCRATCH']
    m.hl=m.ix+lab['BSIZE']
    for key,n,p in (('BBASE',a,m.ix),('BRIGHT',b,m.hl)):
        address=lab[key]
        m.memory[address:address+2]=p.to_bytes(2,'little')
        data=number(n)
        m.memory[p:p+lab['BSIZE']]=data.ljust(lab['BSIZE'],b'\xaf')
    safe=bytes(m.memory[lab['BTABLE']+2*256+100:0xfed0])
    for _ in range(2000):
        m.run()
        if m.pc in (END,lab['BOVERFLOW']):break
    else:raise AssertionError('multiplication deadline')
    assert bytes(m.memory[lab['BTABLE']+2*256+100:0xfed0])==safe
    want=number(a*b)
    if len(want)>lab['BSIZE']:
        assert m.pc==lab['BOVERFLOW'],(a,b,m.pc)
        return
    assert m.pc==END and m.sp==0xff02 and m.ix==lab['BSCRATCH']
    got=bytes(m.memory[m.ix:m.ix+len(want)])
    assert got==want,(a,b,got[:10],want[:10])
def cost(expr):
    m=new('ANALYZE')
    p=L['INPUT']
    m.memory[p:p+len(expr)+1]=expr.encode()+b'\0'
    m.memory[L['LENGTH']]=len(expr)
    m.ticks_to_stop=500000000
    for _ in range(6000):
        m.run()
        if m.pc==END:break
        if m.pc==0x28:assert os_call(m)
    assert m.pc==END and bytes(m.memory[0x9d95:0x9d95+len(CODE)])==CODE
    return 500000000-m.ticks_to_stop
for k in range(450):
    result=''.join(run(str(k)+'!'))
    assert result.split('X=')[0]=='Y='+str(factorial(k)),k
assert run('450!')==['MAX 1000 DIGITS']
print('450 full factorials and one overflow checked')
cases=[]
for n in [1,2,10,11,12,99,127,128,140,243,248,249,250,251,255,256,257,258,288,310,440,497,498,499,500]:
    for msize in sorted(set([1,2,3,max(1,500-n),501-n,502-n])):
        if msize>500:continue
        for a,b in [(100**n-1,100**msize-1),(100**(n-1)+1,-100**(msize-1))]:
            cases.append((a,b))
for _ in range(280):
    k=rng.randrange(1,1001)
    n=rng.randrange(1,k+1)
    a,b=rng.randrange(10**n),rng.randrange(10**(k+1-n))
    cases.append((a,-b))
for a,b in cases:mul(a,b)
print(len(cases),'base-100 products, table bounds and carry paths verified')
for s,v in [('449!',factorial(449)),('2^3321',2**3321),('100!',factorial(100)),('(4!)!',factorial(24)),('10+(70!*(50!+1))',10+factorial(70)*(factorial(50)+1)),('200!/199!',200),('100!*250!',factorial(100)*factorial(250)),('6!^10',720**10)]:
    assert ''.join(run(s)).split('X=')[0]=='Y='+str(v),s
    t=cost(s)
    print(s,t,'T-states without ROM waits')
    if s in ('449!','2^3321'):assert t<25_000_000
