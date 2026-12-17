"""Call the actual assembled coefficient normalizer with arbitrary DAGs.

The integration results are tested separately. Here we check the invariant
P = sign * content * X^low * primitive as an identity in Z[X], including
rejects that would be unsafe to accept by truncation or modular overflow.
"""
import random,re
from math import gcd
from functools import reduce
from machine import L,ROOT,END,new,word

lab={k:int(n,16) for k,n in re.findall(r'^(\w+) = \$([0-9A-F]+)',(ROOT/'build/u.lab').read_text(),re.M)}
raw=(ROOT/'build/u.bin').read_bytes()
assert L['MATHSLOT']+len(raw)<=lab['UNORM']<lab['UCOEFF']==L['SFENCE']-64

def add(a,b,sign=1):
    r=list(a)+[0]*max(0,len(b)-len(a))
    for j,x in enumerate(b):r[j]+=sign*x
    while len(r)>1 and not r[-1]:r.pop()
    return r
def mul(a,b):
    r=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):r[i+j]+=x*y
    return add(r,[0])

def exercise(tree,accept=True,near=False,fill=False):
    m=new('PROTECT')
    mem=m.memory
    mem[L['MATHSLOT']:L['MATHSLOT']+len(raw)]=raw
    entries=[(0,0,i) for i in range(4)]+[(ord('X'),0,0)]
    def intern(t):
        if t=='X':return 4
        if type(t)==tuple:
            op,b,c=t
            entry=(ord(op),intern(b),intern(c))
        else:
            assert isinstance(t,int) and 0<=t<=32767
            entry=(0,t//256,t%256)
        if entry not in entries:entries.append(entry)
        return entries.index(entry)
    root=intern(tree)
    if fill:
        for i in range(96-len(entries)):entries.append((0,100,i))
    assert len(entries)<=96
    p=L['LCD']
    mem[p:p+3*len(entries)]=bytes(x for n in entries for x in n)
    mem[L['TMARK']]=mem[L['TCOUNT']]=len(entries)
    m.a=root
    m.hl=lab['UPOLY']
    m.sp=(lab['UPENDING']+36 if near else L['STACKTOP'])-2
    endsp=m.sp+2
    mem[m.sp:m.sp+2]=END.to_bytes(2,'little')
    mem[L['OUTPTR']:L['OUTPTR']+2]=L['RESULT'].to_bytes(2,'little')
    for k in range(lab['UFACTORS'],lab['UPENDING']+16):
        mem[k]=(k*33+17)%256
    before=bytes(mem)
    for _ in range(100):
        m.run()
        if m.pc==END:break
    assert m.pc==END and m.sp==endsp and m.iy==0x89f0,(tree,hex(m.pc),hex(m.sp))
    for a,b in [(0,p+3*len(entries)),(lab['UFACTORS'],lab['UPENDING']+16),
                (L['MATHSLOT'],lab['UNORM']),(L['SFENCE'],len(mem))]:
        assert before[a:b]==mem[a:b],(tree,hex(a),hex(b))
    ok=not(m.f&1)
    assert ok==accept,(tree,accept,hex(m.hl),mem[L['TCOUNT']])
    if not ok:return
    def read(h):
        assert h<mem[L['TCOUNT']]
        op,b,c=mem[p+3*h:p+3*h+3]
        if op==0:return [b*256+c]
        if op==ord('X'):return [0,1]
        assert b<h and c<h
        u,v=read(b),read(c)
        if op==ord('^'):
            assert len(v)==1 and v[0]<32
            return reduce(mul,[u]*v[0],[1])
        if op==ord('*'):return mul(u,v)
        assert op in (43,45)
        return add(u,v,1 if op==43 else -1)
    source=read(root)
    primitive=read(m.a)
    assert primitive[0] and primitive[-1]>0 and reduce(gcd,primitive,0)==1,(tree,primitive)
    d=word(mem[lab['UCONTENT']:lab['UCONTENT']+2])
    assert d==reduce(gcd,source,0)>0 and d<=32767
    if mem[lab['ULEAD']]&128:d=-d
    low=mem[lab['ULOW']]
    assert source==[0]*low+[d*y for y in primitive],(tree,source,primitive,d,low)
    coeff=[int.from_bytes(mem[i:i+2],'little',signed=True) for i in range(lab['UCOEFF'],L['SFENCE'],2)]
    assert coeff==source+[0]*(32-len(source)),(tree,source,coeff)

def main():
    x='X'
    rng=random.Random(8900873)
    count=0
    for i in range(500):
        a,b,c,d=[rng.randint(1,24) for _ in range(4)]
        k=rng.randint(1,12)
        l=rng.randint(1,12)
        u=(rng.choice('+-'),('*',a,('^',x,k)),b)
        v=(rng.choice('+-'),c,('*',('^',x,l),d))
        t=('*',('*',rng.randint(1,9),u),v)
        if i%3==0:t=('-',0,t)
        if i%4==0:t=('*',t,('^',x,rng.randint(1,7)))
        exercise(t)
        count+=1
    for t in [32767,('-',0,32767),('+',32766,x),('*',32767,('^',x,31)),
              ('-',('*',255,x),('*',256,x)),('+',('*',257,x),('*',514,('^',x,2))),
              ('*',('+',x,1),('-',x,1)),('-',('*',32767,x),32767)]:
        exercise(t)
        count+=1
    rejected=[0,('-',x,x),('+',32767,1),('-',('-',0,32767),1),('*',256,128),
              ('*',('*',512,65),0),('^',x,32),('^',x,257),('^',x,('-',0,1)),
              ('*',('^',x,31),x),('/',x,2),('S',x,0)]
    blowup=('+',x,1)
    for i in range(4):blowup=('*',blowup,blowup)
    rejected.append(blowup)
    for t in rejected:exercise(t,False)
    exercise(('+',x,1),False,near=True)
    exercise(('+',('+',('*',x,5),('*',x,6)),2),False,fill=True)
    print(count,'exact polynomial identities,',len(rejected)+2,'bounded failures, scratch and stack guards checked')
if __name__=='__main__':main()
