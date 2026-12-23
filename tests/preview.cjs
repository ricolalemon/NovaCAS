// Pure JS unit test: simulate local key events, compare generated pixels
// against binary frames captured from the TI-84 Plus. No browser used.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('NovaCAS.html','utf8');
const glyphs=[...fs.readFileSync('src/font.inc','utf8').matchAll(/\.dw \$([0-9A-F]{4})/g)].map(r=>parseInt(r[1],16));
const lcdRow=(text)=>{
    const row=Buffer.alloc(60);
    for(let x=0;x<text.length;x++)
        for(let y=0;y<5;y++)row[12*y+(x>>1)]|=((glyphs[text.charCodeAt(x)-32]>>(13-3*y))&7)<<(5-4*(x%2));
    return row;
};
// Verify legacy texts before changing them on in-memory copies. The rest
// of each historical screen, including every equation, remains a strict
// 768-byte comparison. No pixels are taken from the current emulator.
const inverse=text=>lcdRow(text).map(v=>v^255);
function labels8(data,name=''){
    const editor=data.subarray(432,492),footer=data.subarray(696,756);
    if(editor.equals(lcdRow('Y= DEMO   TYPE TO START')))lcdRow('2ND 0 MENU   Y= DEMO').copy(editor);
    if(editor.equals(lcdRow('Y= DEMO   <> MOVE')))lcdRow('2ND 0 MENU    <> MOVE').copy(editor);
    // Reconstruct the active group solely from the historical frame.
    // All these fixtures have an end-of-text caret. Independently use
    // a forward stack (the device scans backwards) for nested pairs.
    if(footer.equals(inverse(' ENTER SCAN    MODE EXIT'))){
        if(editor.equals(lcdRow('2ND 0 MENU    <> MOVE'))&&!/^self70input/.test(name))
            lcdRow('2ND ENTER LAST   <> MOVE').copy(editor);
        const mark=i=>{
            const adr=192+Math.floor(i/24)*84+Math.floor(i%24/2);
            data[adr]|=i%2?14:224;
        };
        const stack=[];
        let closed=null;
        for(let i=0;i<70;i++){
            const offset=132+Math.floor(i/24)*84+Math.floor(i%24/2),shift=i%2?0:4;
            const samples=Array.from({length:6},(_,j)=>(data[offset+12*j]>>shift)&15);
            if(samples.every(n=>n===15)){
                if(closed!=null){mark(closed);mark(i-1)}
                else if(stack.length)mark(stack.at(-1));
                break;
            }
            closed=null;
            const matches=c=>samples.slice(0,5).every((n,j)=>n===(lcdRow(c)[12*j]>>4));
            if(matches('('))stack.push(i);
            if(matches(')'))closed=stack.pop();
        }
    }
    if(footer.equals(inverse(' ENTER EDIT  MODE EXIT')))inverse('2ND (-) COPY  ENTER EDIT').copy(footer);
    if(footer.equals(inverse(' UP/DN MORE  ENTER EDIT'))){
        const [,example,index]=name.match(/^([a-z]+[0-9]+)(?:down([0-9]+))?$/);
        const total={chain70:22,local70:14,fact30:16,power40:27,cubic40:13}[example];
        const start=Number(index||0)+1;
        assert(start+7<=total,name);
        const nn=n=>String(n).padStart(2,'0');
        inverse(' UP/DN  <> PAGE '+nn(start)+'-'+nn(start+7)+'/'+nn(total)).copy(footer);
    }
    return require('./legacy9.cjs')(data);
}
// On copies of the old frames, update only the version and 3x5 N glyph.
// Each 4-bit cell includes a spacer. Title/footer use inverse video.
const fromV4=(data,name)=>{
    const offset=[16,28,40,52,64];
    assert.deepEqual(offset.map(i=>data[i]),[95,95,31,223,223]);
    offset.forEach((i,k)=>data[i]=[31,95,31,95,31][k]);
    for(const y of [1,9,11,13,15,18,21,25,27,33,36,37,39,45,49,51,58]){
        const mask=y===1||y===58?15:0;
        for(let j=0;j<24;j++){
            const i=12*y+(j>>1), shift=j%2?0:4;
            if([10,14,10,10,10].every((v,k)=>((data[i+12*k]>>shift)&15)===(v^mask))){
                data[i]^=6<<shift;data[i+12]^=4<<shift;
            }
        }
    }
    return labels8(data,name);
};
const v4=(data,name)=>{
    assert.equal(data[16],31);assert.equal(data[28],223);assert.equal(data[64],31);
    data[16]=95;data[28]=95;data[64]=223;return fromV4(data,name);
};
const legacy=file=>{
    const data=fs.readFileSync(file);
    assert.equal(data[52],127);
    data[52]=223;
    return v4(data,file);
};
const elements={}, pixels=Buffer.alloc(768);
let context={
  fillRect(x,y,w,h) {
    if (w===480) {pixels.fill(0);return;}
    const i=x/5;
    pixels[12*(y/5)+(i>>3)]|=128>>(i&7);
  }
};
function stub() {
    return {dataset:{},children:[],on:{},value:'',textContent:'',getContext(){return context},replaceChildren(){this.children=[]},
        append(...children){this.children.push(...children)},addEventListener(k,f){this.on[k]=f},blur(){},select(){}};
}
const document={...stub(),getElementById(id){return elements[id]??=stub()},createElement:stub,querySelectorAll(){return []}};
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],{document,atob,console},{timeout:5000});
const press=key=>elements.keys.children.find(b=>b.dataset.key===key).on.click();
const calc=expr=>{elements.formula.value=expr;elements.edit.on.submit({preventDefault(){}});assert.equal(elements.warn.textContent,'')};
const values=()=>elements.results.children.map(d=>d.children[1].textContent);
assert.deepEqual(pixels,legacy('hardware/analysis.bin'));
console.log('First frame:',values());
press('mode');press('enter');
assert.deepEqual(pixels,legacy('hardware/input.bin'));
calc('SIN(2x+1)');
assert.deepEqual(values(),['SIN(2X+1)','(K·π-1)/2','2COS(2X+1)','-COS(2X+1)/2+C']);
calc('x^3-2');assert.equal(values()[1],'(2)^(1/3)·EXP(2K·π·i/3)');
calc('x*EXP(x)');assert.deepEqual(values(),['X·EXP(X)','0','EXP(X)+X·EXP(X)','(X-1)·EXP(X)+C']);
assert.deepEqual(pixels,legacy('hardware/parts.bin'));
calc('SIN(x²)');assert.equal(values()[3],'SQRT(π/2)·FRESNELS(X/SQRT(π/2))+C');
assert.match(elements.note.textContent,/Fresnel/);
calc('(X^2-1)/(X-1)');assert.equal(values()[0],'X+1  X≠1');
assert.deepEqual(pixels,legacy('hardware/quotient.bin'));
calc('(X-1)(X+2)');press('del');assert.equal(elements.formula.value,'(X-1)(X+2');
assert.deepEqual(pixels,legacy('hardware/del-result.bin'));
press('del');assert.equal(elements.formula.value,'(X-1)(X+');
assert.deepEqual(pixels,legacy('hardware/del-editor.bin'));
calc('x^2-x-1');assert.equal(values()[1],'(1±√5)/2');
press('right');assert.equal(values()[3],'X-2');
press('deep');assert.equal(values()[2],'2');
press('mode');assert.equal(elements.subtitle.textContent,'Exited');
press('enter');assert.equal(elements.formula.value,'(X-1)(X+2)');
calc('(X+1)^7');assert.equal(values()[1],'-1,-1,-1,-1,-1,-1,-1');
console.log('Preview results and six older frames verified after the version, menu and caption changes.');
for (const [expr,button,name] of [['1/(X^2+1)',null,'atan25'],['SIN(X)/X','stat','sinc25'],['AX+Y',null,'param25'],['X^4-5X^2+6',null,'roots25'],['X^4-5X^2+6','deep','deep25'],['X^2+Y^2-1',null,'curve25']]) {
    calc(expr);
    if(button)press(button);
    assert.equal(elements.warn.textContent,'');
    assert.deepEqual(pixels,legacy('hardware/'+name+'.bin'),name);
    if(name==='sinc25')assert.equal(values()[1],'1');
    if(name==='param25')assert.deepEqual(values(),['A·X+Y','(-Y)/A A≠0','A','1','X','-A','A·X^2/2+Y·X+C']);
    if(name==='atan25')assert.equal(values()[3],'ATAN(X)+C');
}
calc('(X^2-1)/(X-1)');press('stat');press('right');assert.equal(values()[1],'2');
calc('1/(X^2+1)^2');assert.equal(values()[3],'X/(2·(X^2+1))+ATAN(X)/2+C');
console.log('Six additional legacy frames, removable singularity and repeated-pole integral verified.');

