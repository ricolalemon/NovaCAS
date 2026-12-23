import {Z80} from 'z80-emulator';
const decode=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
const rom=decode('__Z80__'), math=decode('__MOD__'), labels=__LAB__;
const palItems=__PAL9__,palWords=palItems.map(row=>row[1]);
const slotImage=decode('__SLOTS__'),slotAddress=0xf500;
const files=__FLASH__, names=Object.keys(files);
const flash=names.map(name=>{
    const content=decode(files[name]),prefix=10+name.length;
    const slot=new Uint8Array(content.length+prefix);
    slot.set(content,prefix);
    return slot;
});
const keys = {home:14,end:15,entry:13,catalog:62,ans:197,'ASIN(':184,'ACOS(':186,'ATAN(':188,PI:181,INF:152,':':45,'!':138,apps:44,stat:49,Y:139,A:53,left:2,right:1,up:3,down:4,enter:5,clear:9,del:10,demo:73,deep:72,help:46,trace:90,scan:68,mode:69,
  X:180,'+':128,'-':129,'*':130,'/':131,'^':132,'(':133,')':134,'.':141,
  'SIN(':183,'COS(':185,'TAN(':187,'SQRT(':190,'LN(':191,'EXP(':192,'INV(':182,square:189};
for(let i=0;i<10;i++)keys[String(i)]=142+i;
const catalogue=__TOKENS__, operations=__OPS__, guides=__GUIDES__;
const menuTokens={3:catalogue.slice(0,9),4:catalogue.slice(9,18),6:catalogue.slice(18),7:operations.slice(9),8:operations.slice(0,9)};
// Used by the command editor and the step-by-step physical key guide.
function tokenKeys(k){
    if(k==='KUM(')return ['apps','right','right','right','trace'];
    if(k==='EIN(')return ['apps','right','right','right','deep'];
    if(Object.hasOwn(keys,k))return [k];
    const op=operations.indexOf(k);
    if(op>=0)return ['catalog','left',...(op>=9?['left']:[]),String(op%9+1)];
    const i=catalogue.indexOf(k);
    if(i<0){
        const p=palWords.indexOf(k);
        if(p<0)throw Error('Cannot enter '+k);
        const page=Math.floor(p/9);
        return ['apps',...Array(Math.min(page,6-page)).fill(page<=3?'right':'left'),String(p%9+1)];
    }
    return ['catalog',...Array(Math.floor(i/9)).fill('right'),String(i%9+1)];
}
function enterToken(k){
    for(const name of tokenKeys(k))advance(keys[name]);
}
const $=id=>document.getElementById(id);
const ctx=$('lcd').getContext('2d');
// A guide holds its own machine. Switch only for a synchronous CPU slice.
let mem=new Uint8Array(65536);
let cpu,halted,displayed;
function startup(){
    const slots=mem[slotAddress]===slotImage[0]?mem.slice(slotAddress,slotAddress+slotImage.length):slotImage;
    mem.fill(0); mem.set(rom.subarray(4),0x9d95);
    mem.set(slots,slotAddress);
    mem.set(rom,0xbe00);mem.set(math,0xde00);
    mem.set(rom.subarray(0,2),0x89ec);
    mem[0x89f8]=4;
    const hal={tStateCount:0,readMemory:x=>mem[x&65535],writeMemory:(x,b)=>mem[x&65535]=b,
        contendMemory(){},contendPort(){},readPort:()=>255,writePort(){}};
    cpu=new Z80(hal); cpu.regs.pc=0x9d95;cpu.regs.sp=0xff00;cpu.regs.iy=0x89f0;
    mem[0xff00]=mem[0xff01]=0x42;halted=false;
    advance(0);
}
// Yield only while executing a submitted command. Literal typing and
// navigation remain atomic. Each slice resumes with the same CPU and
// cumulative instruction cap. The displayed bytes come from GrBufCpy,
// never from the middle of a computation in plotSScreen.
function advance(key,interactive=false){
    if(cpu.regs.pc===labels.WAITKEY)cpu.regs.pc=labels.OSWAIT;
    const job={key,steps:0,cooperate:interactive&&typeof requestAnimationFrame==='function'};
    return runSlice(job)?null:job;
}
function runSlice(job){
    const r=cpu.regs,deadline=job.cooperate?performance.now()+10:0;
    for(let n=job.steps;n<50000000;n++){
        // If MODE arrived while the result was being painted, let the
        // real pending-key check run before pausing the emulator.
        if(r.pc===labels.WAITKEY && r.sp===0xfefc && !(job.exit && mem[0x843f]===0x37))return true;
        if(r.pc===0x4242){halted=true;return true;}
        if(job.frame&&!(n&8191)&&performance.now()>=deadline){
            job.steps=n;return false;
        }
        if(r.pc===0x28){
            const ret=cpu.popWord(),cmd=mem[ret]+256*mem[ret+1];
            r.pc=ret+2;
            const span=rom.length-2,top=slotAddress+slotImage.length;
            if(cmd===0x4357){
                if(r.hl!==0x9d95||r.de!==span||mem[0x89ec]+mem[0x89ed]*256!==span)throw Error('Unexpected execution buffer');
                mem.copyWithin(0x9d95,0x9d95+span,top);
                mem.fill(0,top-span,top);
            }
            else if(cmd===0x42fd){
                if(r.hl!==span)throw Error('Unexpected space check');
                r.af=0;
            }
            else if(cmd===0x42f7){
                if(r.hl!==span||r.de!==0x9d95)throw Error('Unexpected reload');
                mem.copyWithin(0x9d95+span,0x9d95,top-span);
                mem.fill(0,0x9d95,0x9d95+span);
            }
            else if(cmd===0x4972)r.a=job.key;
            else if(cmd===0x4018){r.a=mem[0x843f];mem[0x843f]=0}
            else if(cmd===0x486a){
                displayed=mem.slice(0x9340,0x9640);
                if(job.cooperate&&!job.frame)job.frame=displayed;
            }
            else if(cmd===0x4c84)mem[0x89f8]&=251;
            else if(cmd===0x417a)r.ix=r.hl;
            else if(cmd===0x42f1){
                const addr=mem[r.ix], name=str(r.ix+1,8);
                r.de=addr===6 && name==='NOVACAS'?0xbe00:addr===21 && name==='NVMATH'?0xde00:addr===21 && name==='NVSLOTS'?slotAddress:addr===21 && names.includes(name)?0x7e40:0;
                r.bc=r.de===0x7e40?(7+4*names.indexOf(name))*256:0;r.af=r.de?0:1;
                if(r.de>=0x9d95&&!mem[0x89ec]&&!mem[0x89ed])r.de-=span;
            }
            else if(cmd===0x5017){
                const record=flash[(r.a-7)>>2],i=((r.a-7)&3)*0x4000+r.hl-0x7e40;
                const panel=names[(r.a-7)>>2]==='NVTOOLS'&&r.de>=0x9340&&((r.de===0x9340&&r.bc===32)||r.de+r.bc===0x9640);
                if(i<0||i+r.bc>record.length||!panel&&(r.de<labels.FULLSLOT||r.de+r.bc>labels.QFENCE))throw Error('Archive read out of range');
                mem.set(record.subarray(i,i+r.bc),r.de);
            }
            else if(![0x4570,0x4540,0x4558,0x456d].includes(cmd))throw Error('Unknown OS call');
            continue;
        }
        cpu.step();
    }
    throw Error('Time limit reached. Try a shorter expression.');
}
function str(p,n=70){return String.fromCharCode(...mem.slice(p,p+n)).split('\0')[0]}
const clean=s=>s.replaceAll('#','±').replaceAll('$','√').replaceAll('&','i').replaceAll('%','≈').replaceAll('*','·').replaceAll('PI','π');
function paintLCD(pixels){
    ctx.fillStyle='#c2d3b3';ctx.fillRect(0,0,480,320);
    ctx.fillStyle='#152d31';
    if(!halted)for(let y=0;y<64;y++)for(let x=0;x<96;x++){
        if(pixels[y*12+(x>>3)]&(128>>(x&7)))ctx.fillRect(x*5,y*5,4.78,4.78);
    }
}
function paint(){
    paintLCD(displayed);
    const entered=str(labels.INPUT);
    if($('formula').value!==entered)$('formula').value=entered;
    const cursor=mem[labels.CURSOR];
    $('formula').setSelectionRange?.(cursor,cursor);
    const mode=mem[labels.EDITING],help=mem[labels.HELPOPEN],multi=mode===1&&(mem[labels.SPECIAL]===10||mem[labels.SPECIAL]===42&&str(labels.RESULT,2)==='F=');
    const numeric=mode===2&&mem[labels.SPECIAL]===69,nroot=numeric&&str(labels.RESULT,5)==='ROOT=',nint=numeric&&str(labels.RESULT,4)==='INT=';
    const sparse=mode===3&&mem[labels.SPECIAL]===61;
    const sides=mode===4&&mem[labels.SPECIAL]===52;
    const special=mode===1?mem[labels.SPECIAL]:0;
    const spectrum=mode===3&&mem[labels.SPECIAL]===100;
    const matrix=spectrum||[15,17,18].includes(special),ode=special===16||[105,106,107,108,113].includes(special),big=[14,21].includes(special);
    const command=mode===1&&str(labels.INPUT).split('(')[0];
    const opTitles={EQ:'Real solutions',NE:'Real solutions of ≠',GB:'Reduced Gröbner basis',RED:'Polynomial normal form',SUM:'Exact sum',PROD:'Exact product',APART:'Partial fractions',GCD:'Greatest common divisor',LCM:'Least common multiple',DIV:'Polynomial division',DIFF:'Higher and partial derivatives',TAY:'Taylor polynomial',SUB:'Substitution',ROOTS:'All polynomial roots',GT:'Solve F > '+(str(labels.INPUT).includes(':')?'G':'0')+' over the reals',GE:'Solve F ≥ '+(str(labels.INPUT).includes(':')?'G':'0')+' over the reals',LT:'Solve F < '+(str(labels.INPUT).includes(':')?'G':'0')+' over the reals',LE:'Solve F ≤ '+(str(labels.INPUT).includes(':')?'G':'0')+' over the reals'};
    const residual=command==='EQ'&&['Y=','F='].includes(str(labels.RESULT,2));
    const cas=special===115, panel=help===2 && mem[labels.BASE+76];
    const sequence=!!opTitles[command]&&!residual&&!cas;
    const signSet=!cas&&!residual&&['GT','GE','LT','LE','EQ','NE'].includes(command);
    const definite=ode&&str(labels.INPUT).startsWith('::'),sep=definite&&str(labels.INPUT).startsWith(':::');
    const ivp=ode&&!definite&&str(labels.INPUT).split(':').length>=6;
    const located=special===113,dual=located&&entered.split('::')[1]?.split(':').length===4;
    const finite=(special===108||located)&&str(labels.RESULT,5)==='P=RE(';
    const error=mem[labels.FIRSTERR]+256*mem[labels.FIRSTERR+1];
    $('results').replaceChildren();
    $('subtitle').textContent=halted?'Exited':help?'Key reference':sequence?opTitles[command]:nroot?'Bracketed root':nint?'Adaptive quadrature':numeric?'Value and tangent':spectrum?'Eigenvalues and eigenvectors':sparse?'Polynomials':sides?'One-sided and two-sided limits':special===17?'Elimination':matrix?'Linear systems and matrices':sep?'Separation of variables':definite?'Definite integral':ivp?'Initial value problem':ode?'Constant-coefficient ODE':big?'Exact integers':multi?'Parameters and partial derivatives':['Ready','Analysis','Live preview','Detailed analysis','Limits and Taylor series'][mode];
    const text=halted?'Press a calculator key to reopen the example.':help?'Press any calculator key to return.':error?'Check the expression at the cursor. '+str(error):!mode?'Press ENTER to simplify, find roots, differentiate and integrate.':command==='GB'?'Elimination uses lexicographic order X, Y, A. The equations G = 0 have the same common roots. G1 = 1 means there are none.':command==='RED'?'The first polynomial is reduced modulo the others. A zero remainder means it belongs to their ideal.':signSet?'Use F:G to compare F with G. The default is G = 0. Brackets include endpoints. N(a,b) and D(a,b) isolate numerator and denominator roots. Denominator zeros are excluded.':command==='ROOTS'?'Use a univariate polynomial with rational coefficients. Roots are repeated according to multiplicity.':command==='DIFF'?'DIFF(F:N) differentiates N times. Add a point to evaluate the derivative.':
        command==='TAY'?'T is the displacement from the center.':
        command==='SUB'?'SUB(F:X:G) replaces X by G.':
        command==='APART'?'Keep the original denominator exclusions.':command==='DIV'?'Dividend = divisor × quotient + remainder.':(command==='GCD'||command==='LCM')?'The integer result is nonnegative.':sequence?'X is the index. Use INF for an infinite upper bound.':nroot?'Enter F:left:right. Choose endpoints with opposite signs.':
        nint?'Use a finite interval on which the integrand is defined.':
        numeric?'TRACE evaluates the function and its tangent.':
        mode===2?'Use the arrows to move through results.':sparse?'Use the arrows to change the expansion.':mode===3?'F lists the factors found.':sides?'Press PRGM for a colon.':mode===4?'Use the arrows to change the order.':matrix?'Press PRGM between arguments.':ode?'H is the homogeneous solution. P is a particular solution.':big?'Use decimal integers.':multi?'Separate polynomial arguments with PRGM.':mem[labels.SPECIAL]===9?'Canceling factors preserves exclusions.':mem[labels.SPECIAL]===8?'Roots solve the original expression equal to zero.':mem[labels.SPECIAL]?'Angles are in radians.':'Press WINDOW for more detail.';
    $('note').textContent=mode===1&&special===17?'Solve for X first, then back-substitute.':
        sep?'F includes the integration constant.':
        definite?'F is an antiderivative.':
        ode&&mem[labels.LINES]===1?'Check the equation format.':
        ivp?' Add H and P for the general solution.':
        special===108?'P is a particular solution.':
        spectrum?'Add the contributions of each P.':matrix?'Use colons to separate equations.':text;
    if(halted){
        $('note').textContent='Exited NOVA';
        return;
    }
    if(error===labels.MSGSTOPPED){
        $('subtitle').textContent='Stopped';
        $('note').textContent='Your expression is still here. Edit it or run it again.';
    }
    if(!halted&&help>1){
        $('subtitle').textContent=help===2?'Recall Ans':help===5?'Cannot recall':'Function catalog';
        $('note').textContent=help===2?'Select the number next to a preview.':
            help===5?'Your input is unchanged.':'Use left and right to change pages.';
    }
    if(!halted&&panel>=0x90){
        $('subtitle').textContent=panel===0x91?'Typeset result':'Typeset preview';
        $('note').textContent='Pan with left and right. Use up and down to select a result.';
    }else if(!halted&&panel>=0x81&&panel<=0x86){
        $('subtitle').textContent='APPS · '+['Calculus','Algebra','Custom functions','Special functions','Variables','Conditions and reset'][panel-0x81];
        $('note').textContent='Select a number. Use the arrows to change pages and 0 to return.';
    }
    if(!halted&&help===1){
        $('note').textContent='Press right for calculus or left for algebra.';
    }else if(!halted&&help>=10){
        $('subtitle').textContent=help===10?'Calculus examples':'Algebra examples';
        $('note').textContent='Press 1 through 9 to load an example.';
    }else if(!halted&&!help&&!mode&&!error&&mem[labels.EDITGUIDE]===255){
        const key=str(labels.RESULT+24,24).split(' ')[0];
        $('subtitle').textContent='Format   '+str(labels.RESULT,24);
        $('note').textContent='Press '+key+' to run. Move with the arrows, delete with DEL and restore with Y=.';
    }else if(!halted&&!help&&!mode&&!error&&mem[labels.EDITGUIDE]){
        const name=operations.findIndex(k=>entered.startsWith(k));
        if(name>=0){
            $('subtitle').textContent=operations[name].slice(0,-1)+' · Arguments';
            $('note').textContent=guides[name][0]+'   Example '+guides[name][1].slice(9)+'. Press Y= to load it, then edit with the arrows. PRGM enters a colon. ENTER closes trailing parentheses.';
        }
    }
    if(halted||help||!mode)return;
    if(cas){
        const casTitles={SIMP:'Simplify',DER:'Derivatives',INT:'Integrals',DOM:'Real domain',SOLVE:'Real solutions',LIM:'Symbolic limit',SER:'Power series',TAY:'Taylor series',DET:'Determinant',FACT:'Factorial',FACTOR:'Factor',EXPAND:'Expand',AT:'Substitution',DEF:'Save function',DEL:'Clear function',SHOW:'Function definition',TEXP:'Trig expansion',TCOL:'Combine harmonics',WITH:'Assumptions',SUM:'Symbolic sum',PROD:'Symbolic product'};
        $('subtitle').textContent=casTitles[command]||(entered.startsWith('::')?'Parametric integral':'Symbolic analysis');
        $('note').textContent=['DEF','DEL','SHOW'].includes(command)?'F, G and H are stored in the simulator while the page is open.':'Press APPS for a typeset view.';
    }
    const names=[[],['Simplified','Roots','Derivative','Antiderivative'],['Point','Value','Slope','Tangent'],['Factor','Intercept','Second derivative','Stationary points'],['Center','Limit','Local variable','Taylor series']][mode];
    const rows=[];
    const tags=[[],['Y=','X=','D=','I='],['X=','Y=','D=','T='],['F=','Y(0)=','D2=','D=0: X='],['AT=','LIM=','T=','F=']][mode];
    if(sides){
        tags.splice(2,2,'LEFT=','RIGHT=');
        names.splice(0,4,'Approach','Limit','Left limit','Right limit');
    }
    const symbolNames={'F=':'Original','X=':'Solve for X','DX=':'∂F/∂X','DY=':'∂F/∂Y','DA=':'∂F/∂A','DY/DX=':'Implicit derivative','I=':'Antiderivative'};
    const numNames={'X=':'Point','Y=':'Value','D=':'Slope','T=':'Tangent','ROOT=':'Approximate root','RESID=':'Residual','STEPS=':'Iterations','INT=':'Definite integral','EST=':'Error estimate','SAMPLES=':'Samples'};
    const polyNames={'FAC=':'Factor','F=':'Expansion','DEG=':'Total degree','Q=':'Quotient','R=':'Remainder','BY=':'Divisor','DX=':'∂F/∂X','DY=':'∂F/∂Y','DA=':'∂F/∂A',
        'IX=':'Integral in X','IY=':'Integral in Y','IA=':'Integral in A','DXX=':'∂²F/∂X²','DXY=':'∂²F/∂X∂Y','DXA=':'∂²F/∂X∂A',
        'DYY=':'∂²F/∂Y²','DYA=':'∂²F/∂Y∂A','DAA=':'∂²F/∂A²'};
    const seqNames={'Z=':'Complex roots','T=':'Local variable','Q=':'Quotient','R=':command==='DIV'?'Remainder':'Ratio','Y=':'Result','G=':'Auxiliary expression','SUM=':'Sum','P=':'Polynomial'};
    const specialNames=sequence?seqNames:numeric?numNames:sparse?polyNames:matrix?{'DET=':'Determinant','TR=':'Trace','RANK=':'Rank','F(X)=':'Eliminant','X=':'Solve for X','Y=':'Solve for Y','A=':'Solve for A','B=':'Solve for B','L=':'Eigenvalues','V=':'Eigenvectors'}:
        {'F=':'Antiderivative','FROM,TO=':'Bounds','INT=':'Definite integral','A=':'A · Initial homogeneous value','B=':'B · Initial homogeneous slope','H=':ivp?'Homogeneous part':'Homogeneous solution','P=':'Particular solution','Y=':ivp?'Initial value solution':'General solution'};
    if(located)Object.assign(specialNames,{
        'Q=':dual?'Shift Q and signed distance D':'Shift Q','M=':'Exponential coefficient M','S=':'Frequency S','G(X)=':'Auxiliary function G(X)',
        'A=':'Adjusted first value A','B=':dual?'Second condition B':'Adjusted slope B','Y=':'Solution Y(X)'});
    if(finite)Object.assign(specialNames,{'L=':'Exponent L, resonance order R and degree N','C(K)=':'Coefficients C(K)',
        'T=':'Shifted leading term T','U=':'Recurrence parameters','W(0)=':'Initial weight','W(J)=':'Weight recurrence'});
    for(let j=1;j<=4;j++){specialNames['I'+j+'=']='Inverse row '+j;specialNames['R'+j+'=']='Elimination row '+j;}
    if(command==='GB')for(let j=1;j<=20;j++)specialNames['G'+j+'=']='Basis polynomial G'+j;
    if(command==='RED')specialNames['R=']='Normal form';
    if(signSet){
        specialNames['X=']='Real solution set';
        for(let j=1;j<=20;j++)specialNames['R'+j+'=']='Endpoint R'+j;
    }
    if(spectrum)for(let j=1;j<=4;j++){
        specialNames['P'+j+'=']='Characteristic factor '+j;
        specialNames['V'+j+'=']='Eigenvector '+j;
        specialNames['L'+j+'=']='Eigenvalue '+j;
    }
    if(cas||multi||matrix||ode||sparse||numeric||sequence){tags.length=0;names.length=0;}
    if(special===21){
        const letters='0123456789 Y=-/ ';
        let value='';
        for(let i=0;i<(mem[labels.LINES]-1)*12;i++){
            const byte=mem[labels.RESULT+i];value+=letters[byte>>4]+letters[byte&15];
        }
        rows.push(value.slice(2).trimEnd(),'NONE','0','Y*X+C');
        $('note').textContent='The result has '+rows[0].replace(/[^0-9]/g,'').length+' digits. Y stands for the full value above.';
    }
    for(let i=0;special!==21 && i<mem[labels.LINES];i++){
        let s=str(labels.RESULT+24*i,24).trimEnd();
        if(cas){
            const cn={...symbolNames,'Y=':'Result','D=':'Derivative','INT=':'Definite integral','DET=':'Determinant','P=':'Polynomial','LIM=':'Limit','IF ':'Condition','WHERE ':'Domain','INTEGER BOUNDS ':'Integer range','THROUGH ORDER ':'Order','F(X)=':'Function F','G(X)=':'Function G','H(X)=':'Function H'};
            if(rows.length && tags[0]==='INT='){
                Object.assign(cn,{'F=':'Antiderivative','Z=':'Parameter Z','ABSOLUTE IF ':'Absolute convergence',
                    'CONDITIONAL IF ':'Conditional convergence','DIVERGES IF ':'Diverges when'});
            }
            if(command==='INT' && tags.includes('I=')){
                if(s.startsWith('P=(1+&*T)'))cn['P=']='Beta parameter P';
                Object.assign(cn,{'Z=':'Beta argument Z','PN=':'Beta parameter P(N)','L=':'Index L','PJ=':'Coefficient P(J)','Q=':'Denominator Q','H=':'Multiplier H'});
                const moment=s.match(/^J[0-9]+\(T\)=/);
                if(moment)cn[moment[0]]='Moment '+moment[0].slice(0,-1);
            }
            if(command==='SOLVE')for(const x of 'XYABTZUN')cn[x+'=']='Solution '+x;
            const def=s.match(/^[FGH]\([XYABTZUN](?::[XYABTZUN]){0,7}\)=/);
            if(def)cn[def[0]]='Function '+def[0].slice(0,-1);
            const tag=Object.keys(cn).find(t=>s.startsWith(t));
            if(tag){names.push(cn[tag]); tags.push(tag); rows.push(s.slice(tag.length))}
            else if(!i||str(labels.RESULT+24*i-1,1)===' '||s==='K INTEGER'||s==='J,K INTEGER'||s==='ALL REAL'){
                names.push('Details');tags.push('');rows.push(s);
            }else rows[rows.length-1]+=s;
            continue
        }
        if(matrix||ode||sparse||numeric||sequence){
            if((sparse||sequence)&&s==='REST MAY FACTOR'){names.push('Hint');tags.push('');rows.push('The last term may factor further');continue;}
            if(finite){
                if(s==='ALL OTHER Z(D)=0'){rows[rows.length-1]+=', all others zero';continue}
                if(/^Z\(\d+\)=/.test(s)){
                    if(tags.at(-1)==='Z(')rows[rows.length-1]+='  '+s;
                    else {names.push('Original coefficients Z(D)');tags.push('Z(');rows.push(s)}
                    continue;
                }
                if(s.startsWith('V=')&&tags.at(-1)==='U='){rows[rows.length-1]+='  '+s;continue}
            }
            const tag=Object.keys(specialNames).find(k=>s.startsWith(k));
            if(tag){names.push(specialNames[tag]);tags.push(tag);rows.push(s.slice(tag.length));}
            else if(/^(IF |ELSE|ALSO |Y!=|Y\^|NO UNIQUE|NO SOLUTION|INFINITE SOLUTIONS|SINGULAR)/.test(s)){
                tags.push('');
                names.push(s.startsWith('IF')||s==='ELSE'?'Condition':s.startsWith('Y^')?'Implicit solution':'Hint');rows.push(s.replace('IF ',''));
            }else if(!rows.length){tags.push('');names.push(ode&&s.includes("Y'")?'Equation':'Hint');rows.push(s);}
            else rows[rows.length-1]+=s;
            continue;
        }
        if(big&&mem[labels.LINES]===1){names[0]='Hint';rows.push(s);break;}
        if(mode===1&&!multi&&rows.length>=2&&/^(X=T\+W|X=2\*SQRT|T=CBRT|J0=|P=.* V=|Q=X\^2|F=|Z=|R=T|ALL R:|B=.* J=|M=R)/.test(s)){
            rows[rows.length-1]+='\n'+s;continue;
        }
        if(multi){
            const t=Object.keys(symbolNames).find(tag=>s.startsWith(tag)&&!tags.includes(tag));
            if(t){tags.push(t);names.push(symbolNames[t]);}
        }
        if(mode===4&&!sides&&rows.length===1&&!s.startsWith('LIM=')){names[1]='Hint';rows.push(s);continue;}
        if(rows.length<tags.length&&s.startsWith(tags[rows.length]))rows.push(s.slice(tags[rows.length].length));
        else if(special===8 && rows.length===2)rows[1]+=' '.repeat((24-(rows[1].length+2)%24)%24)+s;
        else if(rows.length)rows[rows.length-1]+=s;
    }
    if(!cas && mode===1 && tags[3]==='I=' && rows[3]){
        const result=rows[3];
        if(result.includes('LOCAL ')){
            names[3]='Local antiderivative';
            rows[3]=result.replace('LOCAL ', '\nLOCAL ').replace('J=N-KX0=', 'J=N-K\nX0=')
                .replace('(N>1)', '(N>1)\n').replaceAll(';','\n');
            $('note').textContent='Choose a regular center A where recurrence denominators are nonzero. Start at index 0 and increase N one step at a time.';
        }else if(result.includes(' INNER FIRST')){
            names[3]='Antiderivative series';
            rows[3]=result.replace('W=', '\nW=').replace(' INNER FIRST','  Inside out\n')
                .replace(' B=U','\nB=U').replace('J=N-K','J=N-K\n')
                .replace(')SN=',')\nSN=').replace('/NCN=', '/N\nCN=').replace('/NU[L]','/N\nU[L]');
            $('note').textContent='This series converges for every real X. Apply W from left to right. S denotes sine and C denotes cosine.';
        }else if(result.includes('SUM(N=0..INF,')){
            names[3]='Antiderivative series';
            $('note').textContent='Sum from N = 0. Compute the finite K sum first. Keep log arguments positive and respect the original domain.';
        }
        const details=[
            ['HYP2F1(', 'HYP2F1 is the Gaussian hypergeometric function. RE takes the real part.'],
            ['ELLIPTICE(', 'ELLIPTICE is the incomplete elliptic integral of the second kind with parameter m. Use intervals where the radicand is positive.'],
            ['LI2(', 'LI2 is the dilogarithm. RE takes the real part.'],
            ['CL2(', 'CL2 is the order-two Clausen function. Log arguments must be positive.'],
            ['PHI(', 'PHI is the Lerch transcendent. Choose a separate constant between each pair of tangent poles.'],
            ['HYP1F1(', 'HYP1F1 is the confluent hypergeometric function. RE and IM denote real and imaginary parts.'],
            ['FRESNEL', 'The Fresnel integrals S and C use π/2 normalization.'],
            ['ERF', 'ERF is the error function. ERFI is the imaginary error function.'],
            ['EI(', 'EI is the real exponential integral. Keep the original domain.'],
            ['SI(', 'SI and CI are the sine and cosine integrals.'],
            ['CI(', 'CI is the cosine integral. ABS keeps both sides real.']
        ].find(([token])=>rows[3].includes(token));
        if(details && !result.includes('SUM(')) $('note').textContent=details[1]+' Special functions express the exact result.';
    }
    if(rows[1]?.includes('W(')){
        $('note').textContent='Lambert W satisfies W(z) exp(W(z)) = z.' +
            (rows[1].includes('W(K,')?'K = 0 and K = −1 are the real branches. Check each IF condition and count the meeting point once.':'Without K, use the principal real branch.');
    }else if(special===42&&!multi){
        $('note').textContent='Use these formulas on real intervals in the original domain. Check ABS and SIGN separately at zeros.';
    }
    if(mode===1 && tags[3]==='I=' && /^G\(X\)[+-]G\(-X\)\+CG\(X\)=/.test(rows[3]||'')){
        const [rule,g]=rows[3].split('G(X)=');
        rows[3]=rule;
        rows.push(g); tags.push('G(X)='); names.push('Auxiliary function G(X)');
        $('note').textContent='For G(−X), replace each X in G by (−X).';
    }
    if(ivp&&tags.includes('A=')){
        $('note').textContent='A is the initial value minus P(0). '+(tags.includes('B=')?'B is the initial slope minus P′(0).':'')+' Substitute into H, then add P to satisfy the initial conditions.';
    }
    let hasDefinitions=false;
    rows.forEach((value,i)=>{
        if(!value.includes('LET '))return;
        const [body,...defs]=value.split(/LET |,(?=[A-Z]=)/);
        if(!defs.length)return;
        rows[i]=body;
        for(const definition of defs.reverse()){
            names.push('Let '+definition[0]);
            tags.push('');
            rows.push(definition.slice(2));
        }
        hasDefinitions=true;
    });
    if(hasDefinitions)$('note').textContent='Apply the definitions below in order. They apply only to this result.';
    if(finite){
        for(const [i,tag] of tags.entries()){
            if(['L=','U=','W(0)='].includes(tag))rows[i]=tag+rows[i];
            if(tag==='W(J)=')rows[i]=tag+rows[i]+'   (J≥2)';
        }
        $('subtitle').textContent=ivp?'Initial value problem · finite sum':'Linear ODE · finite sum';
        $('note').textContent='RE takes the real part. I is the imaginary unit. Compute W before summing from K−R to N. '+
            (ivp?'A and B are initial conditions adjusted for the particular solution.':'C1 and C2 are arbitrary constants.')+' These definitions apply only to this result.';
    }
    if(located){
        $('subtitle').textContent=(dual?'Boundary value problem':'Initial conditions at a point')+(finite?' · finite sum':'');
        const condition=entered.split('::')[1].split(':');
        const at=condition[0],next=condition[2];
        const free=tags.includes('B=')&&rows[tags.indexOf('B=')]==='C1';
        const info=free?'The conditions coincide. The slope C1 is arbitrary.':
            'Substitute Y('+at+') = '+condition[1]+(dual?' and Y('+next+') = '+condition[3]:next?' and Y′('+at+') = '+next:'')+'.';
        if(mem[labels.LINES]===1){
            $('note').textContent=rows[0]==='SAME POINT: NO SOLUTION'?'The two values at the same point disagree.':'Check the rational range and the result length.';
        }else{
            $('note').textContent=info+(finite?' RE takes the real part. Compute W, then use C(K) to obtain P.':'')+
                ' Q is the displacement from the first point. '+(dual&&!free?'D is the second point minus the first.':'')+
                (rows.some(s=>/P'?\(/.test(s))?'P(s) and P′(s) give the value and slope of the particular solution at s. ':'')+' Add H and P to obtain the solution.';
        }
        if(tags.includes('Q=')&&dual&&!free)rows[tags.indexOf('Q=')]='Q='+rows[tags.indexOf('Q=')];
    }
    if(command==='SUM'){
        if(rows.some(x=>x.includes('H(')))$('note').textContent+=' H(n,k) sums the reciprocal k-th powers from 1 to n. The default k is 1.';
        if(rows.some(x=>x.includes('ZETA(')))$('note').textContent+=' ZETA(k) is the Riemann zeta function at k.';
    }
    if(command==='PROD'&&str(labels.INPUT).endsWith(':INF)'))$('note').textContent+=' Infinite products use the limit of the partial products. This can be zero.';
    if(residual){
        $('subtitle').textContent='Equation · left minus right';
        $('note').textContent='Roots solve the equation. Derivatives and integrals use the difference. Keep the original domain. K and J are integers.';
        if(multi)$('note').textContent='Solve for X and treat the other letters as parameters. Check the domain and any conditions on each solution.';
        if(tags[0]==='Y='||tags[0]==='F=')names[0]='Left − right';
    }
    if(cas){
        const out=rows.join(' ');
        if(out.includes('WM('))$('note').textContent='W is the principal real branch. WM is the real branch at or below −1. Count the meeting point once.';
        if(/GAMMA\(|PSI\(/.test(out))$('note').textContent='GAMMA denotes Γ. PSI(X) is the derivative of ln Γ(X) and PSI(X:N) is its Nth derivative.';
        if(out.includes('NO ANTIDERIVATIVE'))$('note').textContent='No formula was found within the available rules and workspace. This leaves the existence of an elementary primitive open.';
        else if(out.includes('HYP2F1('))$('note').textContent='The rational differential equation has no solution. HYP2F1 denotes ₂F₁. Sum the J terms first. The series converges for every real argument.';
        else if(out.includes('NO ELEMENTARY PRIMITIVE'))$('note').textContent='The rational differential equation has no solution. Expand P, Q and H at an ordinary point A. The recurrence gives a local primitive up to a constant.';
        else if(out.includes('BIN=BINOMIAL'))$('note').textContent='Choose a base point in the same interval where every log argument is positive. BINC is the unregularized incomplete beta function. Evaluate the finite K sum before each infinite sum.';
        else if(out.includes('BINC(')&&out.includes('SUM('))$('note').textContent='Use the unregularized incomplete beta function at each N. Sum from N = 0 on a positive branch and take the indicated real or imaginary part.';
        else if(tags.includes('CONDITIONAL IF '))$('note').textContent=tags.includes('Z=')?
            'Find Z first. Check the conditions for each formula. Both tails and the interior singularity enter the convergence test.':
            'Each endpoint must converge separately. Absolute convergence also requires a finite integral of the absolute value.';
        else if(out.includes('BETA(')&&out.includes('PSI('))$('note').textContent='Use the complex parameter Z below. PSI is the logarithmic derivative of Γ. Take the indicated part of the full product.';
        else if(out.includes('GAMMA(')&&out.includes('SINH('))$('note').textContent='The expression sums one period at a time. Γ accepts complex arguments here. IM and RE select the imaginary and real parts.';
        else if(out.includes('CONDITIONAL CONVERGENCE'))$('note').textContent='Both improper limits exist separately. The integral of the absolute value diverges.';
        else if(out.includes('DIVERGES OTHERWISE'))$('note').textContent='The value holds under the displayed conditions. Outside them, at least one endpoint integral fails to converge.';
        else if(out.includes('DBINC('))$('note').textContent='DBINC(z:a:b:n) is the nth derivative of BINC(z:a+t:b+t) at t = 0. IM and RE select the imaginary and real parts.';
        else if(out.includes('BETA(')&&/[IR][ME]\(/.test(out))$('note').textContent='BETA(a:b) is the complete beta function. IM and RE select the imaginary and real parts.';
        else if(out.includes('BINC('))$('note').textContent='BINC(z:a:b) is the unregularized incomplete beta function. IM and RE take the imaginary and real parts. To check the result, wrap your integral in DER(…).';
        else if(out.includes('EIN('))$('note').textContent='EIN is the entire exponential integral.';
        else if(out.includes('KUM(')&&out.includes('i'))$('note').textContent='KUM(a:b:z) is the confluent hypergeometric function ₁F₁(a,b,z). Complex parameters here describe a symbolic result.';
        else if(out.includes('KUM('))$('note').textContent='KUM(a:b:z) denotes ₁F₁(a,b,z) with b > 0. Press APPS to inspect the terms.';
    }
    const recall={'ROOT=':4,'Y=':1,'D=':2,'I=':3,'X=':4,'F=':5,'INT=':6,'DX=':7,'DY=':8,'T=':9,
        'Q=':1,'R=':2,'A=':7,'DET=':6,'TR=':2,'D2=':2,'AT=':4,'LIM=':1,'LEFT=':7,'RIGHT=':8,'DA=':9,'DY/DX=':2,
        'DXX=':1,'DXY=':2,'DXA=':3,'DYY=':4,'DYA=':5,'DAA=':6,'IX=':1,'IY=':2,'IA=':3};
    if(cas)recall['P=']=1;
    rows.forEach((s,i)=>{
        const div=document.createElement('div'), title=document.createElement('dt'),result=document.createElement('dd');
        title.textContent=names[i]; result.textContent=clean(s).replaceAll('!=','≠').replace(' TERMS=','  ·  Terms ').replace('OUTPUT LIMIT','Result exceeds 24 lines. Try another view.').replace('CHECK INTERVAL','Check the integration interval.').replace('DIVERGES OTHERWISE','Diverges otherwise').replace('DIVERGES','Divergent').replace('OUTSIDE REAL DOMAIN','Outside the real domain').replace('NO CLOSED FORM','No closed form found').replace('SINGULAR','Singular matrix').replace('NO UNIQUE SOLUTION','No unique solution').replace('NONLINEAR SYSTEM','Linear systems only').replace('MAX 1000 DIGITS','Exceeds 1,000 digits or the output buffer').replace('INFINITE SOLUTIONS','Infinitely many solutions').replace('NO SOLUTION','No solution').replace('DEGENERATE SYSTEM','Degenerate system').replace('ELSE','Otherwise').replace('FRACTION >320 DIGITS','Intermediate fraction exceeds 320 digits').replaceAll('>=','≥').replaceAll('<=','≤').replace(/(\d+) UNSOLVED/,'$1 unresolved roots').replace('UNSOLVED','Unsolved').replace('BASIS LIMIT','Basis exceeds capacity').replace('USE POLYNOMIALS','Enter a polynomial with rational coefficients.').replace('USE F OR F:X OR F:L:H','Enter a function of one variable. Use colons to add a point or endpoints.').replace('NEED CLOSED FORM','Requires a recognized closed form').replace('NO SIGN CHANGE','Endpoints have the same sign. No bracket found.').replace('UNCONFIRMED','Convergence uncertain').replace('NO SLOPE','Slope undetermined').replace('NUMERIC RANGE','Outside the numerical range').replace('CHECK POINT','Check both sides of this point').replace('CHECK REGULAR POINT','Choose a smooth point').replace('UNDEFINED IN REALS','Undefined over the reals').replace('UNDEFINED','Undefined').replace('TREE LIMIT','Expression too large').replace('DEPTH LIMIT','Nesting too deep').replace('ALL X','Any X').replace('ALL COMPLEX','All complex numbers').replace('SPECTRUM RANGE LIMIT','Matrix coefficient overflow').replace('NONE','None').replace('RANGE >32767','Integer overflow').replace('DNE (+/-INF)','Opposite infinities. No two-sided limit.').replace('DNE','No two-sided limit').replace('NO DOMAIN','No real values').replace('LEFT ONLY','Defined only on the left').replace('RIGHT ONLY','Defined only on the right').replace('OSCILLATES','Oscillatory. No limit.').replaceAll('INF','∞').replace('CENTER NOT SUPPORTED','Expansion unavailable here').replace('NEED HIGHER ORDER','More terms needed for this limit').replace('CHECK SYNTAX','Check input and range');
        if(signSet){
            result.textContent=result.textContent.replaceAll(')U',') ∪ ').replaceAll(']U','] ∪ ').replace('ALL','All real numbers').replace('ISOLATION LIMIT','Cannot isolate all real roots within capacity');
        }
        div.append(title,result);
        const basis=command==='GB'&&/^G\d+=$/.test(tags[i])?Number(tags[i].slice(1,-1)):0;
        if(cas)result.textContent=result.textContent.replaceAll('<>','≠').replace('None over the reals','No real solutions').replace('ALL IN DOMAIN','All values in the domain').replace('ALL REAL','All real numbers').replace('REAL DOMAIN','Real domain').replace('J,K INTEGER','J and K are independent integers').replace('K INTEGER','K is any integer').replace('NO ANTIDERIVATIVE','No antiderivative found').replace('WORK LIMIT','Calculation exceeds capacity').replace('CHECK ONE-SIDED LIMITS','Check the one-sided limits').replace('CYCLIC DEFINITION','Circular function reference').replace('NO DEFINITION','Undefined function').replace('TOO FEW ARGUMENTS','Too few arguments').replace('TOO MANY ARGUMENTS','Too many arguments').replace('DUPLICATE VARIABLE','Use each variable once').replace('EXPECTED ONE ARGUMENT','This function takes one argument').replace('DEFINE FUNCTION FIRST','Define this function first').replace('MISSING VALUE','Missing substitution value').replace('Undefined over the reals','Undefined over the reals');
        const digit=cas&&tags[i]==='I='?3*tags.slice(0,i+1).filter(t=>t==='I=').length:basis?1+(basis-1)%8:ode&&!definite?({'H=':2,'P=':1,'A=':7,'B=':8})[tags[i]]:recall[tags[i]];
        const guard=cas?tags.includes('INT=')&&(tags.includes('Z=')||tags.includes('IF ')||tags.includes('CONDITIONAL IF ')||rows.some(r=>r.includes('&')))||/BIN=BINOMIAL|NO ELEMENTARY PRIMITIVE/.test(rows.join(' '))||/[K']|BINC\(|BETA\(|ALL IN DOMAIN/.test(s)||command==='SOLVE'&&tags[i]!=='X=':names.some(name=>name==='Condition');
        if(digit&&!finite&&!located&&!(ivp&&tags[i]==='H='&&tags.includes('A='))&&!/G\(X\)|C[12]/.test(s)&&!signSet&&!hasDefinitions&&!big&&!guard&&!spectrum&&(!sequence||basis||command==='DIV'||command==='RED'||rows.length===1)&&(!numeric||/^(%[-.0-9]|-?[.0-9])/.test(s))&&s.replace(/\+C$/,'').length<=69&&!/UNSOLVED|NONE|ALL X|SUM\(|ZETA\(|\bH\(| IF | OR |[,=!#$%]|CHECK |DIVERGES|OUTSIDE |NO CLOSED |LIMIT/.test(numeric?s.replace(/^%/,''):s)){
            const use=document.createElement('button');
            use.className='reuse';use.textContent='Recall ';use.title='Recall '+names[i]+' and continue';
            use.setAttribute?.('aria-label',use.title);
            use.addEventListener('click',()=>safe(()=>{
                advance(keys.ans);
                for(let p=8;p<basis;p+=8)advance(keys.right);
                advance(keys[digit]);
            }));
            div.append(use);
        }
        $('results').append(div);
    });
}
const layout=[
    ['demo','Y='],['deep','WINDOW'],['help','ZOOM'],['trace','TRACE'],['scan','GRAPH'],
    ['SIN(','sin'],['COS(','cos'],['TAN(','tan'],['LN(','ln'],['EXP(','exp'],
    ['SQRT(','√'],['INV(','1/x'],['square','x²'],['(','('],[')',')'],
    ['7','7'],['8','8'],['9','9'],['/','÷'],['up','↑'],
    ['4','4'],['5','5'],['6','6'],['*','×'],['down','↓'],
    ['1','1'],['2','2'],['3','3'],['-','−'],['left','←'],
    ['0','0'],['.','.'],['X','X'],['+','+'],['right','→'],
    ['stat','STAT'],['Y','Y  ( , )'],['A','A  VARS'],[':','PRGM  :'],['!','STO  !'],
    ['catalog','CATALOG'],['ans','Ans'],['PI','π'],['INF','∞'],['apps','APPS'],
    ['mode','MODE'],['clear','CLEAR'],['del','DEL'],['^','^'],['enter','ENTER']
];
