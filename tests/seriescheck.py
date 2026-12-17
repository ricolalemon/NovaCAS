"""Interpret the actual LCD recurrences. Compare their differentiated
coefficients with independent high-precision Taylor expansions of the input.
Only the equations on the LCD are used to compute Nova's coefficients.
"""
import ast
import itertools
import re
from kernelcheck import mp, formula, verify, functions, binary
from machine import run

def primitive(expr):
    return ''.join(run(expr)).split('I=')[-1]

def self_sum(m,l):
    # The inner powers, signs and factorials are matched by self_expr.
    # Sum the displayed finite inner sum first, then the outer terms.
    assert l>0
    w=mp.log(l)
    total=mp.mpf(0)
    for n in range(90):
        term=mp.mpf((-1)**n)/(n+1)**(n+1)
        row=term
        for k in range(1,n+1):
            term *= -(n+1)*w/k
            row += term
        total += m**n * row
    return total

functions['SELF']=self_sum
self_expr=re.compile(re.escape('SUM(N=0..INF,(')+r'(.+?)'+
    re.escape(')^N*SUM(K=0..N,(-1)^(N-K)*LN(')+r'(.+?)'+
    re.escape(')^K/(K!*(N+1)^(N-K+1))))'))

def equations(body):
    rules=[]
    for assignment in re.split(r'[,;](?=[A-Z][0N]=)',body):
        name,value=assignment.split('=',1)
        assert re.fullmatch('[A-Z][N0]',name),assignment
        text=value.replace('SUM(K=','SUM(').replace('..',',').replace('^','**')
        rules.append((name,ast.parse(text,mode='eval').body))
    return rules

def execute(rules,inputs,order):
    values=dict(inputs)
    def value(t,k=None):
        if isinstance(t,ast.Name):
            if t.id=='K':return k
            if t.id=='N':return n
            assert len(t.id)==2,t.id
            index={'N':n,'0':0}
            if k is not None:index.update(J=n-k,K=k)
            return values[t.id[0]][index[t.id[1]]]
        if isinstance(t,ast.Constant):return mp.mpf(t.value)
        if isinstance(t,ast.UnaryOp) and isinstance(t.op,ast.USub):return -value(t.operand,k)
        if isinstance(t,ast.BinOp):return binary[type(t.op)](value(t.left,k),value(t.right,k))
        assert isinstance(t,ast.Call) and not t.keywords
        if t.func.id=='SUM':
            a,b,arg=t.args
            return mp.fsum(value(arg,i) for i in range(int(value(a)),int(value(b))+1))
        assert t.func.id in ('COS','SIN','LN','SQRT','EXP')
        return functions[t.func.id](value(t.args[0],k))
    for n in range(order+1):
        for (name,index),tree in rules:
            if (index=='0')!=(n==0):continue
            seq=values.setdefault(name,[])
            assert len(seq)==n,(name,n,rules)
            seq.append(value(tree))
    return values

local='C+SUM(N=0..INF,FN*T^(N+1)/(N+1))LOCAL T=X-A,N>=1,J=N-KX0=A,X1=1,XN=0(N>1)'
chain=re.compile(r'C\+SUM\(N=0\.\.INF,U\[(\d),N\]\*X\^\(N\+1\)/\(N\+1\)\)W=([CS]+) INNER FIRST'
                 r'U\[0,1\]=1 REST 0 L=1\.\.\1 B=U\[L-1\],N>=1,J=N-K(.+?)'
                 r'U\[L\]=S IF W\[L\]=S ELSE C')
def series(expr,answer,centres=('.76','1.02'),order=8):
    match=chain.fullmatch(answer)
    if match:
        depth,letters,body=match.groups()
        assert len(letters)==int(depth)
        rules=equations(body.replace(')SN=', '),SN=').replace('/NCN=', '/N,CN='))
        centres=('0',)
    else:
        assert answer.startswith(local),(expr,answer)
        rules=equations(answer[len(local):])
    for centre in centres:
        a=mp.mpf(centre)
        expected=mp.taylor(formula(expr),a,order)
        seq=[a,mp.mpf(1)]+[mp.mpf(0)]*(order-1)
        if match:
            for letter in letters:
                seq=execute(rules,{'B':seq},order)[letter]
        else:
            seq=execute(rules,{'X':seq},order)['F']
        assert len(seq)==len(expected)==order+1
        for n,(actual,ref) in enumerate(zip(seq,expected)):
            assert abs(mp.im(ref))<mp.mpf('1e-30'),(expr,centre,n,ref)
            assert abs(actual-ref)<mp.mpf('1e-35')*(1+abs(ref)),(expr,answer,centre,n,actual,ref)
    return (order+1)*len(centres)