calc('100!');assert.equal(values()[0],Array.from({length:100},(_,i)=>BigInt(i+1)).reduce((a,b)=>a*b,1n).toString());
calc('450!');assert.match(values()[0],/1,000/);
calc('AX+Y-1:X+AY-2');assert.deepEqual(values(),['A^2-1','DET≠0','(A-2)/(A^2-1)','(2·A-1)/(A^2-1)']);
calc('A:1:1:A');assert.deepEqual(values(),['A^2-1','2·A','DET≠0','A/(A^2-1),(-1)/(A^2-1)','(-1)/(A^2-1),A/(A^2-1)']);
calc('1:2:3:0:1:4:5:6:0');assert.deepEqual(values(),['1','2','-24,18,5','20,-15,-4','-5,4,1','≈-5.23,≈-0.03,≈7.25']);
calc(':1:2:1:X^2');assert.deepEqual(values(),["Y''+2Y'+Y=X^2",'(C1+C2·X)·EXP(-X)','X^2-4X+6','H+P']);
calc(':1:1:1:1/(X+1)');assert.match(values()[0],/Check/);
calc('1/(X-1)+1/(X+1)');assert.equal(values()[1],'0');
calc('SIN(X)^2+COS(X)^2');assert.equal(values()[0],'1');
calc('30000X^2');assert.equal(values()[2],'60000X');
console.log('Browser archive, long integers, symbolic inverse, system, ODE and trig checks passed.');
const checkFrame=name=>assert.deepEqual(pixels,v4(fs.readFileSync('hardware/'+name+'.bin'),name),name);
press('mode');press('enter');checkFrame('start30');
for(const name of ['big30','trig30','parts30','system30','matrix30','ode30','odefirst30','rat30']){
    press('demo');checkFrame(name+'input');
    press('enter');if(name==='parts30')assert.equal(values()[1],'0');else checkFrame(name);
}
console.log('16 NovaCAS 3.0 device frames match with updated version, font and captions. The new solver also finds X=0.');
calc('100!');checkFrame('fact30');
calc(':1:2:1:X^2');checkFrame('ti30');
console.log('Two custom keyboard examples also match the calculator screen.');
const current=name=>{
    const prior=fromV4(fs.readFileSync('hardware/'+name+'.bin'),name);
    const revised={
        repeat40:['H=((-4)+(-1)*X)*EXP(-X)','H=(-4-X)*EXP(-X)'],
        ivp40:['H=(29/100+19/5*X)','H=29/100+19/5*X']
    }[name];
    if(revised){
        const body=prior.subarray(25*12,30*12);
        assert.deepEqual(body,lcdRow(revised[0]));
        lcdRow(revised[1]).copy(body);
    }
    assert.deepEqual(pixels,prior,name);
};
press('mode');press('enter');current('start40');press('enter');current('reboot40calc');
for(const name of ['power40','repeat40','ivp40','conic40','ln40','eigen40','integral40','cubic40','bound40','sep40','matrix40']){
    if(name==='power40'){for(let j=0;j<9;j++)press('demo');}else press('demo');
    current(name+'input');press('enter');if(name!=='ln40')current(name);else assert.equal(values()[1],'1');assert.equal(elements.warn.textContent,'');
    const v=values();
    if(name==='power40')assert.deepEqual(v,[(2n**2048n).toString(),'None','0','Y·X+C']);
    if(name==='ivp40')assert.equal(v.at(-1),'-49X^2/10+19X/5+29/100');
    if(name==='conic40')assert.deepEqual(v,['2X^2-6X+4','1,2','-X+3']);
    if(name==='ln40')assert.equal(v[3],'LN(X)^2/2+C');
    if(name==='bound40')assert.deepEqual(v,['X^4/4+X^2','0,2','8']);
    if(name==='cubic40')assert.match(v[3],/J0=31\/108 V=-1\/2 U=0/);
    if(name==='matrix40')assert.deepEqual(v,['1','4','4','1,-1,1,-1','0,1,-1,1','0,0,1,-1','0,0,0,1']);
    if(name==='sep40')assert.equal(v.at(-1),'Y^(-1)=(1)^(-1)+(-1)·F');
}
console.log('23 NovaCAS 4.0 frames checked with updated version, font, captions and two streamlined IVP terms. LN(X)/X now solves X=1.');
calc('2^3321');assert.equal(values()[0],(2n**3321n).toString());
calc('449!');assert.equal(values()[0],Array.from({length:449},(_,i)=>BigInt(i+1)).reduce((a,b)=>a*b,1n).toString());
calc('X^3+X+1');assert.match(values()[1],/CBRT/);assert.equal(values()[2],'3X^2+1');
calc('X^3-3X+1');assert.match(values()[1],/ACOS/);
calc('1:1:3:2:-1:0');assert.deepEqual(values().slice(-2),['1','2']);
calc('2:1:1:2');assert.equal(values().at(-1),'(1,L-2)');
console.log('Packed digits, cubic solutions, augmented systems and eigenvectors verified.');

