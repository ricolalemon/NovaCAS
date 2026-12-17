"""Bind simultaneous parameters in real NVSLOTS, including restart, domain
restrictions, call-by-value substitutions and cyclic definition checks.
"""
from nova9_ui import Calc, path, command, slotlist, slots, SLOT_BASE, ORIGINAL, extract
from collections import Counter
import random
count=Counter()
def check(c,s,want):
    got=command(c,s)
    assert got==want,(s,got,want)
def reboot(c):
    old=slots(c)
    c.press('mode')
    assert c.done and slots(c)==old
    c=Calc(apd=0)
    c.m.memory[SLOT_BASE:SLOT_BASE+222]=old
    return c
def many():
    rng=random.Random(92336)
    names='XYABTZUN'
    c=Calc(apd=0)
    for size in range(1,9):
        for j in range(7):
            vs=rng.sample(names,size)
            label='FGH'[j%3]
            # Asymmetric so swapped and cascading replacements fail.
            f='+'.join(str(i+1)+'*'+a for i,a in enumerate(vs))
            source=':'.join(vs+[f])
            want=label+'('+':'.join(vs)+')='+f
            check(c,'DEF('+label+':'+source+')',want)
            assert slotlist(c)['FGH'.index(label)]==source
            if j==0:
                c=reboot(c)
                count['restarts']+=1
            check(c,'SHOW('+label+')',want)
            count['definitions']+=1
            for _ in range(3):
                xs=[rng.randint(-9,9) for a in vs]
                s='SIMP('+label+'('+':'.join(map(str,xs))+'))'
                check(c,s,'Y='+str(sum((i+1)*v for i,v in enumerate(xs))))
                count['numeric calls']+=1
            order=rng.sample(vs,size)
            prefix='AT('+label+'('+':'.join(order)+'):'
            vsvals=dict(zip(vs,rng.sample(range(10),size)))
            s=prefix+':'.join(a+':'+str(b) for a,b in vsvals.items())+')'
            check(c,s,'Y='+str(sum((i+1)*vsvals[x] for i,x in enumerate(order))))
            count['simultaneous permutations']+=1
    for name in 'FGH':
        assert command(c,'DEL('+name+')').startswith('CLEARED')
    assert slots(c)==ORIGINAL
def examples():
    c=Calc(apd=0)
    path(c,'clear','apps','right','right','6','demo','enter')
    assert extract(c.m)[0]=='H(X:Y)=X*Y' and slotlist(c)==['','','X:Y:X*Y']
    path(c,'clear','apps','right','right','3','demo','enter')
    assert extract(c.m)[0]=='Y=6'
    count['keypad examples']+=2
    for s,w in [
        ('DEF(F:X:Y:X^2+3*Y)','F(X:Y)=X^2+3*Y'),
        ('DEF(G:Y:X:F(Y:X)+X)','G(Y:X)=F(Y:X)+X'),
        ('DEF(H:U:N:G(U:N)+F(N:U))','H(U:N)=G(U:N)+F(N:U)'),
        ('SIMP(H(2:3))','Y=31'),
        ('DER(F(T:A):T)','D=2*T'),
        ('DER(F(T:A):A)','D=3'),
        ('DER(H(X:Y):X:Y)','D=0'),
        ('AT(INT(F(X:A):0:B):A:1:B:3)','Y=18'),
        ('AT(X/Y:X:Y:Y:X)','Y=Y/XWHERE X<>0'),
        ('DEF(F:Y:X:SQRT(Y)/X)','F(Y:X)=SQRT(Y)/X'),
        ('SIMP(F(X:Y))','Y=SQRT(X)/YWHERE X>=0WHERE Y<>0'),
        ('WITH(SIMP(F(X:Y)):LT(X:0))','UNDEFINED IN REALS'),
        ('WITH(SIMP(F(Y:T)):EQ(X:1))','Y=SQRT(Y)/TIF X-1=0WHERE Y>=0WHERE T<>0'),
        ('SIMP(F(4:0))','UNDEFINED IN REALS'),
        ('AT(LN(X)/Y:X:Y:Y:X)','Y=LN(Y)/XWHERE Y>0WHERE X<>0'),
        ('DEF(F:Y:X:X/Y)','F(Y:X)=X/Y'),
        ('WITH(SIMP(F(Y:X)):GT(Y:0))','Y=X/YIF Y>0')]:
        check(c,s,w)
        count['composition and domains']+=1
    prior=slots(c)
    for s,w in [
        ('DEF(F:1:X)','EXPECTED A VARIABLE'),
        ('DEF(F:X:X:X)','DUPLICATE VARIABLE'),
        ('DEF(H:A:B:T:A:T)','DUPLICATE VARIABLE'),
        ('DEF(F:X:Y:H(Y:X))','CYCLIC DEFINITION'),
        ('DEF(F:X:Y:F(Y:X))','CYCLIC DEFINITION'),
        ('DEF(F:X:Y:DEL(H))','INVALID DEFINITION'),
        ('DEF(F:X:Y:SHOW(G))','INVALID DEFINITION'),
        ('AT(DEL(F):X:2:Y:1)','USE SEPARATELY'),
        ('F(X)','TOO FEW ARGUMENTS'),
        ('G(1:2:3)','TOO MANY ARGUMENTS'),
        ('AT(X:X:2:T)','MISSING VALUE'),
        ('AT(X:X:2:X:4)','DUPLICATE VARIABLE')]:
        check(c,s,w)
        assert slots(c)==prior
        count['failed edits kept all slots']+=1
    c=reboot(c)
    check(c,'SIMP(F(3:2))','Y=2/3')
    check(c,'DEF(F:X^2)','F(X)=X^2')
    check(c,'F(1:2)','EXPECTED ONE ARGUMENT')
    check(c,'SIMP(F(4))','Y=16')
    count['restarts']+=1
if __name__=='__main__':
    examples()
    many()
    print(dict(count))
