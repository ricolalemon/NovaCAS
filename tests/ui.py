"""Model the TI-OS keypad/LCD boundary, without TI ROM or real user data."""
from machine import os_call,L,new,END,word,extract,CODE
KEYS={'home':132,'end':65,'entry':57,'catalog':5,'asin':6,'acos':7,'atan':8,'ans':41,'pi':16,'inf':24,'!':42,':':31,'apps':39,'stat':32,'Y':37,'A':23,'.':25,'window':52,'zoom':51,'left':2,'right':3,'up':4,'down':1,'enter':9,'del':56,'clear':15,'mode':55,'demo':53,'graph':49,'trace':50,
      'sin':38,'cos':30,'tan':22,'sqrt':47,'exp':44,'ln':43,'inv':46,'sq':45,
      **dict(zip('0123456789X+-*/^()', [33,34,26,18,35,27,19,36,28,20,40,10,11,12,13,14,29,21]))}
COOKED={}
for i in range(L['KEYSCOUNT']):
    p=L['COOKED']-0x9d95+2*i
    from machine import CODE
    COOKED[CODE[p+1]]=CODE[p]
COOKED.update({40:0xb4,47:0x32,44:0xc1,55:0x45})
class Calc:
    def __init__(self,allocation=len(CODE)+2,apd=4):
        self.m=m=new(None)
        m.memory[m.iy+8]=apd
        self.power_calls=0
        m.memory[0x89ec:0x89ee]=allocation.to_bytes(2,"little")
        m.set_breakpoint(0x28)
        m.set_breakpoint(L['WAITKEY'])
        self.key=0
        self.watch=None
        self.done=False
        self.resume()
    def resume(self):
        m=self.m
        for _ in range(10000):
            m.run()
            if self.watch:self.watch(m)
            if os_call(m):
                # A math bank can alias WAITKEY. Restore its breakpoint
                # on reload too, including keys that require no redraw.
                if 'WAITSCRATCH' in L and L['WAITSCRATCH']<=m.pc<L['WAITSCRATCH']+L['WAITBYTES']:
                    m.set_breakpoint(L['WAITKEY'])
                else:
                    m.clear_breakpoint(L['WAITKEY'])
                continue
            if m.pc==END:
                assert m.sp==0xff02 and m.iy==0x89f0
                self.done=True
                return
            if m.pc==L['WAITKEY'] and m.sp==0xfefc:
                assert m.sp==0xfefc and m.iy==0x89f0
                return
            if m.pc==0x28:
                ret=word(m.memory[m.sp:m.sp+2])
                call=word(m.memory[ret:ret+2])
                assert call in [0x4570,0x486a,0x4972,0x4018,0x4540,0x4558,0x456d,0x4c84],hex(call)
                m.sp+=2
                m.pc=ret+2
                m.af=m.hl=m.de=m.bc=m.ix=0xbadc
                if call==0x4c84:
                    self.power_calls+=1
                    m.memory[m.iy+8]&=251
                if call==0x486a:
                    m.set_breakpoint(L['WAITKEY'])
                    self.display=bytes(m.memory[0x9340:0x9640])
                if call==0x4018:
                    m.a=m.memory[0x843f]
                    m.memory[0x843f]=self.key=0
                if call==0x4972:
                    m.a=COOKED[self.key]
                    self.key=0
        raise RuntimeError('timeout at '+hex(m.pc))
    def press(self,k,raw=False):
        assert not self.done
        self.key=KEYS[k] if isinstance(k,str) else k
        if raw and self.m.memory[L['EDITCACHE']]:
            self.m.memory[0x843f]=self.key
            self.m.pc+=1
        else:
            self.m.pc=L['OSWAIT'] # idle key (TI-OS HALT/interrupt abstracted)
        self.resume()
        return self
    def type(self,s):
        for k in s: self.press(k)
        return self
    @property
    def expr(self):
        return bytes(self.m.memory[L['INPUT']:L['INPUT']+70]).split(b'\0')[0].decode()
    def show(self,path,scale=5):
        from PIL import Image
        image=Image.new('RGB',(96*scale,64*scale))
        for y in range(64):
            for x in range(96):
                color='#152f36' if self.display[y*12+x//8]&(128>>(x%8)) else '#c5d7b0'
                image.paste(color,box=(x*scale,y*scale,(x+1)*scale,(y+1)*scale))
        image.save(path)
if __name__=='__main__':
    c=Calc()
    print(c.expr)
    c.show('build/input.png')
    c.press('enter').show('build/demo.png')
    print(extract(c.m))
    c.type('X^2-X-1').press('enter').show('build/golden.png')
    print(c.expr,extract(c.m))
    c.press('demo').press('enter').show('build/fraction.png')
    print(c.expr,extract(c.m))
    c.press('mode')
    assert c.done