// Check each old version digit before applying display-only changes.
function previousFrame(name,version) {
    const b=fs.readFileSync('hardware/'+name+'.bin');
    const index=[16,28,40,52,64];
    assert.deepEqual(index.map(i=>b[i]),[31,127,31,version===5?223:95,31]);
    index.forEach((i,k)=>b[i]=[31,95,31,95,31][k]);
    assert.deepEqual(pixels,labels8(b,name),name);
}
const device5=name=>previousFrame(name,5);
const device6=name=>previousFrame(name,6);
function sinlogDemo(){
    for(let n=0;n<64;n++){
        press('demo');
        if(elements.formula.value==='SIN(LN(X))')return;
    }
    assert.fail('missing demo');
}
const newCases=['sinlog50','coslog50','chain50','scale50','over50','logs50','sqrt50','branch50','tan50','nested50'];
const expressions=fs.readFileSync('src/examples.txt','utf8').trim().split(/\r?\n/).slice(34,44);
press('mode');press('enter');device5('start50');
for(const [i,name] of newCases.entries()){
    if(i===0)sinlogDemo();else press('demo');
    device5(name+'input');
    assert.equal(elements.formula.value,expressions[i]);
    press('enter');
    if(i>=5 && i<=8) device6(name.replace('50','60')); else device5(name);
    assert.equal(elements.warn.textContent,'');
    const v=values();
    if(!i)assert.deepEqual(v,['SIN(LN(X))','EXP(K·π)','1/X·COS(LN(X))','X·(SIN(LN(X))-COS(LN(X)))/2+C']);
    if(i===1)assert.equal(v[1],'(EXP((2·K+1)·π/2/2)-1)/3');
    if(i===2)assert.equal(v[3],'EXP(SIN(X))+C');
    if(i===3)assert.equal(v[1],'0 OR S·SQRT((2·K+1)·π/2-1) S=±1 IF (2·K+1)·π/2-1≥0');
    if(i===4)assert.equal(v[3],'-COS(LN(X))+C');
    assert.match(v[3],/\+C$/);
    if(i===5)assert.equal(v[3],'X·LN(LN(X))-EI(LN(X))-2·X+C');
    if(i===6)assert.equal(v[3],'SQRT(EXP(2·X)-1)-ATAN(SQRT(EXP(2·X)-1))-3·X+C');
    if(i===7)assert.equal(v[3],'SI(EXP(X))-X/2+C');
    if(i===8){assert.equal(v[3],'(2·X+1)·RE(PHI(-EXP(2·i·(LN(2·X+1))),1,(1)/(2·i)))/2+C');assert.match(elements.note.textContent,/poles/);}
    if(i===5)assert.equal(v[1],'EXP(EXP(2))');
    if(i===6)assert.equal(v[1],'LN(10)/2');
    if(i===7)assert.equal(v[1],'LN(K·π+(-1)^K·ASIN(1/2)) IF K·π+(-1)^K·ASIN(1/2)>0');
    if(i===8)assert.equal(v[1],'(EXP(K·π)-1)/2');
    if(i===9){assert.match(v[1],/≤1 OR /);assert.equal(v[3],'SIN(SIN(X))+C');}
}
sinlogDemo();device5('sinlog50input');
for(const [key,frame] of [['right','edit50'],['-','minus50'],['1','one50'],['/','slash50'],['3','three50'],['enter','third50'],['del','del50'],['2','two50'],['enter','half50']]){
    press(key);
    device5(frame);
    if(key==='del')assert.equal(elements.formula.value,'SIN(LN(X))-1/');
}
assert.equal(values()[1],'EXP(K·π+(-1)^K·ASIN(1/2))');
assert.equal(values()[3],'X·(SIN(LN(X))-COS(LN(X)))/2-X/2+C');
sinlogDemo();device5('sinlog50input');press('enter');device5('sinlog50');
console.log('26 retained 5.0 frames match after title and menu update. Backspace and edits verified.');
calc('COS(X)/(1+SIN(X)^2)');assert.equal(values()[3],'ATAN(SIN(X))+C');
calc('SIN(COS(LN(X)))');assert.equal(values()[1],'EXP(2·J·π+S·ACOS(K·π)) S=±1 IF ABS(K·π)≤1');
calc('LN((X+1)/(X-1))');assert.equal(values()[1],'None');
calc('SIN(X)*COS(X)');assert.equal(values()[1],'K·π OR (2·K+1)·π/2');
console.log('NovaCAS 6.0 inverse families, display wrapping, substitution and all ten legacy Y= examples passed.');

