"""Run 36 historical and five additional TI-89 comparison groups with the 9.5 Beta key map.
Only the Z80 program is under test. No TI-89 ROM or emulation is used.
"""
from pathlib import Path
import re,sys,json,math,base64,hashlib
from ui import Calc
from machine import L,extract,ROOT
from interaction import invariant
CASES = {
    'gauss': 'EXP(-X^2)',
    'gaussDef': '::EXP(-X^2):-1:1',
    'gaussNum': '::EXP(-X^2):-1:1',
    'mix': 'Y*EXP(-X^2)+A/(X^2+A^2)',
    'apartA': 'A/(X^2+A^2)',
    'period': '1/(2-COS(X))',
    'powerA': 'A*X^2',
    'bounds': '::X^2:A:Y',
    'siDef': '::SIN(X)/X:0:X',
    'si': 'TAY(SI(X):5)',
    'ap': 'APART((X^4-2X^2+X)/(2X^2+X+4))',
    'interval': 'X*SIN(X)+COS(X):0:3',
    'seq': '(1+1/X)^X:INF',
    'osc': 'SIN(X):INF',
    'di': '1:2:3:4',
    'detx': '1-X:2X:-3X:2X:1-4X:-X:6X:2X:1-7X',
    'eig': '1:-2:3:-2:4:1:-6:-2:7',
    'sumA': 'SUM(X^2:1:A)',
    'prodA': 'PROD(X^2:1:A)',
    'basel': 'SUM(1/X^2:1:INF)',
    'param': '1/(A^2+(Y*X)^2)',
    'paramExpanded': '1/(A^2+Y^2*X^2)',
    'fixed': '1/(2^2+(3*X)^2)',
    'lambert': 'EQ(2^(-X):X)',
    'lambertNum': '2^(-X)-X:0:1',
    'sides': 'X/(X-3):3',
    'collect': 'EQ(X+Y-5:2*X-5*Y)',
    'erfi': '::EXP(X^2):0:1',
    'erfiNum': '::EXP(X^2):0:1',
    'subst': '(6X+5)*SIN(3X^2+5X+2)',
    'parts': 'X*COS(4X)',
    'parts2': 'X^2*SIN(X)',
    'parts2Ans': 'X^2*SIN(X)',
    'log': 'LN(1000)',
    'sine1': 'EQ(SIN(X):1)',
    'sine0': 'EQ(SIN(X):0)',
    'linear': '2X-3Y-4:-X+7Y+12',
    'complex': 'X^2+9',
    'ode': ':1:2:1:X^2',
    'ivp': ':1:0:0:-9.8:0.29:3.8',
    'radical': 'SQRT(12)',
    'decimal': '0.25',
    'cancel': '(X^2+5*X+6)/(X+2)',
    'factor': 'X^5-1',
    'expand': '(X^2-X)(Y^2-Y)',
    'prime': '1729',
    'double': 'SIN(2X)',
    'trig': '2COS(X)^2-1',
    'logxy': 'LN(X*Y)-LN(X)',
    'sec': '1/COS(X):PI/4',
    'secNum': '1/COS(X):PI/4',
    'taylor': 'TAY(SIN(X):6)',
    'sinc': 'SIN(3X)/X:0',
    'derivative': 'X^3+4X^2',
    'sum': 'SUM(X^2:1:5)',
    'prod': 'PROD(X^2:1:5)',
    'matrix': 'A:1:1:A',
    'rref': '2:-3:4:-1:7:-12',
    'big': '2^3321',
    'bigOver': '2^3322',
    'fac': '449!',
    'facOver': '450!',
    'home': '(X-1)(X+2)',
}
ACTIONS = {'stat':'sides sec sinc seq osc', 'trace':'secNum lambertNum erfiNum gaussNum interval',
           'window':'prime factor expand eig'}
