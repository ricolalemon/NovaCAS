"""Predict each LCD using the packaged Z80 program. No USB access."""
from machine import ROOT, extract,run
from nova9_ui import Calc, slots, ORIGINAL
from ui import KEYS,COOKED
from hashlib import sha256

def digest(b):
    return sha256(b).hexdigest()

def scenarios():
    at=['clear','apps','7']
    der=at+['apps','3']
    ab=['catalog','4','X',')']
    end=[':', 'X',':','0',')','enter']
    yield ('AT(0^X:X:2)',at+['0','^','X',':','X',':','2',')','enter'],['Y=0'])
    yield ('AT((-1)^X:X:2)',at+['(','-','1',')','^','X',':','X',':','2',')','enter'],['Y=1'])
    yield ('AT(DER(X*ABS(X)):X:0)',der+['X','*']+ab+[')']+end,['Y=0'])
    yield ('AT(DER(ABS(X)):X:0)',der+ab+[')']+end,['UNDEFINED IN REALS'])
    yield ('AT(DER(ABS(X)^3:2):X:0)',der+ab+['^','3',':','2',')']+end,['Y=0'])
    yield ('X^0-1',['clear','X','^','0','-','1','enter'],['Y=0','WHERE X<>0','X=ALL IN DOMAIN','D=0','I=0+C'])

def plan():
    c=Calc(apd=0)
    rows=[]
    def append(key,answer=None):
        assert not c.done and slots(c)==ORIGINAL
        rows.append(dict(i=len(rows),key=key,code=COOKED[KEYS[key]] if key else None,
                         expr=c.expr,answer=answer,sha256=digest(c.display),lcd=c.display))
    append(None)
    for expr,keys,answer in scenarios():
        for key in keys:
            c.press(key)
            append(key,answer if key=='enter' else None)
        assert c.expr==expr and extract(c.m)==run(expr)==answer,(c.expr,expr,extract(c.m))
    c.press('mode')
    assert c.done and slots(c)==ORIGINAL and not any(c.m.memory[0x9340:0x9640])
    return rows

def public(rows):
    return [{k:v for k,v in r.items() if k!='lcd'} for r in rows]

if __name__=='__main__':
    rows=plan()
    print(len(rows),[(r['i'],r['expr'],r['answer']) for r in rows if r['answer']])
