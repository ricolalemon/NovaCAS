"""Compiler for the small expression programs executed by the calculator.

Only a subset of Python syntax is used. All values are unsigned bytes,
including DAG handles. Each function has a checked activation record.
No Python code from the expression programs is evaluated by the build.
"""
from pathlib import Path
from collections import Counter,defaultdict
from bisect import bisect_left
import ast,struct,operator as op
SRC=Path(__file__).resolve().parents[1]/'src/cas'
# 64..95 index a constant pool in the space above the 32-byte archive scratch area.
# Replaces two-byte immediates (including NIL and operator tokens).
POOL=bytes.fromhex('ff2a2b5e20292c3a8128272e2425419b222f932d46882621808f9a64497b6a23')
assert len(set(POOL))==len(POOL)==32
FAST_COUNT=59
FAR_BASE=160+FAST_COUNT
COMMON=0xaf68
END=0xba00
# Stable calculator tokens. The ASCII operators + * ^ and the literal
# characters never appear as named functions.
NAMES=("SIN COS TAN ASIN ACOS ATAN LN EXP SQRT ABS SIGN SINH COSH TANH "
       "ASINH ACOSH ATANH ERF ERFI EI SI CI FRESNELS FRESNELC W WM LI2 PSI GAMMA CL2 "
       "F G H").split()
COMMANDS=("SIMP INT DER AT DOM WITH TEXP TCOL DEF DEL SHOW GT GE LT LE EQ NE "
          "EXPAND FACTOR SOLVE DIFF SUB SUM PROD TAY DET FACT LIM SER SCAN INV").split()
TOKENS={k:i+9 for i,k in enumerate(NAMES)}
TOKENS.update({k:i+128 for i,k in enumerate(COMMANDS)})
assert max(TOKENS[k] for k in NAMES)<42
# Comma is a keypad alias for Y, never an internal operator.
TOKENS['KUM']=44
# A decimal point is parsed into a number before building any AST.
TOKENS['EIN']=46
# Every single-byte native operation, in dispatch order. An expression
# always yields one byte, even for mutating native functions.
NATIVE={'lit':0,'get':0,'set':1,'ret':1,'jump':0,'jz':1,'jnz':1,'drop':1,
        'inc':1,'dec':1,'add8':2,'sub8':2,'eq8':2,'ne8':2,'lt8':2,'ge8':2,'le8':2,'gt8':2,
        'and8':2,'or8':2,'xor8':2,'not8':1,'shl':1,'shr':1,
        'kind':1,'left':1,'right':1,'node':3,'small':1,'qadd':2,'qmul':2,'qdiv':2,
        'getm':1,'setm':2,'peek':1,'take':0,'putc':1,'number':1,'text':0,'nl':0,
        'fail':0,'size':0,'trim':1,'here':0,'wipe':0,'column':0,'row':0,
        'bits':1,'at':1,'store':2,'val':1,'slot':1,'inputlen':0,'save':3,'legacy':1,
        'neg8':1,'qneg':1,'source':0,'name':1,'token':0,'jumpIf':0,'square':1,'begin':0,'commit':0}
assert len(NATIVE)<=64
OPS={name:96+i for i,name in enumerate(NATIVE)}
assert OPS['ret']==99
HEADER={v:k for k,v in OPS.items()}
word=lambda n:struct.pack('<H',n)
ops={ast.Add:'add8', ast.Sub:'sub8', ast.Eq:'eq8', ast.NotEq:'ne8', ast.Lt:'lt8',
     ast.GtE:'ge8',ast.LtE:'le8',ast.Gt:'gt8',ast.BitAnd:'and8',ast.BitOr:'or8',ast.BitXor:'xor8'}
def constant(e,env):
    if isinstance(e,ast.Name):return env[e.id]
    if isinstance(e,ast.Constant):
        if type(e.value)==str:return ord(e.value)
        if type(e.value) in (bool,int):return int(e.value)
    if isinstance(e,ast.BinOp):
        return {ast.Add:op.add,ast.Sub:op.sub,ast.BitOr:op.or_,ast.Mult:op.mul,ast.LShift:op.lshift,
                ast.BitAnd:op.and_}[type(e.op)](constant(e.left,env),constant(e.right,env))
    if isinstance(e,ast.UnaryOp) and isinstance(e.op,ast.USub):return -constant(e.operand,env)
    raise ValueError(ast.dump(e))
