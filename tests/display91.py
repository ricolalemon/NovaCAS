"""Visual layout, malformed input, clipping and immutable preview tests."""
import random,re
from nova9_ui import Calc,path,invariant,slots,settext,ST,ORIGINAL
from machine import ROOT,L,extract
tags={k:int(v,16) for k,v in re.findall(r'^(\w+) = \$([0-9A-F]+)',(ROOT/'build/nvview.lab').read_text(),re.M)}
def draw(c,s,pan=True):
    settext(c,s)
    path(c,'left','right')
    init=c.display
    def snapshot():
        m=c.m.memory
        return (c.expr,bytes(m[L['INPUT']:L['INPUT']+70]),m[L['CURSOR']],slots(c))
    before=snapshot()
    path(c,'apps','enter')
    assert c.m.memory[ST]==144 and snapshot()==before
    v=c.display
    assert init!=v and len(v)==768
    if pan:
        for k in ('right','right','left','+','-','left'):
            path(c,k)
            assert snapshot()==before
        assert c.display==v,s
    path(c,'0')
    assert snapshot()==before and c.display==init
    return v
def main():
    c=Calc(apd=0)
    assert tags['QFENCE']-tags['VPFLOOR']>=1024
    g='INT(EXP(-A*X^2):-INF:INF)'
    assert draw(c,g)==draw(c,'INT(EXP(-A*X^2):X:-INF:INF)')
    assert draw(c,'INT(X^2)')==draw(c,'INT(X^2:X)')
    assert draw(c,'INT(X^2:A:Y)')!=draw(c,'INT(X^2:Y:A)')
    assert draw(c,'INT(T^2:T:0:1)')!=draw(c,'INT(T^2:X:0:1)')
    allviews=[]
    for s in ['GAMMA(X)','GAMMA','GAMM(X)','GAMMA(-T)','GAMMA(X)^2','PI','INF','-INF','+INF','-PI','EXP(X)','EXP(X)^2','EXP(X^2)','EXP(-X)','EXP(EXP(X))','INT(X)','INT(X:0:1)','INT(X:1:0)','INT(SIN(X)/X:0:INF)','INT(1/(X^2+1))','INT(1/(1+(X/Y)^2):T:A+B:Y^2)','INT(INT(T:T:0:X):X:0:1)','DER(INT(X^2:X):X)','INT(X:2:','INT(X:YY)','INT(X:A:B:C:D)','INT(X:PI)','INT(X:0:)','INT(-INF','INT(X:INF:INF)','INT(PI)','SIMP(INT(EXP(X):X:1:2))']:
        allviews.append(draw(c,s))
    assert len(set(allviews))==len(allviews)
    rng=random.Random(2931)
    word=['GAMMA(','WM(','PSI(','X','T','A','B','INT(','EXP(','SQRT(','PI','INF','1','0','/','-','+','^',')','(',':']
    for i in range(240):
        s=rng.choice(['INT(','INT(INT(','EXP(','INT(EXP(','EXP(INT('])+''.join(rng.choices(word,k=rng.randrange(2,30)))+rng.choice(['',')',':0:INF)',':X:-INF:INF)',')'*6])
        draw(c,s[:69],i%4==0)
    for i in range(1,13):
        for name in ('INT','EXP'):
            s=name+'('
            draw(c,s*i+'X'+')'*i)
    assert c.press('mode').done and slots(c)==ORIGINAL
    print('Integral variables, endpoints, infinity, powers, pan, 240 edited spans and 24 nested layouts checked')
if __name__=='__main__':main()
