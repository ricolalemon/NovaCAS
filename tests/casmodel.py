"""Development-only executable specification of the primitives of the 9.x VM.

Runs the same trusted source text as tools/casl.py with Python's checked
fractions. It never evaluates input expressions as Python. This module is
never imported by the loader, builder, calculator or web emulator.
"""
import ast,sys,re,functools,typing
from pathlib import Path
from fractions import Fraction
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from casl import Compiler,TOKENS,SRC
from collections import Counter
class ModelError(Exception): pass
def fail(msg):
    raise ModelError(msg)
class Bytes(ast.NodeTransformer):
    def visit_Constant(self,node):
        if isinstance(node.value,str) and len(node.value)==1:return ast.Constant(ord(node.value))
        return node
    def visit_Call(self,node):
        if node.func.id in ('say','error'):return node
        return self.generic_visit(node)
    def byte(self,node):
        return ast.BinOp(self.generic_visit(node),ast.BitAnd(),ast.Constant(255))
    visit_BinOp=byte
    def visit_UnaryOp(self,node):
        return self.byte(node) if isinstance(node.op,ast.USub) else self.generic_visit(node)
class Model:
    def __init__(self):
        self.c=Compiler()
        self.names={v:k for k,v in TOKENS.items()}
        env=self.env=self.c.env.copy()
        self.input=['']*4
        env.update({k:getattr(self,k) for k in ('node','save','say','nl','wipe','square','token','here','take','peek')})
        env.update(begin=lambda:1,commit=lambda:0,error=fail,putc=lambda c:self.say(chr(c)),name=lambda n:self.say(self.names[n]+'('),
            number=lambda n:self.say(str(self.q(n))), small=self.int_, slot=lambda i:len(self.input[i]),
            inputlen=lambda:len(self.input[0]),source=lambda:self.M[env['M_SOURCE']],
            kind=lambda i:self.nodes[i][0],left=lambda i:self.nodes[i][1],right=lambda i:self.nodes[i][2],
            bits=lambda i:self.masks[i],val=lambda i:self.nodes[i][2] if self.nodes[i][:2]==(0,0) else 255,
            size=lambda:len(self.nodes),trim=self.trim,qadd=lambda a,b:self.frac(self.q(a)+self.q(b)),
            qmul=lambda a,b:self.frac(self.q(a)*self.q(b)),qdiv=lambda a,b:self.frac(self.q(a)/self.q(b)),
            qneg=lambda a:self.frac(-self.q(a)),column=lambda:len(self.line),row=lambda:len(self.out))
        for k,(src,stmt) in self.c.src.items():
            t=ast.Module(body=[stmt],type_ignores=[])
            t=ast.fix_missing_locations(Bytes().visit(t))
            exec(compile(t,str(src),'exec'),env)
            env[k]=self.wrap(k,env[k])
    def wrap(self,k,f):
        page=self.c.pg[k]
        frame=len(self.c.func[k].ns)+5
        def invoke(*args):
            before=self.page
            caller=self.herepg
            self.herepg=page
            if page and self.page!=page:self.swaps[page]+=1;self.page=page
            self.calls[k]+=1
            self.sp+=frame
            self.high=max(self.high,self.sp)
            v=f(*args)
            self.sp-=frame
            if caller and before!=self.page:self.swaps[caller]+=1;self.page=caller
            self.herepg=caller
            return v or 0
        return invoke
    def wipe(self):
        self.out=[];self.line=''
        self.env['W'][:]=[32]*256
    def say(self,t):
        for x in t:
            if len(self.line)==24:self.nl()
            self.line+=x
    def nl(self):
        self.out.append(self.line.rstrip())
        self.line=''
    def save(self,index,start,n):
        self.input[index]=self.input[0][start:start+n]
        return 1
    def peek(self,i):
        s=self.input[self.env['source']()]
        return ord(s[i]) if i<len(s) else 0
    def here(self):
        return self.peek(self.M[self.env['M_POS']])
    def take(self):
        c=self.here()
        self.M[self.env['M_POS']]+=1
        return c
    def token(self):
        s=self.input[self.env['source']()]
        p=self.env['M_POS']
        for k,v in TOKENS.items():
            if s.startswith(k+'(',self.M[p]):
                self.M[p]+=len(k)+1
                return v
        return 0
    def node(self,k,a,b):
        assert all(0<=v<=255 for v in (k,a,b))
        t=(k,a,b)
        if t not in self.table:
            self.table[t]=len(self.nodes);self.nodes.append(t)
            self.masks.append(self.masks[a]|self.masks[b] if k>=4 else b if k==2 else 0)
        return self.table[t]
    def trim(self,i):
        for t in self.nodes[i:]:del self.table[t]
        del self.nodes[i:]
        del self.masks[i:]
        return i
    def int_(self,v):
        if abs(v)>32767:fail('RANGE >32767')
        return self.node(0,v>>8&255,v&255)
    def frac(self,q):
        a=self.int_(q.numerator)
        return a if q.denominator==1 else self.node(1,a,self.int_(q.denominator))
    def q(self,i):
        k,a,b=self.nodes[i]
        if k==0:return Fraction(a*256+b-(65536 if a>=128 else 0))
        if k==1:return self.q(a)/self.q(b)
        raise ValueError((i,k,a,b))
    def square(self,i):
        n=int(self.q(i))
        s=1
        for d in range(2,182):
            while n and n%(d*d)==0:
                n//=d*d;s*=d
        return self.int_(s)
    def run(self,s,detail=False):
        self.input[0]=s
        self.nodes=[];self.masks=[];self.table={}
        self.M=self.env['M']=[0]*116;self.env['W']=[32]*256
        self.wipe()
        self.calls=Counter();self.swaps=Counter()
        self.herepg=self.page=self.sp=self.high=0
        for i in range(4):self.int_(i)
        for i,c in enumerate('XYABTZUN'):self.node(2,ord(c),1<<i)
        self.node(3,0,0);self.int_(-1);self.node(1,1,2)
        try:self.env['main']()
        except ModelError as e:self.out=[str(e)]
        except ZeroDivisionError:self.out=['UNDEFINED']
        if detail:print('page loads',dict(self.swaps),'calls',self.calls.most_common()[:12])
        return self.out
if __name__=='__main__':
    m=Model()
    for s in sys.argv[1:]:
        if s=='debug':continue
        print(s,'=>',m.run(s,'debug' in sys.argv),f'[{len(m.nodes)} nodes, {m.high} stack, {sum(m.swaps.values())} loads]')