class Function:
    def __init__(self,file,defn,page,pg,globals_,arities,fast):
        self.file=file;self.name=defn.name;self.page=page;self.code=bytearray()
        self.callees=[];self.jumps=[];self.marks={};self.breaks=[]
        self.arities=arities;self.fasts=fast;self.Globals=globals_;self.pg=pg
        args=[a.arg for a in defn.args.args]
        self.ns={k:i for i,k in enumerate(args)}
        self.nargs=len(args)
        assert not defn.args.defaults and not defn.args.vararg
        for name in ast.walk(defn):
            if isinstance(name,ast.Name) and isinstance(name.ctx,ast.Store) and name.id not in self.ns:
                assert name.id not in globals_,(file,self.name,name.id)
                self.ns[name.id]=len(self.ns)
        assert len(self.ns)<=16,(self.name,self.ns)
        locals_=len(self.ns)-self.nargs
        assert self.nargs<16 and locals_<16
        self.emit(self.nargs+(locals_<<4))
        try:
            self.body(defn.body)
            if not isinstance(defn.body[-1],ast.Return):self.ret(None)
        except Exception as exc:
            raise RuntimeError(f'{file}:{self.line} ({self.name}) {exc}') from exc
    def emit(self,*args):self.code.extend(args)
    def instr(self,k):self.emit(OPS[k])
    def imm(self,k):
        assert -128<=k<256,k
        k=k&255
        if k<32:self.emit(k)
        elif k in POOL:self.emit(64+POOL.index(k))
        else:self.emit(OPS['lit'],k)
    def mark(self,name):self.marks[name]=len(self.code)
    def jump(self,verb,label):
        self.instr(verb);self.jumps.append((len(self.code),label));self.emit(0,0)
    def cond(self,e,want,label):
        if isinstance(e,ast.UnaryOp) and isinstance(e.op,ast.Not):
            return self.cond(e.operand,not want,label)
        if isinstance(e,ast.BoolOp):
            aligned=isinstance(e.op,ast.Or)==want
            end=object()
            for v in e.values[:-1]:
                self.cond(v,want if aligned else not want,label if aligned else end)
            self.cond(e.values[-1],want,label)
            self.mark(end);return
        self.expr(e)
        self.jump('jnz' if want else 'jz',label)
    def idx(self,e):
        assert isinstance(e.value,ast.Name) and e.value.id in ('M','W')
        if e.value.id=='M':
            try:
                k=constant(e.slice,self.Globals)
                assert 0<=k<116,k
                return k
            except (ValueError,KeyError):pass
        return None
    def expr(self,e):
        if isinstance(e,ast.Constant):return self.imm(constant(e,{}))
        if isinstance(e,ast.Name):
            if e.id in self.ns:return self.emit(32+self.ns[e.id])
            return self.imm(self.Globals[e.id])
        if isinstance(e,ast.Subscript):
            k=self.idx(e)
            if k is not None:return self.emit(OPS['get'],k)
            self.expr(e.slice);return self.instr('getm' if e.value.id=='M' else 'at')
        if isinstance(e,ast.UnaryOp):
            self.expr(e.operand)
            return self.instr({ast.Not:'not8',ast.USub:'neg8'}[type(e.op)])
        if isinstance(e,(ast.BinOp,ast.Compare)):
            if isinstance(e,ast.Compare):
                assert len(e.ops)==1
                cmd=e.ops[0];rhs=e.comparators[0]
            else:cmd,rhs=e.op,e.right
            self.expr(e.left)
            if isinstance(rhs,ast.Constant) and rhs.value==1:
                if isinstance(cmd,(ast.LShift,ast.RShift,ast.Add,ast.Sub)):
                    return self.instr({ast.LShift:'shl',ast.RShift:'shr',ast.Add:'inc',ast.Sub:'dec'}[type(cmd)])
            if isinstance(rhs,ast.Constant) and rhs.value==0 and isinstance(cmd,ast.Eq):return self.instr('not8')
            self.expr(rhs);return self.instr(ops[type(cmd)])
        if isinstance(e,(ast.BoolOp,ast.IfExp)):
            alt=object();end=object()
            if isinstance(e,ast.BoolOp):
                self.cond(e,False,alt);self.imm(1);self.jump('jump',end);self.mark(alt);self.imm(0)
            else:
                self.cond(e.test,False,alt);self.expr(e.body);self.jump('jump',end);self.mark(alt);self.expr(e.orelse)
            return self.mark(end)
        if isinstance(e,ast.Call):
            assert not e.keywords
            k=e.func.id
            if k in ('say','error'):
                assert len(e.args)==1
                v=e.args[0].value.encode('ascii');assert v and 0 not in v and all(32<=b<96 for b in v)
                self.instr('text' if k=='say' else 'fail');self.code+=v+b'\0';return
            for arg in e.args:self.expr(arg)
            if k in OPS:
                assert NATIVE[k]==len(e.args),(k,len(e.args))
                return self.instr(k)
            assert self.arities[k]==len(e.args),(k,len(e.args))
            if k in self.fasts:self.emit(160+self.fasts[k])
            else:
                self.emit(FAR_BASE+self.pg[k]);self.callees.append((len(self.code),k));self.emit(0,0)
            return
        raise ValueError(ast.dump(e))
    def ret(self,e):
        if e is None:self.imm(0)
        else:self.expr(e)
        self.instr('ret')
    def body(self,nodes):
        for e in nodes:
            self.line=e.lineno
            if isinstance(e,ast.If):
                alt=object();end=object();self.cond(e.test,False,alt)
                self.body(e.body)
                if e.orelse and not isinstance(e.body[-1],(ast.Return,ast.Break,ast.Continue)):
                    self.jump('jump',end)
                self.mark(alt);self.body(e.orelse);self.mark(end)
            elif isinstance(e,ast.While):
                start=object();end=object()
                assert not e.orelse
                self.breaks.append((start,end))
                self.mark(start);self.cond(e.test,False,end)
                self.body(e.body);self.jump('jump',start);self.mark(end)
                self.breaks.pop()
            elif isinstance(e,ast.Break):self.jump('jump',self.breaks[-1][1])
            elif isinstance(e,ast.Continue):self.jump('jump',self.breaks[-1][0])
            elif isinstance(e,ast.Assign):
                assert len(e.targets)==1
                n=e.targets[0]
                if isinstance(n,ast.Subscript):
                    k=self.idx(n)
                    if k is None:
                        self.expr(n.slice);self.expr(e.value)
                        self.instr('setm' if n.value.id=='M' else 'store');self.instr('drop')
                    else:
                        self.expr(e.value);self.emit(OPS['set'],k)
                else:
                    self.expr(e.value);self.emit(48+self.ns[n.id])
            elif isinstance(e,ast.Return):self.ret(e.value)
            elif isinstance(e,ast.Pass):continue
            elif isinstance(e,ast.Expr):
                self.expr(e.value)
                if not isinstance(e.value,ast.Call) or e.value.func.id!='error':self.instr('drop')
            else:raise TypeError(ast.dump(e))
    def compact(self):
        # An operand is either a signed byte from the end of the
        # instruction or a zero escape and an absolute address. Relax
        # crossed branches to a fixed point before linking functions.
        old=self.code
        jumps=self.jumps
        long=set()
        while True:
            offsets=[0]
            for i,_ in jumps:
                offsets.append(offsets[-1]+(1 if i in long else -1))
            entries=[i for i,_ in jumps]
            def addr(i):return i+offsets[bisect_left(entries,i)]
            rel={i:addr(self.marks[t])-addr(i)-1 for i,t in jumps}
            wide={i for i,d in rel.items() if not -128<=d<=127 or not d}
            if not wide-long:break
            long.update(wide)
        self.callees=[(addr(i),k) for i,k in self.callees]
        self.marks={k:addr(i) for k,i in self.marks.items()}
        self.jumps=[]
        self.branches=[]
        code=bytearray()
        pos=0
        for i,tag in jumps:
            code+=old[pos:i]
            assert addr(i)==len(code)
            if i in long:
                self.jumps.append((len(code)+1,tag))
                code+=bytes(3)
            else:
                self.branches.append((len(code),tag))
                code.append(rel[i]&255)
            pos=i+2
        code+=old[pos:]
        assert len(code)==addr(len(old))
        self.code=code
    def link(self,locations):
        for i,tag in self.jumps:self.code[i:i+2]=word(locations[self.name]+self.marks[tag])
        for i,callee in self.callees:self.code[i:i+2]=word(locations[callee])
        for i,t in self.branches:
            assert self.code[i] and i+1+struct.unpack_from('b',self.code,i)[0]==self.marks[t]
