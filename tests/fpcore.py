"""48-bit arithmetic checked against the exactly rounded rational result."""
import math, random, operator
from fractions import Fraction as Q
from machine import ROOT,new,END,L,re,word
def labels(k):return {name:int(addr,16) for name,addr in re.findall(r'^(\w+) = \$([0-9A-F]+)',(ROOT/('build/'+k+'.lab')).read_text(),re.M)}
F=labels('reals')
m=new()
def install(k):
    code=(ROOT/('build/'+k+'.bin')).read_bytes()
    m.memory[L['FULLSLOT']:L['FULLSLOT']+len(code)]=code
install('reals')
def exact_bits(q):
    if not q:return bytes(8)
    a,b=abs(q.numerator),q.denominator
    e=a.bit_length()-b.bit_length()
    if a<<max(-e,0)<b<<max(e,0):e-=1
    n,d=a<<max(47-e,0),b<<max(e-47,0)
    t=(2*n+d)//(2*d)
    if t==2**48:t//=2;e+=1
    assert 2**47<=t<2**48,(q,t,e)
    if not -127<=e<128:raise OverflowError
    return t.to_bytes(6,'little')+bytes((128+e,128 if q<0 else 0))
def unpack(t):
    if not t[6]:
        assert t[7]==0
        return Q(0)
    assert t[5]>=128 and t[7] in (128,0),t
    return (-1 if t[7] else 1)*word(t[:6])*Q(2)**(t[6]-175)
def setreg(label,t):
    i=F[label]
    m.memory[i:i+8]=t
def readreg(label='FPA'):
    i=F[label]
    return bytes(m.memory[i:i+8])
def execute(name,h=0,limit=60):
    m.sp=0xff00
    m.pc=F[name]
    m.hl=h&65535
    m.ix=F['FPSTACK']
    m.memory[m.sp:m.sp+2]=END.to_bytes(2,'little')
    for _ in range(limit):
        m.run()
        if m.pc==END:break
    assert m.pc==END and m.sp==0xff02 and m.iy==0x89f0 and m.ix==F['FPSTACK'],(name,hex(m.pc),hex(m.sp),hex(m.ix))
    return readreg()
def verify(a,b):
    x,y=exact_bits(a),exact_bits(b)
    a,b=unpack(x),unpack(y)
    setreg('FPA',x);setreg('FPB',y)
    execute('FPCOMPARE')
    assert bool(m.f&1)==(a<b) and bool(m.f&64)==(a==b),(a,b,m.f)
    total=1
    for name,op in [('FPADD',operator.add),('FPSUB',operator.sub),('FPMUL',operator.mul),('FPDIV',operator.truediv)]:
        if name=='FPDIV' and not b:continue
        ans=op(a,b)
        try:target=exact_bits(ans)
        except OverflowError:continue
        setreg('FPA',x);setreg('FPB',y)
        got=execute(name)
        assert got==target,(name,a,b,x.hex(),y.hex(),target.hex(),got.hex(),float(ans),float(unpack(got)))
        total+=1
    return total
if __name__=='__main__':
    rng=random.Random(841723)
    for i in range(-32768,32768):
        assert exact_bits(Q(i))==execute('FPINT',i),i
    print('65,536 signed integer loads exact')
    n=0
    interesting=[Q(0),Q(1),Q(-1),Q(2),Q(-2),Q(1,3),Q(-7,13),Q(1,2**48),Q(2**48-1),Q(2**94),Q(1,2**78)]
    for a in interesting:
        for b in interesting:n+=verify(a,b)
    def val(e):return rng.choice([-1,1])*rng.randrange(2**47,2**48)*Q(2)**(e-47)
    for i in range(12500):
        e=rng.randrange(-100,101)
        a=val(e)
        if i%4==0:b=val(e-rng.randrange(0, min(60,128+e)))
        elif i%4==1:b=-a+Q(2)**(e-47)*rng.randrange(-10000,10001)
        else:b=val(rng.randrange(-120,121))
        n+=verify(a,b)
    print(n,'bit-exact signed comparisons and rounded binary operations')
