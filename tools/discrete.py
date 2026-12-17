"""Construct the inverse of P(x) -> P(x)-P(x-1), with P(0)=0."""
from fractions import Fraction
from math import comb
def basis(n):
    rhs=[Fraction(0)]*n+[Fraction(1)]
    out=[]
    for k in range(n,-1,-1):
        coeff=rhs[k]/(k+1)
        if not coeff:continue
        out.append((k+1,coeff))
        for j in range(k+1):
            rhs[j]-=coeff*comb(k+1,j)*(-1)**(k-j)
    assert not any(rhs)
    for v in range(-20,21):
        assert sum(c*(v**i-(v-1)**i) for i,c in out)==v**n
    return out
def asm():
    rows=[]
    for n in range(128):
        seq=basis(n)
        if any(abs(c.numerator)>32767 or c.denominator>32767 for _,c in seq):break
        rows.append(seq)
    a=[f'sqOrders = {len(rows)}','sqByOrder: .dw '+','.join(f'sqDelta{i}' for i in range(len(rows)))]
    for i,row in enumerate(rows):
        a.append(f'sqDelta{i}:')
        for exp,c in row:
            a.extend((f'    .db {exp}',f'    .dw {c.numerator%65536},{c.denominator}'))
        a.append('    .db 0')
    return '\n'.join(a)+'\n'
