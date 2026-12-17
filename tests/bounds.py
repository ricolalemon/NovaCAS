"""Stress parser, recursion budget, error cursor and memory bounds."""
from machine import os_call,L,END,new,extract,word
import random
rnd=random.Random(19284)
def check(s,entry='ANALYZE'):
    m=new(entry)
    a=L['INPUT']
    m.memory[a:a+len(s)+1]=s.encode()+b'\0'
    m.memory[L['LENGTH']]=len(s)
    before=bytes(m.memory)
    # A full 1000-digit factorial is about 2200 emulated frames.
    # Series and repeated changes of variable can load extra overlays.
    # Limit this allowance to the expression-tree banks.
    limit=450
    for frame in range(4500):
        active=m.memory[L['SPECIAL']]
        limit=max(limit,4500 if active in (14,21,45,115) else 800 if active in (8,19,22,23,24,25,26) else 450)
        if frame>=limit:break
        m.run()
        if os_call(m):continue
        if m.pc==END:break
    assert m.pc==END and m.sp==0xff02 and m.iy==0x89f0,(s,hex(m.pc),hex(m.sp))
    for p,q in [(0,L['LCD']),(L['STACKTOP'],L['BASE']),(a,a+70),(L['ENDOUT'],0xfef0)]:
        assert before[p:q]==m.memory[p:q],(s,hex(p),hex(q))
    assert m.memory[L['LINES']]<=(49 if m.memory[L["SPECIAL"]]==21 else 25)
    if word(m.memory[L['FIRSTERR']:L['FIRSTERR']+2]):
        assert m.memory[L['ERRORPOS']]<=len(s),s
    else:
        rows=extract(m)
        if m.memory[L["SPECIAL"]]==14 and len(rows)==1:
            assert rows[0] in ("MAX 1000 DIGITS","FRACTION >320 DIGITS"),(s,rows)
        elif m.memory[L["SPECIAL"]]==108:
            assert len(rows)>=3 and rows[0].startswith('P=') and any(q.startswith('H=') for q in rows) and rows[-1]=='Y=H+P',(s,rows)
        elif m.memory[L["SPECIAL"]]==115:
            assert rows and all(0<len(r)<=24 for r in rows),(s,rows)
        elif m.memory[L["SPECIAL"]] in (15,16,17,18):
            assert rows,(s,rows)
        else:
            assert len(rows)>=(2 if entry=="SERIES" else 4),(s,rows)
    return extract(m)
def gen(n):
    if not n:return rnd.choice(['X','Y','A','1','0','2','7','13','32767','.25'])
    if rnd.randrange(3)==0:
        return rnd.choice(['-(','SIN(','COS(','SQRT(','EXP(','INV(','LN(','TAN('])+gen(n-1)+')'
    return '('+gen(n-1)+rnd.choice(['+','-','*','/','^',''])+gen(n-1)+')'
items=['-'*68+'X','X'*69,'X^'*34+'X','X/'*34+'X','SIN('*8+'X'+')'*8,
       'X'+'^(-X)'*13,'X^9'+'+X'*33,'X+SIN(X^2)'*6,'1.'+'1'*65+'X',
       'X'+'('*34+')'*34,'X^2'+('/X^2'*16),'X^2+'+'X^'*32+'X']
for _ in range(3000):
    s=gen(rnd.randint(1,5))[:69]
    if rnd.randrange(5)==0:s=s[:rnd.randint(1,len(s))]
    items.append(s)
for s in items:check(s)
for s in items[:1100]:
    check(s.replace("Y","X").replace("A*","X*"),'SERIES')
for s in ['AX'*34,'X+'*33+'A','SIN('*8+'AX'+')'*8,'X^'*33+'Y','X/Y'*23,'A'+'^X'*34,'(AX+Y)'*11,'(X+Y+A)^2'*7]:check(s)
print('1,100 Taylor inputs and 8 multivariate edge cases also passed')
print(len(items),'inputs terminated within memory and display bounds')
extra=['449!','2^3321','10^999+9999','0'*68+'!',':1:2:1:X^7','1:2:3:4:5:6:7:8:9:0','SIN(X):Y:A:X','X+Y:2X:3Y','10^199+1','2^660/3^160','999999!']
for _ in range(350):
    extra.append(':'.join([gen(rnd.randrange(3)) for _ in range(rnd.choice((2,3,4,9)))])[:69])
    extra.append((':'+':'.join([gen(rnd.randrange(3)) for _ in range(rnd.choice((2,3,4)))]))[:69])
    extra.append(''.join(rnd.choice("1234567890+-*/^!()") for _ in range(rnd.randrange(1,70))))
assert ''.join(check(':1:2:1:X^7'))=='P=(X^7-14*X^6+126*X^5-840*X^4+4200*X^3-15120*X^2+35280*X-40320)H=(C1+C2*X)*EXP(-X)Y=H+P'
assert check(':1:0:1:SIN(X)')==['P=-X*COS(X)/2','H=(C1*COS(X)+C2*SIN(X))','Y=H+P']
for s in extra:check(s)
print(len(extra),'additional archive inputs passed')