class Compiler:
    def __init__(self):
        self.env={'K'+k:v for k,v in TOKENS.items()};self.src={};self.pg={};self.pages=defaultdict(list);self.names={}
        frequency=Counter()
        for file in sorted(SRC.glob('*.cas')):
            page=int(file.stem.split('_')[0])
            tree=ast.parse(file.read_text(),filename=str(file))
            for stmt in tree.body:
                if isinstance(stmt,ast.Assign):
                    k=stmt.targets[0].id;assert k not in self.env,k
                    self.env[k]=constant(stmt.value,self.env)
                elif isinstance(stmt,ast.FunctionDef):
                    k=stmt.name
                    assert k not in OPS and k not in self.pg,k
                    self.src[k]=(file,stmt);self.pg[k]=page;self.pages[page].append(k)
                    frequency.update(node.func.id for node in ast.walk(stmt) if isinstance(node,ast.Call))
                else:raise TypeError(stmt)
        # Keep related source together while laying out executable banks
        # according to cross-calls. An ever-resident utility can serve all
        # callers without evicting the current page. Check every assignment.
        self.pg.clear()
        self.pages.clear()
        for line in (SRC.parent/'banks.txt').read_text().splitlines():
            row=line.partition('#')[0].split()
            if not row:continue
            page=int(row[0])
            assert 0<=page<256-FAR_BASE and page not in self.pages and len(row)>1
            for name in row[1:]:
                assert name in self.src and name not in self.pg,name
                self.pg[name]=page
                self.pages[page].append(name)
        assert set(self.pg)==set(self.src),set(self.src)-set(self.pg)
        assert max(self.pg.values())<256-FAR_BASE
        arities={k:len(v.args.args) for k,(file,v) in self.src.items()}
        self.fast={k:i for i,k in enumerate([k for k,n in frequency.most_common() if k in self.pg and n>=2][:FAST_COUNT])}
        self.func={k:Function(f,v,self.pg[k],self.pg,self.env,arities,self.fast) for k,(f,v) in self.src.items()}
        for f in self.func.values():f.compact()
        p=COMMON+3*len(self.fast)
        self.pos={}
        for k in self.pages[0]:
            self.pos[k]=p;p+=len(self.func[k].code)
        self.split=p
        for page in sorted(self.pages):
            if not page:continue
            p=self.split+1
            for k in self.pages[page]:
                self.pos[k]=p;p+=len(self.func[k].code)
        for f in self.func.values():f.link(self.pos)
        self.bins={page:((b''.join(word(self.pos[k])+bytes([self.pg[k]]) for k in self.fast) if page==0 else b'\xc9')+
                         b''.join(self.func[k].code for k in ks)) for page,ks in self.pages.items()}
    def report(self):
        print('Fixed',len(self.bins[0]),'bytes  Page capacity',END-self.split)
        for i,b in sorted(self.bins.items()):
            print(i,len(b),', '.join(f'{k} {len(self.func[k].code)}' for k in self.pages[i]))
    def generate(self,B):
        if any(len(v)+5>=END-self.split for i,v in self.bins.items() if i):
            self.report()
            raise ValueError('CAS page full')
        (B/'pool.inc').write_text('    .db '+','.join(map(str,POOL))+'\n')
        (B/'caslib.bin').write_bytes(self.bins[0])
        (B/"caslib.inc").write_text("".join("    .db "+",".join(map(str,self.bins[0][i:i+24]))+"\n" for i in range(0,len(self.bins[0]),24)))
        (B/'casnames.inc').write_text(''.join(f'    .db {v},"{k}(",0\n' for k,v in TOKENS.items())+'    .db 0\n')
        (B/'casop.inc').write_text(''.join('    .dw vm_'+k+'\n' for k in OPS))
        values=dict(vmFarBase=FAR_BASE,vmLib=COMMON,vmWin=self.split,vmLimit=END,vmSlots=len(self.fast),
                    vmMain=self.pos['main'],vmFirst=self.pg['main'],vmPages=max(self.pages))
        values.update({'nv_'+k:v for k,v in self.env.items()})
        (B/'casdef.inc').write_text(''.join(f'{k} = {v}\n' for k,v in values.items()))
        assert sorted(self.bins)==list(range(max(self.bins)+1))
        return {f'cas{i}':b for i,b in self.bins.items() if i}
if __name__=='__main__':
    x=Compiler()
    x.report()
    x.generate(Path('build'))
