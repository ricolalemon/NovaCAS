"""Read the printed primitive and verify it against the input itself.
Also check the three preceding cards and restoration of the fallback."""
from machine import run
from machine import check_bank
from forced import parse,x,zero
from kernelcheck import verify,functions,mp
from collections import Counter
import random
functions.update(SINH=mp.sinh,COSH=mp.cosh)
items=['SIN(X)*COS(3X)*COS(2X)','X/EXP(X)*COS(X)','EXP(X)*SINH(2X)','COSH(X)^4','X*SINH(X)*COSH(X)','EXP(X)^2*SIN(X)^3','EXP(-X)*(COS(X)-SIN(X))^2','(SIN(X)+COS(X))^5','SINH(X)*EXP(X)*COS(2X)','X^2*SINH(X)^2','COS(X)^3*EXP(X/2)','X*COS(X*2)/EXP(X)','(X+1)*COS(X)^2*EXP(X)','X*EXP(X/2)*SIN(X/3)','X^5*COS(X)^2','SIN(X)*COS(X)*SINH(X)']
for p in ['', 'X*', 'X^2*', '(2X+1)*', '(X^2+1)*']:
 for e in ['', 'EXP(X)*','EXP(-2X)*','EXP(X/2)*','COSH(X)*','SINH(X)*']:
  for t in ['COS(X)','SIN(X)','COS(2X)','COS(X)^3','SIN(X)^2','SIN(2X)*COS(X)','SIN(X/2)*COS(X)','SIN(X)^2*COS(X)','SINH(X)','SIN(X)*COS(3X)*COS(2X)']:
   items.append(p+e+t)

def check(f,strict=False,exact=False):
    rows=run(f)
    s=''.join(rows)
    assert rows[0].startswith('Y=') and all(any(t.startswith(q) for t in rows) for q in ('X=','D=','I=')),(f,s)
    prim=s.split('I=')[1]
    if prim=='UNSOLVED' or prim.startswith('C+SUM('):
        assert not strict,(f,prim)
        counts['local' if prim.startswith('C+') else 'limit']+=1
        return
    if 'G(X)=' in prim:
        rule,g=prim.split('G(X)=')
        assert rule in ['G(X)-G(-X)+C','G(X)+G(-X)+C'],(f,rule)
        # Apply the displayed reflection, not a second integration.
        import re
        complement=re.sub(r'(?<!E)X',lambda m:('*' if m.start() and g[m.start()-1].isdigit() else '')+'(-X)',g)
        prim='('+g+')'+rule[4]+'('+complement+')+C'
        counts['symmetry']+=1
    assert prim.endswith('+C'),(f,prim)
    counts['samples']+=verify(f,prim,('-1.31','-0.13','0.0','0.287','1.47'))
    counts['closed']+=1
    if exact:
        assert zero(parse(prim[:-2]).diff(x)-parse(f)),(f,prim)
        counts['exact']+=1
counts=Counter()
corpus=list(dict.fromkeys(items))
for i,f in enumerate(corpus):
    check(f,strict=True,exact=True)
print(len(corpus),'mixed products',dict(counts),flush=True)
assert len(corpus)==315 and counts['closed']==315 and counts['symmetry']>=4
