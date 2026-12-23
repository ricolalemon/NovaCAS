"""Decode every VM function and check control-flow and stack invariants.
The program will not trust values from a function definition as code.
"""
import sys,struct
from pathlib import Path
from collections import Counter
from machine import ROOT
sys.path.insert(0,str(ROOT/'tools'))
from casl import Compiler,NATIVE,HEADER,COMMON,POOL,FAR_BASE
def verify(c):
    counts=Counter()
    byaddr={(f.page,c.pos[k]):k for k,f in c.func.items()}
    def word(b,i):return struct.unpack_from('<H',b,i)[0]
    def checkcall(b,i):
        op=b[i]
        if op>=FAR_BASE:
            return 3,(op-FAR_BASE,word(b,i+1))
        i=3*(op-160)
        u=c.bins[0]
        return 1,(u[i+2],word(u,i))
    for name,f in c.func.items():
        code=c.bins[f.page]
        start=COMMON if not f.page else c.split
        lo=c.pos[name]-start
        hi=lo+len(f.code)
        b=code[lo:hi]
        assert b==f.code
        assert b[0]&15==f.nargs and (b[0]>>4)+f.nargs==len(f.ns)
        i=1
        graph={}
        while i<len(b):
            at=i
            x=b[i]
            i+=1
            pop=0
            push=1
            edges=[]
            stop=False
            call=False
            op='imm'
            if 32<=x<64:
                assert x&15<len(f.ns)
                if x>=48:pop,push=1,0
            elif 64<=x<96:
                assert POOL[x-64]>=32
                counts['pooled constants']+=1
            elif x>=160:
                n,address=checkcall(b,at)
                target=c.func[byaddr[address]]
                pop=target.nargs
                counts['compact calls' if n==1 else 'extended calls']+=1
                i=at+n
                call=True
            elif x>=96:
                op=HEADER[x]
                pop=NATIVE[op]
                if op in ('lit','get','set'):i+=1
                if op in ('set','drop','ret','jump','jz','jnz','fail'):push=0
                if op in ('text','fail'):
                    i=b.index(0,i)+1
                if op in ('jump','jz','jnz'):
                    if b[i]:
                        target=i+1+struct.unpack_from('b',b,i)[0]
                        i+=1
                        counts['near branches']+=1
                    else:
                        target=word(b,i+1)-c.pos[name]
                        i+=3
                        counts['extended branches']+=1
                    edges.append(target)
                stop=op in ('jump','ret','fail','legacy')
            if not stop:edges.append(i)
            assert i<=len(b),(name,i)
            graph[at]=(op,edges,pop,push,call)
        assert all(v in graph for o,e,_,_,_ in graph.values() for v in e),name
        stack=[(1,0)]
        seen={}
        while stack:
            i,depth=stack.pop()
            if i in seen:
                assert depth==seen[i],(name,i,depth,seen[i])
                continue
            seen[i]=depth
            op,edges,pop,push,call=graph[i]
            assert depth>=pop,(name,i,op,depth,pop)
            nxt=depth-pop+push
            if op=='ret':
                assert depth==1,(name,i,depth)
                counts['return sites']+=1
            elif call and graph[edges[0]][0]=='ret':
                assert nxt==1,(name,i,nxt)
                counts['tail sites']+=1
            stack.extend((p,nxt) for p in edges)
        counts['functions']+=1
    return counts
if __name__=='__main__':
    # The dictionary scratch area is overwritten at every bank change.
    # Verify the real Z80 image against the compiler's constant order.
    import re
    p=ROOT/'build'
    symbols={n:int(v,16) for n,v in re.findall(r'^(\w+) = \$([0-9A-F]+)',(p/'nvcore.lab').read_text(),re.M)}
    assert symbols['VMFARBASE']==FAR_BASE
    addr=symbols['VMPOOL']
    assert addr==symbols['MATHSLOT']+32 and addr+len(POOL)==symbols['VMLIB']==COMMON
    assert addr//256==(COMMON-1)//256
    off=addr-symbols['FULLSLOT']
    assert (p/'nvcore.bin').read_bytes()[off:off+32]==POOL
    c=Compiler()
    for p,b in c.bins.items():
        assert (ROOT/'build'/('cas'+(str(p) if p else 'lib')+'.bin')).read_bytes()==b
    print(dict(verify(c)))