ACTION = {name:key for key,names in ACTIONS.items() for name in names.split()}
LOOKUP = {
    'SI(':['catalog','right','6'], 'INF':['inf'],
    'APART(':['catalog','left','3'],
    'EQ(':['catalog','left','left','8'],
    'SUM(':['catalog','left','1'], 'PROD(':['catalog','left','2'],
    'TAY(':['catalog','left','8'],
    'SQRT(':['sqrt'], 'EXP(':['exp'], 'SIN(':['sin'], 'COS(':['cos'],
    'LN(':['ln'], 'PI':['pi'], '^2':['sq'],
}
KEY_PRINT = {'catalog':'2nd 0','left':'←','sqrt':'MATH','exp':'LOG','pi':'2nd ^','inf':'2nd ,','right':'→',
             'sq':'x²','ans':'2nd (−)','!':'STO→',':':'PRGM','A':'VARS',
             'Y':',','X':'X,T,θ,n','*':'×','/':'÷','-':'−'}
TOKEN = re.compile('|'.join(map(re.escape,LOOKUP))+r'|.')

# Explicit commands supplement the historical one-key comparisons.
EXTRA={
 'solveCollect':'SOLVE(X+Y-5:2*X-5*Y)',
 'intMix':'INT(Y*EXP(-X^2)+A/(X^2+A^2))',
 'intParam':'INT(1/(A^2+(Y*X)^2))',
 'intPeriod':'INT(1/(2-COS(X)))',
 'dom':'DOM((X^2+5*X+6)/(X+2))',
 'hole':'SIMP((X^2+5*X+6)/(X+2))',
 'trigCollect':'TCOL(2COS(X)^2-1)',
 'trigExpand':'TEXP(SIN(2X))',
 'simpLog':'SIMP(LN(1000))',
 'withLog':'WITH(SIMP(LN(X*Y)-LN(X)):X:Y)',
 'defF':'DEF(F:1/COS(X))','limF':'LIM(F(X):PI/4)',
 'defH':'DEF(H:INT(SIN(T)/T:T:0:X))','seriesH':'SER(H(X):5)',
 'solveSin':'SOLVE(SIN(X):1)',
 'solveSin0':'SOLVE(SIN(X):0)',
 'matrixDet':'DET(A:1:1:A)',
 'dets':'DET(1-X:2X:-3X:2X:1-4X:-X:6X:2X:1-7X)',
 'primex':'FACTOR(1729)','factx':'FACTOR(X^5-1)',
 'symbolic':'INT(X^2:A:Y)',
 'siX':'INT(SIN(X)/X:0:X)',
 'simpRoot':'SIMP(SQRT(12))','simpDecimal':'SIMP(0.25)',
 'powerBranch':'INT(X^A)',
 'guass2':'INT(EXP(-A*X^2):0:1)',
 'surd2':'SOLVE((X^2-5)^2:16)',
 'trigShort':'SIMP((1-COS(X)^2)/SIN(X))',
 'series9':'SER(SIN(X)/X:6)',
 'der9':'DER(X^3+4X^2)',
 'expand9':'EXPAND((X^2-X)(Y^2-Y))',
 'scan9':'SCAN((X-1)(X+2))',
 'quadratic':'INT(1/(X^2+A))',
 'composite':'SOLVE(EXP(2X)-5EXP(X)+6:0)',
 'limsec':'LIM(1/COS(X):PI/4)','diffInt':'DER(INT(X^2*SIN(X)))','det4':'DET(A:X:Y:B)'}
EXTRA.update({
 'defRootH':'DEF(H:X:Y:Y^(1/X))','rootCall':'SIMP(H(3:27))','rootD':'DER(H(2:X))',
 'subSin':'AT(X+Y:X:SIN(Y))','subSwap':'AT(X/Y:X:Y:Y:X)','subTrig':'AT(SIN(A*X):A:2:X:PI/4)',
 'productExp':'SOLVE((X-A)*EXP(X):-X*(X-A))','expoW':'SOLVE(EXP(X):-X)','twoRealW':'SOLVE(X*EXP(X):-1/3)',
 'nestLog':'INT(INT(LN(X+Y):Y:0:X):X:0:A)','innerLog':'INT(LN(X+Y):Y:0:X)','nestPoly':'INT(INT(X*Y:Y:0:X):X:0:A)',
 'fiveFact':'5!','gammaSix':'SIMP(GAMMA(6))','gammaBeta':'INT(X^A*(1-X)^B:0:1)'})
