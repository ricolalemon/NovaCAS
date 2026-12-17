"""Compare mathematical functions on the rounded 48-bit inputs to mpmath."""
from fpcore import *
import mpmath as mp
mp.mp.dps=55
rng=random.Random(163928)
def checked(name,q):
    setreg('FPA',exact_bits(q))
    m.sp=0xff00
    m.pc=F['PROTECT']
    m.hl=F['FM'+name]
    m.ix=F['FPSTACK']
    m.memory[m.sp:m.sp+2]=END.to_bytes(2,'little')
    m.memory[L['OUTPTR']:L['OUTPTR']+2]=L['ENDOUT'].to_bytes(2,'little')
    for _ in range(250):
        m.run()
        if m.pc==END:break
    assert m.pc==END and m.sp==0xff02 and m.iy==0x89f0,(name,q,hex(m.pc),hex(m.sp))
    if m.f&1:return None
    assert m.ix==F['FPSTACK']
    return unpack(readreg())
def mpq(q):return mp.mpf(q.numerator)/q.denominator
def sweep(name,values,fn,tolerance=mp.mpf('1e-12')):
    worst=mp.mpf(0)
    for i,v in enumerate(values):
        x=unpack(exact_bits(Q(v)))
        target=fn(mpq(x))
        got=checked(name,x)
        assert got is not None,(name,x,target)
        err=abs(mpq(got)-target)/max(1,abs(target))
        assert err<tolerance,(name,x,mpq(got),target,err)
        worst=max(err,worst)
    print(name,i+1,'largest scaled error',mp.nstr(worst,4))
if __name__=='__main__':
    vals=lambda a,b:[rng.uniform(a,b) for i in range(350)]
    pos=[Q(rng.randint(1,1000),1024)*Q(2)**rng.randint(-112,119) for _ in range(370)]
    for f in ('sqrt','log'):
        sweep(f.upper(),pos+[1,2,Q(1)-Q(1,2**48),Q(1)+Q(1,2**47)],getattr(mp,f))
    for f in ('sin','cos','tan'):
        sweep(f.upper(),vals(-49000,49000)+[.1,-.1,0,1,-1,2,3,8],getattr(mp,f))
    sweep('EXP',vals(-86,87.9)+[0,1,-1,2,-2,25],mp.exp)
    sweep('ATAN',pos+[-x for x in pos]+[0,1,-1],mp.atan)
    for f in ('asin','acos'):
        sweep(f.upper(),vals(-1,1)+[-1,0,1,Q(1)-Q(1,2**48),Q(-1)+Q(1,2**48)],getattr(mp,f))
    # Large and small reductions near a multiple of pi/2.
    for f in ('sin','cos'):
        sweep(f.upper(),[i*math.pi/2+d*2.**-k for i in (-9,-1,1,2,7,40) for d in (-1,1) for k in range(25,52)],getattr(mp,f))
    for f in ('sinh','cosh','tanh','asinh'):
        sweep(f.upper(),vals(-85,85)+vals(-.5,.5)+[0,-1,1,1e-32,-1e-31],getattr(mp,f))
    sweep('ASINH',pos+[-v for v in pos],mp.asinh)
    sweep('ACOSH',vals(1,500)+[x+1 for x in pos]+[1,2],mp.acosh)
    sweep('ATANH',vals(-.999,.999)+[Q(-1)+Q(1,2**48),Q(1)-Q(1,2**48),0],mp.atanh)
    sweep('LAMBERT',vals(-.3678,.5)+vals(.5,1000)+pos+[0,1,-.01],mp.lambertw)
    for name,x in [('LAMBERT',-0.368),('ATANH',1),('ATANH',-1),('ACOSH',.9999)]:
        assert checked(name,Q(x)) is None,(name,x)
    for name,x in [('SQRT',-1),('LOG',-1),('LOG',0),('ASIN',2),('ACOS',-2),
                   ('TAN',math.pi/2),('TAN',-math.pi/2),('SIN',53000),('EXP',91),('EXP',-95)]:
        assert checked(name,Q(x)) is None,(name,x)
    print('14 invalid and out-of-range inputs returned diagnostics')
