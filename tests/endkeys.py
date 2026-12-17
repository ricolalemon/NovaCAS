"""Drive the packaged UI via its cooked-key and scan-code paths.

One clean screen, one actual analysis, keyboard return and character
deletion per input. The emulator models GetKey, not contact bounce.
"""
import re
from ui import Calc,COOKED
from machine import run,extract,L
from interaction import val,invariant
from normalized import tests,cases,quotient_cases

def tokenize(expr):
    for token in re.findall(r'(?:SQRT|SIN|COS|LN|EXP)\(|.',expr):
        yield token if len(token)==1 else token[:-1].lower()

def pressed(c,k,raw=False):
    c.press(k,raw)
    invariant(c)
    return c

def main():
    assert COOKED[132]==0x0e and COOKED[65]==0x0f
    examples=[s for _,_,s in tests()]+[s for _,_,s in cases()]+[s for _,s in quotient_cases()]
    assert len(examples)==1150
    examples+=['449!','2^3321','(X+1)^7','X^8*EXP(X)*COS(X)']
    strokes=pages=manual=0
    for i,s in enumerate(examples):
        c=Calc(apd=4 if i%2 else 0)
        pressed(c,'clear')
        for j,k in enumerate(tokenize(s)):
            pressed(c,k,(j+i)%3!=0)
            strokes+=1
        assert c.expr==s,(i,s,c.expr)
        end=c.display
        pressed(c,'home')
        assert val(c,'cursor')==0
        pressed(c,'del',True)
        assert c.expr==s and val(c,'cursor')==0
        pressed(c,'end')
        assert val(c,'cursor')==len(s) and c.display==end,(i,s)
        pressed(c,'enter')
        assert val(c,'editing')==1 and c.expr==s,(i,s,extract(c.m))
        rows=run(s)
        assert extract(c.m)==rows
        n=val(c,'lines')
        top=c.display
        pressed(c,'end')
        assert val(c,'scroll')==max(0,n-8)
        bottom=c.display
        pressed(c,'end')
        assert c.display==bottom
        pressed(c,'home')
        assert c.display==top and not val(c,'scroll')
        if n>8:
            pages+=1
            assert top!=bottom and extract(c.m)==rows
            for _ in range((n-8+6)//7):
                pressed(c,'right')
                manual+=1
            assert c.display==bottom
            pressed(c,'up')
            pressed(c,'end')
            assert c.display==bottom
        if i%2:pressed(c,'enter')
        pressed(c,'del',i%3==1)
        assert val(c,'editing')==0 and c.expr==s[:-1] and val(c,'cursor')==len(s)-1
        pressed(c,'clear')
        pressed(c,'entry')
        assert c.expr==s[:-1] and val(c,'cursor')==len(s)-1
        c.press('mode')
        assert c.done
    print(len(examples),'end-to-end runs,',strokes,'entry keystrokes,',pages,'long results checked via',manual,'ordinary page steps, home/end, delete, history, exit')
if __name__=='__main__':main()