// Replay every hardware key from the 6.0 run, including manually typed sin(x^2).
press('mode');press('enter');device6('start60');
for(const [i,old] of newCases.slice(0,9).entries()){
    if(i===0)sinlogDemo();else press('demo');
    const name=old.replace('50','60');
    device6(name+'input');
    if(i>=5){press('enter');device6(name);}
}
for(const [key,name] of [['clear','clear60'],['SIN(','sin60'],['X','sinx60'],['square','sinx260'],[')','sinpow60input'],['enter','sinpow60']]){
    press(key);device6(name);
}
calc('EXP(-X^2)');assert.equal(values()[3],'SQRT(π)·ERF(X)/2+C');
calc('X^2*COS(X^4)');assert.match(values()[3],/HYP1F1/);
calc('EXP(SIN(X))*SIN(X)');assert.match(values()[3],/LOCAL T=X-A/);
console.log('20 NovaCAS 6.0 frames matched after title and menu update, including all four new results and keyboard input.');
calc('X^X');assert.match(values()[3],/SUM\(N=0\.\.∞/);assert.match(elements.note.textContent,/finite K sum/);
calc('TAN(X^2)');assert.match(values()[3],/\nLOCAL T=X-A/);assert.match(values()[3],/\nF0=/);
calc('LN(SIN(X))');assert.equal(values()[3],'-CL2(2·X)/2-X·LN(2)+C');
calc('LN(X^12)/(X+2)');assert.match(values()[3],/LI2/);
calc('INV(X^3+1)+X');assert.match(values()[3],/HYP2F1/);
calc('COS(SIN(COS(SIN(COS(SIN(COS(COS(X))))))))');
assert.equal(values()[1],'None');assert.match(values()[3],/W=CCSCSCSC/);assert.match(values()[3],/U\[8,N\]/);
console.log('7.0 special functions, logarithmic sums, local recurrences and eight-layer composition passed.');

// Replay the full 7.0 hardware session, including all scrolled rows.
// The title is now 8. Preserve every historical capture. For X^X
// compare both the former UNSOLVED string and the new NONE to
// independently rendered glyphs, and all other rows pixel for pixel.
const device7=name=>{
    const frame=fs.readFileSync('hardware/'+name+'.bin');
    const pos=[16,28,40,52,64];
    assert.deepEqual(pos.map(i=>frame[i]),[31,223,223,191,191]);
    pos.forEach((i,k)=>frame[i]=[31,95,31,95,31][k]);
    if(name==='self70'){
        assert.deepEqual(frame.subarray(180,240),lcdRow('X=UNSOLVED'));
        assert.equal(values()[1],'None');
        lcdRow('X=NONE').copy(frame,180);
    }
    assert.deepEqual(pixels,labels8(frame,name),name);
};
press('mode');press('enter');device7('start70');
let frames7=1;
for(const [name,sequence,scroll] of [
    ['self70',['clear','X','^','X','enter'],0],
    ['clausen70',['clear','LN(','SIN(','X',')',')','enter'],0],
    ['local70',['clear','TAN(','X','square',')','enter'],6],
    ['chain70',['clear','COS(','SIN(','COS(','SIN(','COS(','SIN(','COS(','COS(','X',...Array(8).fill(')'),'enter'],14]
]){
    for(const [i,key] of sequence.entries()){
        press(key);
        device7(key==='enter'?name:name+'input'+(i+1));
        frames7++;
    }
    for(let i=1;i<=scroll;i++){
        press('down');
        device7(name+'down'+i);
        frames7++;
    }
}
assert.equal(frames7,58);
console.log(frames7,'7.0 TI-84 frames matched after title, captions and verified X^X zero-set change, including every row of the eight-layer primitive.');

// 8.0. Drive the same catalogue and answer menus used on the device.
calc('2^(-X)-X');
assert.equal(values()[1],'W(LN(2))/LN(2)');
assert.match(elements.note.textContent,/Lambert W/);
press('ans');press('4');
assert.equal(elements.formula.value,'W(LN(2))/LN(2)');
press('enter');assert.equal(values()[2],'0');
calc('EXP(X)-3X');
assert.match(values()[1],/K=0,-1/);
calc('::X^4*EXP(-X^2):-∞:∞');
assert.equal(values().at(-1),'3·SQRT(π)/4');
calc('::SIN(X)^5*COS(X)^4:0:PI');
assert.equal(values().at(-1),'16/315');
calc('::1/X:-1:1');assert.equal(values().at(-1),'Divergent');
calc('SIN(π/12)');assert.equal(values()[0],'(SQRT(6)-SQRT(2))/4');
calc('ATAN(AX+Y)');assert.equal(values()[2],'1/(1+(A·X+Y)^2)');
calc('1/(1+X^2)');
elements.results.children[3].children[2].on.click();
assert.equal(elements.formula.value,'ATAN(X)');
press('enter');assert.equal(values()[2],'1/(1+X^2)');
calc('X^X');press('ans');press('3');
assert.equal(elements.subtitle.textContent,'Cannot recall');
press('enter');assert.equal(elements.formula.value,'X^X');
for(const f of 'ASIN ACOS ATAN ABS W ERF SINH COSH TANH ASINH ACOSH ATANH ERFI EI SI CI FRESNELS FRESNELC SIGN CL2 LI2'.split(' ')){
    calc(f+'(X)');
    assert.equal(elements.formula.value,f+'(X)');
    assert.equal(values()[0],f+'(X)');
}
console.log('8.0 catalogue, W branches, PI/INF bounds, answer reuse and protected rejection verified.');
elements.formula.value='tan(x):π/2';press('stat');
assert.deepEqual(values(),['π/2','No two-sided limit','+∞','-∞']);
press('right');assert.equal(values()[0],'3·π/2');press('trace');assert.equal(values()[0],'π/2');
press('enter');assert.equal(elements.formula.value,'TAN(X):PI/2');
elements.formula.value='(1+1/x)^x:∞';press('stat');assert.deepEqual(values(),['∞','EXP(1)']);
elements.formula.value='SQRT(1-X^2):1';press('stat');assert.deepEqual(values(),['1','Defined only on the left','0','No real values']);
console.log('Explicit two-sided limits, pi navigation and keyboard input verified.');
elements.formula.value='(X^2-Y^2)/(X-Y)';press('deep');assert.deepEqual(values(),['X+Y','1  ·  Terms 2','X-Y≠0']);
press('right');assert.deepEqual(values(),['1','1','X-Y≠0']);press('right');assert.deepEqual(values(),['0','0','0','X-Y≠0']);
press('right');assert.deepEqual(values(),['X^2/2+XY+C','XY+Y^2/2+C','X-Y≠0']);
elements.formula.value='(X^3+3X+1)/(X+1)';press('deep');assert.deepEqual(values(),['X^2-X+4','-3','X+1','X+1≠0']);
console.log('Multivariate expansion, gradient, Hessian, integration, division and guard labels passed.');

elements.formula.value='X^8-Y^8';press('deep');press('deep');
assert.deepEqual(values(),['(X-Y)·(X+Y)·(X^2+Y^2)·(X^4+Y^4)']);
elements.formula.value='X^2+X*Y+Y^2';press('deep');press('left');
assert.deepEqual(values(),['X^2+XY+Y^2','The last term may factor further']);
console.log('Factor shortcut, residual warning and wrapped rows passed.');
elements.formula.value='sin(x):π/6';press('trace');
assert.deepEqual(values(),['0.5235987756','≈0.5','≈0.8660254038','≈0.8660254038·X+0.04655015894']);
elements.formula.value='cos(x)-x:0:1';press('trace');assert.equal(values()[0],'≈0.7390851332');
elements.results.children[0].children[2].on.click();assert.equal(elements.formula.value,'0.7390851332');
elements.formula.value='::X^X:0:1';press('trace');assert.equal(values()[0],'≈0.7834305107');
elements.formula.value='1/(X-1/3):0:1';press('trace');assert.match(values()[0],/Convergence|Undefined/);
console.log('Real arithmetic, adaptive quadrature, tangent, root, pole rejection and rounded result recall passed.');
calc('SUM(X^2:1:A)');assert.deepEqual(values(),['A^3/3+A^2/2+A/6']);
elements.results.children[0].children[2].on.click();assert.equal(elements.formula.value,'A^3/3+A^2/2+A/6');
calc('SUM(X^2:1:10000)');assert.deepEqual(values(),['333383335000']);
calc('PROD(1+1/X:1:50)');assert.deepEqual(values(),['51']);
console.log('Exact symbolic and integer summation, products, catalogue and recall passed.');
calc('APART((X^2+1)/(X*(X-1)^2))');assert.deepEqual(values(),['1/X+2/(X-1)^2','X^3-2X^2+X≠0']);
calc('GCD(X^15-1:X^12-1)');assert.deepEqual(values(),['X^3-1']);
calc('LCM(X+1:X-1)');assert.deepEqual(values(),['X^2-1']);
calc('DIV(X^3+1:X-2)');assert.deepEqual(values(),['X^2+2X+4','9']);
calc('SUM(X^7/2^X:0:INF)');assert.deepEqual(values(),['94586']);
calc('SUM(A^X:1:INF)');assert.deepEqual(values(),['A/(1-A)','ABS(A)<1']);
console.log('Polynomial gcd/lcm, quotient/remainder, partial fractions and infinite summation passed.');
calc('::1/(X^4+1):0:INF');assert.equal(values().at(-1),'π/SQRT(2)/2');
calc('SUM(1/(X*(X+1)):1:A)');assert.deepEqual(values(),['1-1/(A+1)','A≥0']);
calc('SUM(1/X^2:21:INF)');assert.deepEqual(values(),['-H(20,2)+π^2/6']);assert.match(elements.note.textContent,/reciprocal/);
calc('SUM(1/X^3:1:INF)');assert.deepEqual(values(),['ZETA(3)']);assert.match(elements.note.textContent,/Riemann/);
calc('PROD(4X^2/(4X^2-1):1:INF)');assert.equal(values()[0],'1/2·π');
calc('1/((X-2)*(X^4+2))');assert.match(values()[3],/\+C$/);assert.ok(values().length>4);assert.match(elements.note.textContent,/definitions/);
console.log('Rational integrals, common subexpressions, harmonic and zeta values, Wallis product passed.');
calc('DIFF(EXP(SIN(X)):7:0)');assert.deepEqual(values(),['56']);assert.match(elements.note.textContent,/differentiat/);
calc('DIFF(X^2*Y*A:X:Y:A)');assert.deepEqual(values(),['2·X']);
calc('DIFF(X^30:30:0)');assert.deepEqual(values(),['265252859812191058636308480000000']);
calc('SUB(X^2+Y^2:Y:SIN(X))');assert.deepEqual(values(),['X^2+SIN(X)^2']);
calc('TAY(1/(1+X^2):6)');assert.deepEqual(values(),['X','1-T^2+T^4-T^6+O(T^7)']);
calc('TAY(COS(X):6:PI/4)');assert.equal(values()[0],'X-π/4');assert.match(values()[1],/SQRT\(2\)·T\^6\/1440/);
calc('DIFF(ABS(X):1:0)');assert.match(values()[0],/Undefined/);
calc('AT(0^X:X:2)');assert.equal(values()[0],'0');
calc('AT((-8)^X:X:2/3)');assert.equal(values()[0],'4');
calc('DIFF(X*ABS(X):1:0)');assert.equal(values()[0],'0');
calc('AT(DER(X*ABS(X)):X:0)');assert.equal(values()[0],'0');
calc('AT(DER(ABS(A*X)):X:0)');assert.match(values()[0],/Check both/);
calc('X^0-1');assert.ok(values().includes('X≠0'),values().join('|'));
console.log('High-order derivatives, mixed partials, symbolic substitution and local jets passed.');

elements.formula.value='0:1:-1:0';press('deep');
assert.deepEqual(values(),['L^2+1','≈i,-i','(L,-1)']);
assert.match(elements.subtitle.textContent,/eigenvectors/);
elements.formula.value='4:5:7:4:1:8:1:6:5';press('deep');
assert.deepEqual(values(),['L^3-10·L^2-46·L+71','≈1.247407472,-4.345516524,13.09810905','(L^2-6·L-43,4·L-12,L+23)']);
calc('ROOTS((X^2+1)^2)');assert.deepEqual(values(),['≈i,-i,i,-i']);
calc('ROOTS(X^5-X-1)');assert.equal(values()[0].split(',').length,5);
assert.match(elements.note.textContent,/multiplicity/);
console.log('Real and imaginary spectra, repeated complex roots and quintic passed.');

calc('GE(X^2:9)');assert.deepEqual(values(),['(-∞,-3] ∪ [3,∞)']);
calc('GE((X^2-1)/(X-1))');assert.deepEqual(values(),['[-1,1) ∪ (1,∞)']);
calc('LT((X^2-2)/(X^2-5))');assert.deepEqual(values(),['(R1,R2) ∪ (R3,R4)','-SQRT(5)','-SQRT(2)','SQRT(2)','SQRT(5)']);
assert.match(elements.results.children[4].children[0].textContent,/Endpoint R4/);
calc('LE((X-1)^2)');assert.deepEqual(values(),['[1,1]']);
calc('GT(X^5-X-1)');assert.match(values()[1],/^N\(/);
calc('GE(0)');assert.deepEqual(values(),['All real numbers']);assert.equal(elements.results.children[0].children.length,2);
console.log('Sign sets, excluded roots, ordering of four radical endpoints, and singletons passed.');

calc('GB(X^2-Y:X^3-A)');assert.deepEqual(values(),['X^2-Y','XY-A','XA-Y^2','Y^3-A^2']);
calc('RED(X^3+Y^3+A^3:X+Y+A-6:XY+YA+AX-11:XYA-6)');assert.deepEqual(values(),['36']);
assert.equal(elements.results.children[0].children[0].textContent,'Normal form');
console.log('Lexicographic elimination and ideal reduction passed.');
calc('EQ((X^2-1)/(X-1):X+1)');assert.deepEqual(values(),['(-∞,1) ∪ (1,∞)']);
calc('NE(X^2:4)');assert.deepEqual(values(),['(-∞,-2) ∪ (-2,2) ∪ (2,∞)']);
calc('EQ(X^2:2)');assert.deepEqual(values(),['[R1,R1] ∪ [R2,R2]','-SQRT(2)','SQRT(2)']);
console.log('Real equations, original domain and set complements passed.');

calc(':1:0:1:SIN(X)');assert.deepEqual(values(),['-X·COS(X)/2','(C1·COS(X)+C2·SIN(X))','H+P']);
calc(':1:-2:1:EXP(X):1:0');assert.deepEqual(values(),['X^2·EXP(X)/2','(1-X)·EXP(X)','H+P']);
console.log('Resonant sinusoidal forcing, double roots and initial conditions passed.');

calc('X^2*COSH(X)*SIN(X)*COS(3X)*COS(2X)');
assert.equal(values()[3],'G(X)+G(-X)+C');assert(values()[4].startsWith('EXP(X)'));
assert.equal(elements.results.children[3].children.length,2);
assert.match(elements.note.textContent,/G\(−X\)/);
calc('(X^2+1)*SINH(X)*SIN(X)*COS(3X)*COS(2X)');assert.equal(values()[3],'G(X)-G(-X)+C');
calc(':1:2:1:X^7');assert(values()[0].endsWith('-40320)'));
console.log('Reflected primitives, auxiliary definition and wide coefficients passed.');

calc(':1:0:0:X^9*EXP(X):0:0');
assert.equal(values().length,5);
assert.deepEqual(values().slice(1,3),['3628800','362880']);
assert.match(elements.note.textContent,/initial slope/);
assert.equal(elements.results.children[3].children.length,2);
calc(':3/2:-3/2:-2/3:SIN(X/2):-1/3:1');
assert.deepEqual(values().slice(1,3),['-2245/2847','1249/949']);
assert.equal(elements.results.children[1].children.length,3);
console.log('Initial data separated from the particular and homogeneous solutions.');
calc(':1:-2:10:X^24*EXP(X)*COS(3X):1:2');
assert.match(elements.subtitle.textContent,/finite sum/);
assert.match(elements.note.textContent,/Compute W/);
assert.deepEqual(values().slice(0,8),['RE(EXP(L·X)·SUM(K=R..N+R,C(K)·X^K))','L=1+3·I R=1 N=24','SUM(D=K-R..N,Z(D)·D!·W(D+R-K))/(K!·T)','Z(24)=1, all others zero','6·I','U=-1/T V=0','W(0)=1 W(1)=U','W(J)=U·W(J-1)+V·W(J-2)   (J≥2)']);
assert(elements.results.children.every(e=>e.children.length===2));
assert.equal(values().at(-1),'H+P');
calc('X^3+1');press('clear');
assert.equal(elements.undo.textContent,'Previous');elements.undo.on.click();
assert.equal(elements.formula.value,'X^3+1');
console.log('Finite ODE definitions, disabled unresolved recalls and previous entry passed.');
calc(':1:0:1:0::1:2:3:4');
assert.equal(elements.subtitle.textContent,'Boundary value problem');
assert.deepEqual(values(),['0','2','4','Q=X-1 D=2','SIN(X)','(A·G(D-Q)+B·G(Q))/G(D)','H+P']);
assert.match(elements.note.textContent,/Y\(1\).*Y\(3\)/);
assert(elements.results.children.every(e=>e.children.length===2));
calc(':1:0:1:SIN(X)::1:0:2');assert.match(elements.note.textContent,/P′/);
assert.deepEqual(values().slice(1,4),['-P(1)',"2-P'(1)",'X-1']);
calc(':1:0:1:0::1:2:1:3');assert.match(elements.note.textContent,/disagree/);
calc(':1:0:1:0::1:2:1:2');assert.match(elements.note.textContent,/arbitrary/);
press('help');press('right');press('9');assert.equal(elements.formula.value,':1:0:1:0::1:2:3:4');
press('enter');assert.equal(elements.subtitle.textContent,'Boundary value problem');
press('help');press('left');press('9');assert.equal(elements.formula.value,'GB(X*Y-1:Y^2-X)');
console.log('Arbitrary initial points, BVP, duplicate endpoints, ZOOM and keyboard entry passed.');
calc('sin(cos(x');assert.equal(elements.formula.value,'SIN(COS(X))');
assert.match(elements.note.textContent,/Added 2/);
assert.equal(elements.undo.textContent,'Previous');
elements.undo.on.click();assert.equal(elements.formula.value,'SIN(COS(X');
press('del');assert.equal(elements.formula.value,'SIN(COS(');
calc('sin(x)=1/2');assert.equal(elements.formula.value,'EQ(SIN(X):1/2)');
assert.match(elements.subtitle.textContent,/Equation/);
assert.equal(values()[0],'SIN(X)-1/2');assert.match(values()[1],/ASIN/);
calc('2^(-x)=x');assert.equal(values()[1],'W(LN(2))/LN(2)');
calc('ABS(2x+1)＝3');assert.equal(values()[1],'1,-2');
calc('TANH(3X)=1');assert.match(values()[1],/NONE|None/);
calc('x² ≤ 4');assert.equal(elements.formula.value,'LE(X^2:4)');assert.equal(values()[0],'[-2,2]');
for(const [sym,code] of [['=','EQ'],['≥','GE'],['>','GT'],['<','LT'],['<=','LE'],['≠','NE'],['!=','NE']]){
 calc('X'+sym+'2');assert.equal(elements.formula.value,code+'(X:2)');assert(values().length);
}
for(const input of ['1<x<2','x=','<X','(x=1)','x:1=0','x==1','X)>1']){
 elements.formula.value=input;elements.edit.on.submit({preventDefault(){}});
 assert(elements.warn.textContent);assert.equal(elements.formula.value,input);
}
console.log('Terminal completion, undo, browser relations, equation sets and residual cards passed.');

// 8.1 — cooked BOL/EOL, replay through the same result and formula UI.
calc('(6*X+5)*SIN(3*X^2+5*X+2)');
assert.match(values().at(-1),/COS/);
assert(elements.ends.hidden);
calc('(10/(X+4)^2)*EXP((3*X+2)/(X+4))');
assert.match(values().at(-1),/EXP/);
assert(!elements.ends.hidden&&elements.toStart.disabled&&!elements.toEnd.disabled);
const longStart=Buffer.from(pixels);
elements.toEnd.on.click();
assert(!elements.toStart.disabled&&elements.toEnd.disabled);
assert(!longStart.equals(pixels));
elements.toStart.on.click();
assert.deepEqual(pixels,longStart);
press('enter');
assert(elements.ends.hidden);
press('del');
assert.equal(elements.formula.value,'(10/(X+4)^2)*EXP((3*X+2)/(X+4)');
console.log('8.1 first and last LCD, editing and backspace verified.');
// 9.0. Each line enters through the actual physical menu and keyboard.
calc('DEF(F:1/COS(X))');assert.deepEqual(values(),['1/COS(X)']);
calc('LIM(F(X):PI/4)');assert.deepEqual(values(),['SQRT(2)']);
press('mode');press('enter');calc('SHOW(F)');assert.deepEqual(values(),['1/COS(X)']);
calc('DEF(H:INT(SIN(T)/T:T:0:X))');assert.deepEqual(values(),['INT(SIN(T)/T:T:0:X)']);
calc('SER(H(X):5)');assert.deepEqual(values(),['X^5/600-X^3/18+X','5']);
calc('DEL(F)');calc('SHOW(F)');assert.deepEqual(values(),['Undefined function']);
calc('INT(X^2:A:Y)');assert.deepEqual(values(),['Y^3/3-A^3/3','X^3/3']);
const oldLCD=Buffer.from(pixels);
press('apps');assert.equal(elements.subtitle.textContent,'Typeset result');assert(!pixels.equals(oldLCD));
const firstLCD=Buffer.from(pixels);press('down');assert(!pixels.equals(firstLCD));press('up');assert.deepEqual(pixels,firstLCD);
press('0');assert.deepEqual(pixels,oldLCD);
press('ans');press('6');assert.equal(elements.formula.value,'Y^3/3-A^3/3');
calc('WITH(SIMP(LN(X*Y)-LN(X)):GT(X:0):GT(Y:0))');assert.deepEqual(values(),['LN(Y)','X>0','Y>0']);
calc('SIMP(X/X)');assert.deepEqual(values(),['1','X≠0']);
calc('DER(INT(X^2*SIN(X)))');assert.deepEqual(values(),['X^2·SIN(X)']);
calc('INT(1/(X^2+A))');assert.equal(values()[1],'ATAN(X/SQRT(A))/SQRT(A)+C');
elements.results.children[5].children[2].on.click();assert.equal(elements.formula.value,'-1/X');
press('clear');elements.apps.on.click();press('left');press('left');press('1');assert.equal(elements.formula.value,'B');
console.log('9.0 definition, composition, limit, bounds, series, branch selection, APPS and 2D scrolling passed.');
calc('DEF(H:X:Y:X*Y)');assert.deepEqual(values(),['X·Y']);
calc('H(2:3)');assert.equal(values()[0],'6');
calc('DER(H(X:Y))');assert.deepEqual(values(),['Y']);
calc('SHOW(H)');assert.equal(elements.results.children[0].children[0].textContent,'Function H(X:Y)');
calc('H(X)');assert.deepEqual(values(),['Too few arguments']);
calc('DEL(H)');
calc('AT(X/Y:X:Y:Y:X)');assert.deepEqual(values(),['Y/X','X≠0']);
calc('SOLVE(X*EXP(X):A)');assert.deepEqual(values(),['W(A)','A+EXP(-1)≥0','WM(A)','A<0','A+EXP(-1)>0']);
calc('Γ(1/2)');assert.equal(values()[0],'SQRT(π)');
calc('DER(Γ(X))');assert.deepEqual(values(),['GAMMA(X)·PSI(X)','X>0']);
calc('INT(ψ(X))');assert.deepEqual(values(),['LN(GAMMA(X))+C','X>0']);
calc('W₋₁(-1/4)');assert.equal(values()[0],'WM(-1/4)');
calc('INT(X^A*(1-X)^B:0:1)');assert.deepEqual(values(),['GAMMA(B+1)·GAMMA(A+1)/GAMMA(A+B+2)','A+1>0','B+1>0']);
calc('INT(X^A*EXP(-B*X^Y):0:INF)');assert.deepEqual(values(),['B^(-(A+1)/Y)·GAMMA((A+1)/Y)/Y','A+1>0','Y>0','B>0']);
calc('DER(INT(T^X*EXP(-T):T:0:INF):X)');assert.deepEqual(values(),['GAMMA(X+1)·PSI(X+1)','X+1>0']);
console.log('9.2 multivariate signatures, simultaneous substitution, two W branches, Γ and ψ keyboard entry and parameter calculus passed.');
calc('DER(INT(EXP(X^3)))');assert.deepEqual(values(),['EXP(X^3)']);
calc('DER(INT(X^2*EXP(X^5)))');assert.deepEqual(values(),['X^2·EXP(X^5)']);
calc('DER(PSI(X:7))');assert.deepEqual(values(),['PSI(X:8)','X>0']);
calc('INT(PSI(X:3))');assert.deepEqual(values(),['PSI(X:2)+C','X>0']);
calc('SIMP(₁F₁(1;2;X))');assert.deepEqual(values(),['KUM(1:2:X)']);
calc('DER(HYP1F1(2,3,X))');assert.deepEqual(values(),['2·KUM(3:4:X)/3']);
calc('INT(ln(X)+ln(1-X):0:1)');assert.equal(values()[0],'-2');
console.log('9.3 nested integration, differentiated moments, Kummer entry and polygamma passed.');
calc('ein(x)');assert.deepEqual(values(),['EIN(X)','0','KUM(1:2:-X)','X·EIN(X)-X-EXP(-X)+C']);
calc('INT(KUM(1:2:X))');assert.deepEqual(values(),['-EIN(-X)+C']);
calc('INT((1-EXP(-X^2))/X:0:A)');assert.deepEqual(values(),['EIN(A^2)/2','EIN(X^2)/2']);
calc('LIM(COS(A/X)^(B*X^2):INF)');assert.deepEqual(values(),['EXP(-A^2·B/2)']);
calc('LIM((1+SIN(A*X))^(B/X):0)');assert.deepEqual(values(),['EXP(A·B)']);
calc('INT(SIN(X)^6*COS(X)^4:0:PI/2)');assert.deepEqual(values(),['3·π/512']);
calc('INT(1/SQRT(X-A)/SQRT(B-X):A:B)');assert.deepEqual(values(),['π','-A+B>0']);
console.log('9.4 Ein, definite endpoints, parameter limits, trigonometric products and exact Pi passed.');
calc('INT(SIN(LN(TAN(X)))/(SIN(X)*COS(X)):0:PI/2)');
assert.deepEqual(values(),['Divergent']);
calc('INT(SIN(X^3):-INF:INF)');
assert.deepEqual(values(),['0','CONDITIONAL CONVERGENCE']);
calc('INT(SIN(A*LN(TAN(X)))/(SIN(X)*COS(X))^B:0:PI/2)');
assert.deepEqual(values(),['0 IF A=0 OR B<1','Diverges otherwise']);
calc('INT(SIN(LN(SIN(LN(SIN(X))))))');
assert.equal(values()[0],'IM(J1(1))+C');
assert.equal(elements.results.children[2].children[0].textContent,'Beta parameter P');
assert.ok(elements.results.children.every(row=>row.children.length===2));
calc('INT(EXP(SIN(X))*COS(LN(SIN(X))))');
assert.ok(values()[0].includes('2^N·BINC(Z:PN:PN)/N!'));
calc('INT((X^4-3*X^2+6)/(1+X^2)^3*EXP(X^2))');
assert.equal(values()[0],'NO ELEMENTARY PRIMITIVE');
assert.ok(values()[1].includes('HYP2F1'));
assert.ok(elements.results.children.every(row=>row.children.length===2));
calc('INT((2*X^4-X^2+1)/(1+X^2)^3*EXP(X^2))');
assert.deepEqual(values(),['X·EXP(X^2)/(X^2+1)^2+C']);
console.log('Risch outputs, series tables, recall guards and convergence labels passed.');
calc('INT(SIN(LN(TAN(X))^2)/ABS(LN(TAN(X)))^A/SIN(2*X):0:PI/2)');
assert.ok(values().includes('π/4 IF Z=0'));
assert.ok(values().includes('(-A+1)/2'));
assert.ok(elements.results.children.every(row=>row.children.length===2));
assert.ok(elements.note.textContent.includes('Find Z'));
calc('INT(SIN(LN(SIN(X)))*LN(1+COS(X)):0:PI)');
assert.ok(elements.note.textContent.includes('logarithmic derivative'));
assert.ok(elements.results.children.every(row=>row.children.length===2));
calc('INT(X^(A-1)*ABS(SIN(LN(X))):0:1)');
assert.deepEqual(values().slice(1),['A>0','Diverges otherwise']);
assert.ok(elements.results.children.every(row=>row.children.length===2));
console.log('Definite integral branches, local parameters and recall checks passed.');