PREREQ={'limF':'defF','seriesH':'defH','rootCall':'defRootH','rootD':'defRootH'}
KEY_PRINT.update({'apps':'APPS','demo':'Y=','clear':'CLEAR'})
for j,page in enumerate((ROOT/'src/commands9.txt').read_text().split('#')[1:]):
    for i,s in enumerate(page.splitlines()[1:],1):
        _,k,*_=s.split('|')
        if len(k)>1 or k in 'BTZUN':
            arrows=['right']*j if j<=3 else ['left']*(6-j)
            LOOKUP.setdefault(k,['apps']+arrows+[str(i)])
TOKEN = re.compile('|'.join(map(re.escape,sorted(LOOKUP,key=len,reverse=True)))+r'|.')
def runkey(name):
    c=Calc(apd=0)
    keys=[]
    def push(k):
        keys.append(KEY_PRINT.get(k,k.upper()))
        c.press(k)
        invariant(c)
    def expression(s):
        push('clear')
        for t in TOKEN.findall(s):
            for k in LOOKUP.get(t,[t]):push(k)
        assert c.expr==s,(name,c.expr,s)
    if name in PREREQ:
        expression(EXTRA[PREREQ[name]])
        push('enter')
    inp=CASES.get(name,EXTRA.get(name))
    expression(inp)
    action=ACTION.get(name,'enter')
    push(action)
    if name=='parts2Ans':
        for k in ('ans','3','enter'):push(k)
        assert c.expr!=inp and 'COS(' in c.expr
    assert c.m.memory[L['EDITING']],(name,c.expr,c.m.memory[L['HELPOPEN']])
    evaluated=c.expr
    rows=extract(c.m)
    shots=[]
    last=max(0,c.m.memory[L['LINES']]-8)
    while True:
        top=c.m.memory[L['SCROLL']]
        shots.append([top,base64.b64encode(c.display).decode('ascii')])
        assert len(c.display)==768
        if top>=last:break
        for _ in range(min(last-top,7)):c.press('down')
        assert c.m.memory[L['SCROLL']]==min(last,top+7),name
        assert extract(c.m)==rows
    layouts=[]
    if c.m.memory[L['SPECIAL']]==115:
        for _ in range(c.m.memory[L['SCROLL']]):c.press('up')
        c.press('apps')
        invariant(c)
        for j in range(25):
            if c.m.memory[L['BASE']+77]!=j:break
            layouts.append(base64.b64encode(c.display).decode('ascii'))
            c.press('down')
        c.press('0')
        invariant(c)
        assert extract(c.m)==rows
    assert c.press('mode').done
    return dict(expr=inp,evaluated=evaluated,action=action.upper(),rows=rows,keys=keys,shots=shots,layouts=layouts)
def runall():
    return {k:runkey(k) for k in [*CASES,*EXTRA]}
if __name__=='__main__':
    data=runall()
    (ROOT/'build/compare90.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))
    print(len(CASES),'historical operations,',len(EXTRA),'explicit operations,',sum(len(i['shots']) for i in data.values()),'screens')
    index={k:[r['evaluated'],{'WINDOW':'deep'}.get(r['action'],r['action'].lower()),EXTRA.get(PREREQ.get(k),'')] for k,r in data.items()}
    dest=ROOT/'preview'/'exercises.json'
    if '--index' in sys.argv:dest.write_text(json.dumps(index,indent=1,ensure_ascii=False)+'\n')
    assert json.loads(dest.read_text())==index
    if '--table' in sys.argv:
        for k,v in data.items():print(k,' | '.join(v['rows'])[:165])
