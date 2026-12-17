"""Calculator-level terminal parenthesis completion: commit or retain atomically."""
from ui import Calc
from machine import L,extract,run
from interaction import invariant,val,caption
from entry import idle,marks,empty
def typed(seq):
    return Calc().press('clear').type(seq)
def success(seq,missing):
    c=typed(seq)
    draft=idle(c)
    complete=draft[0]+')'*missing
    c.press('enter')
    invariant(c)
    assert idle(c)[0]==complete,(draft,c.expr)
    if val(c,"editing"):assert idle(c)[1]==len(complete)
    assert extract(c.m)==run(c.expr),(draft,extract(c.m))
    assert idle(c.press('entry'))==draft
    marks(c)
    assert c.press('entry').expr==complete
    assert c.press("down").press("del").expr==complete[:-1]
    empty(c)
def check():
    n=0
    for k in range(1,9):
        for x in ['X','2','X+3','X/2','(X+1)','(X^2+1)^3','(X+1)(X-1)','A','Y']:
            success(['(']*k+list(x),k)
            n+=1
    for expr,k in [(['cos','sin','X'],2),(['sin','X','sq'],1),(['sqrt','1','+','X',')','(','X'],1),
        (['ln','sqrt','X','+','3'],2),(['catalog','left','1',*'X:1:9'],1),(['catalog','left','left','8','sin',*'X):1/2'],1),
        (['catalog','left','7','sin','X',')',':','3'],1),(['sin','pi'],1),(['(',*'4!'],1)]:
        success(expr,k);n+=1
    for l in range(1,68):
        success(['(']+['X']*(l-1)+["1"],1)
    print(n+67,'completed nested inputs, command arguments and cursor histories')
    rejected=0
    for s in [')X(X', ')(1', '((X)))(X','(X'+('1'*68),'((X'+('1'*65),'(',*['(X'+k for k in '+-*/^:.(']]:
        c=typed(s)
        original=idle(c)[0]
        c.press('enter')
        assert idle(c)[0]==original,(original,c.expr)
        empty(c);rejected+=1
    for idx in range(5):
        c=typed(['sin','X'])
        for _ in range(idx+1):c.press('left')
        assert c.press('enter').expr=='SIN(X'
        invariant(c);rejected+=1
    c=typed(['sin','X']).press('graph')
    assert c.expr=='SIN(X)' and extract(c.m)==run('SIN(X)')
    assert c.press('entry').expr=='SIN(X'
    print(rejected,'ambiguous or overlength entries unchanged, GRAPH and undo confirmed')
if __name__=='__main__':check()
