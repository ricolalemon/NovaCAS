"""Operational safety checks for the packaged Z80, without a physical TI."""
import random,sys
from collections import Counter
from machine import cas_bank,run,check_bank,missing,SLOT_BASE,L,ROOT,word
from cancel import exercise
from nova9_ui import Calc,path,settext,command,slots,ORIGINAL,ST
from interaction import invariant
def timings(s):
    # Each run must be interruptible while work is in progress. A faster
    # compiler can finish a small request before the old final 10.2M tick.
    c=settext(Calc(),s)
    c.press('left')
    frames=[]
    def frame(m):
        if m.pc==0x28:
            r=word(m.memory[m.sp:m.sp+2])
            if word(m.memory[r:r+2])==0x486a:frames.append(500000000-m.ticks_to_stop)
    c.watch=frame
    c.m.ticks_to_stop=500000000
    c.press('enter')
    assert len(frames)==2
    duration=frames[1]-frames[0]
    out=[0,1100000,3500000,7000000,min(10200000,85*duration//100)]
    assert out==sorted(set(out)),(s,duration,out)
    return out
def brakes():
    tasks=['INT(X^2:A:Y)','INT(1/(X^4+1))','SIMP((1-COS(X)^2)/SIN(X))',
           'SCAN(Y*EXP(-X^2)+A/(X^2+A^2))','SOLVE((X^2-1)^2:16)',
           'DET(1:X:1:0:Y:2:X:0:3:0:1:0:1:2:0:X)',
           'SER(EXP(SIN(X)):7)','INT(EXP(A*X^2+B*X))',
           'INT(1/((X-A)^2*(X-B)))','FACTOR(X^6-1)']
    values=[exercise(s,'enter',t)[0] for s in tasks for t in timings(s)]
    assert max(values)<3600000
    print('CLEAR',len(values),'interruptions and re-runs, max cancellation latency',max(values),'Z80 T-states')
def corruption():
    # Exercise every current page. Keep each probe tied to its
    # routine even when the VM linker reorders archived pages.
    probes = {
        'numeric':'SIMP(X)', 'main':'SIMP(X)', 'pretty':'SIMP(X)',
        'restrict':'DOM(1/X)', 'factor':'FACTOR(1001)', 'determinant':'DET(1:2:3:4)',
        'infinity':'LIM(1/X:INF)', 'factorint':'FACTOR(1001)', 'replace':'AT(X+1:X:2)',
        'polelift':'INT(((2*X^2+1)*LN(X)-1)*EXP(X^2)/LN(X)^2)',
        'circle':'INT(LN(5+3*COS(X)):0:PI)',
        'logstrip':'INT(X^(A-1)*ABS(SIN(LN(X))):0:1)',
        'rischode':'INT(EXP(X^2)/(X+1))', 'slope':'DER(SIN(X))', 'diff':'SCAN(X)',
        'unary':'SIMP(SIN(X))', 'apply':'SIMP(F(X))', 'series':'SER(EXP(X):3)',
        'splitbound':'INT(X^2:0:1)', 'advancedprim':'INT(KUM(1:3:X))',
        'compoundpowers':'INT(X*COS(X))', 'betapath':'INT(X^2:0:1)', 'solveeq':'SOLVE(X:1)',
        'evalnode':'SIMP(X)', 'trigexpand':'TEXP(SIN(2*X))',
        'waveseries':'INT(SIN(LN(SIN(LN(SIN(X))))))',
        'balance':'INT(SIN(LN(TAN(X)))/(SIN(X)*COS(X)):0:PI/2)',
        'shorten':'SIMP(X+1)', 'integral':'INT(X)', 'solve':'SOLVE(X:1)',
        'mellin':'INT(X^A*(-LN(X))^B:0:1)', 'present':'SIMP(X)',
        'expand':'EXPAND((X+1)^2)', 'simplify':'SIMP(X)', 'anti':'INT(X^X)',
    }
    cases = {cas_bank(name):expr for name,expr in probes.items()}
    expected = {'NVCORE'} | {k[:-5] for k in L if k.startswith("CAS") and k[3:-5].isdigit() and k.endswith("ENTRY")}
    assert cases.keys()==expected, cases.keys()^expected
    for bank,expr in cases.items():
        check_bank(bank,expr)
    for module,req in [('NVCAS','SIMP(X)'),('NVEXT1','INT(1/(X^4+1))')]:
        try:
            missing.add((ROOT/(module+'.8xv')).read_bytes()[59:68])
            assert run(req)==['!CHECK NV MODULES']
        finally:missing.clear()
    print('Verified module checks at',3*len(cases),'corrupted byte positions and two missing banks')
def malformed():
    rng=random.Random(95663)
    alphabet='1234XYZABTN:+-*/^!().$@'
    tokens='SIMP INT SCAN DER DOM SOLVE TEXP FACTOR EXPAND LIM SER WITH AT SUM PROD'.split()
    def term(d):
        if not d or rng.random()<.28:return rng.choice(['1','X','X','Y','A','B','2','3','X^2','X^-1','PI','1/2','0'])
        if rng.random()<.5:return rng.choice(['EXP','LN','SIGN','ABS','COS','ATAN','SIN','W','SQRT','SI','TAN','ERF','F'])+'('+term(d-1)+')'
        return '('+term(d-1)+rng.choice('+-*/^')+term(d-1)+')'
    cases=['SIMP('+'('*32+'X'+')'*30,'DER('+'X+'*31+'X)','INT('+'X^'*31+'2)',
           'EXPAND((1+X+Y+A+B+T+N)^16)','SIMP((1+X+Y+A+B+T+N)^16)','INT((X+1)^1000*COS(X))',
           'SCAN((X^2-1)^4*(X^2-4)^4*(X^2-9)^4)','SER(SIN(SIN(EXP(SIN(X)))):12)',
           'WITH(SIMP(X):GT(X:1):GT(A:2):EQ(B:3):GT(Y:3):NE(N:4))',
           'SCAN((1-X^3)^3/(1+X^4)^5)','SOLVE(ABS(ABS(ABS(ABS(X)-1)-3)-8):10)']
    for _ in range(200):
        s=rng.choice(tokens)+'('+''.join(rng.choices(alphabet,k=rng.randrange(0,69)))+')'
        cases.append(s[:69])
    for _ in range(640):
        s=rng.choice(['SIMP','INT','SCAN','SOLVE','DOM','DER','EXPAND','FACTOR'])+'('+term(rng.randint(1,5))+')'
        cases.append(s[:69])
    dist=Counter()
    for s in cases:
        try:r=run(s)
        except Exception:
            print('Guard failure for',s,flush=True)
            raise
        assert 1<=len(r)<=25 and r[0]!='!CHECK NV MODULES',(s,r)
        dist[r[0].split('=')[0]]+=1
    print(len(cases),'valid, invalid and over-budget requests guarded. Most common outcomes',dist.most_common(8))
def viewer():
    rng=random.Random(94131)
    c=Calc()
    for i in range(100):
        s=''.join(rng.choices('XX1234567+-*/^()AB$()YTN',k=rng.randint(1,69)))
        path(settext(c,s),'apps','enter')
        assert c.m.memory[ST]==0x90
        path(c,*rng.choices(['up','down','right','left','+','-'],k=5),'0')
        assert s==c.expr and slots(c)==ORIGINAL
    for s in ['INT(EXP(A*X^2+B*X+Y))','INT(1/(X^4+1))','SOLVE((X^2-A)^2:1)','INT(1/(A*X^2+B*X+Y))',
              'SCAN(X^2+A)','SER(SIN(X)/X:6)','INT((1+X^2)^(-3))','INT(X^(-1/2):0:T)']:
        result=command(c,s)
        before=bytes(c.m.memory[L['RESULT']:L['ENDOUT']])
        path(c,'apps')
        for i in range(25):
            path(c,'down',rng.choice(['right','left','+','-']))
            assert c.m.memory[ST+1]<25
        path(c,'0')
        assert c.expr==s and before==c.m.memory[L['RESULT']:L['ENDOUT']]
    print('Natural display survived 100 unfinished inputs and 200 answer transitions')
if __name__=='__main__':
    for test in (brakes,corruption,viewer,malformed):
        if len(sys.argv)==1 or test.__name__ in sys.argv:
            test()
            sys.stdout.flush()