def check(expr,answer,points=('.76','1.02','1.12')):
    if answer.startswith('C+SUM('):
        return series(expr,answer)
    expanded=self_expr.sub(r'SELF((\1),(\2))',answer)
    assert 'SUM(' not in expanded,(expr,answer)
    return verify(expr,expanded,points)

def additional():
    for k in ('-3','-1','2','4'):
        for op in ('SIN','COS','EXP','SQRT'):
            yield f'{op}(({k}*X+4)/(2*X+3))'
        for op in ('LN','SQRT'):
            for trig in ('SIN','COS'):
                yield f'{op}(2*X+1)*{trig}({k}*X-1)'
                yield f'{trig}({k}*X-1)*{op}(2*X+1)'
        for trig in ('SIN','COS','EXP'):
            yield f'{trig}({k}*(X+1)^(-3)+1)'
            yield f'X^2*{trig}({k}*X^4+1)'
            yield f'{trig}({k}*X^4+1)/X^2'
    for a in (1,2,3):
        for op in ('LN','SQRT','INV'):
            yield f'{op}({a}*X^4+3)'
            yield f'{op}({a}*X^4+3)/X^2'
            yield f'X^2*{op}({a}*X^4+3)'
            yield f'{op}(SIN({a}*X/4))'
            yield f'{op}(COS({a}*X/4))'
        for op in ('LN','INV'):
            yield f'{op}(TAN({a}*X/4))'
    # Positive and negative moments, both sides of H=0 and W=0.
    for b in ('X+3','3*X+2','5-2*X','2*X+2'):
        for a in ('2*X+1','X-3','3*X+3'):
            for m in (-4,-2,-1,1,2,3,6):
                yield f'LN(({b})^3)/({a})^({m})'
    for op in ('LN','INV','SQRT',''):
        yield f'{op}((2*X+1)^(4*X+2))'
        yield f'{op}((X+1)^(-X-1))'
    for expr in ('SQRT((3*X-1)^(-2))*EXP(2*X-1)','SQRT((3*X-1)^(-2))',
                 'SQRT((3*X-1)^(-2))/(3*X-1)^3','X^3^2','(X+1)^2^4',
                 'LN((2*X+1)^5)*(3*X-2)','LN((2*X+1)^4)/(2*X+1)^5'):
        yield expr

if __name__=='__main__':
    count=samples=coeffs=extra=0
    for expr in additional():
        answer=primitive(expr)
        assert answer.endswith('+C'),(expr,answer)
        samples+=check(expr,answer)
        count+=1
    print(count,'generated formulas checked at',samples,'points')
    for expr in ('SIN(SIN(X))+X','TAN(LN(X^2+1))','EXP(1/X)*LN(X)','X^2*SIN(3/X^2)',
                 'COS(EXP(X^2))','EXP(SIN(X))*SIN(X)','TAN(1/X)','2^(3^X)','COS(LN(X^2+1))',
                 'TAN(X^2)','SIN(X^3+X)','EXP(X)*TAN(X^2)','EXP(SIN(X))','COS(X)*SIN(X^2)'):
        coeffs+=series(expr,primitive(expr))
        extra+=1
    for depth in (2,3,5,8):
        for parts in itertools.product(('SIN','COS'),repeat=depth):
            expr='('.join(parts)+'(X'+')'*depth
            out=run(expr)
            if parts[0]=='COS':assert 'X=NONE' in out,(expr,out)
            coeffs+=series(expr,''.join(out).split('I=')[-1],order=10)
            extra+=1
    print(extra,'additional series including every 8-layer sin/cos composition,',coeffs,'coefficients verified')
