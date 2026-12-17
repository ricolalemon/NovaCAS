// The assistant formats ordinary key sequences. It never computes a
// mathematical result or writes a formula into emulator RAM.
const library=[];
function add(title,code,labels,defaults,tip,action='enter',prefix=''){
    const names=labels.split('|'),rows=title.startsWith('Matrix');
    const elements=[''];
    let depth=0;
    for(const c of defaults){
        if(c==='(')depth++;
        if(c===')')depth--;
        if(!depth&&c===':')elements.push('');
        else elements[elements.length-1]+=c;
    }
    const n=Math.sqrt(elements.length);
    const initial=rows?names.map((_,i)=>elements.slice(n*i,n*(i+1)).join(':')):elements;
    if(names.length!==initial.length)throw Error('Argument count mismatch for '+title);
    const op=operations.indexOf(code+'('),fn=catalogue.indexOf(code+'(');
    const p=palWords.indexOf(code==='DEF'?prefix:code+'(');
    const wrap=op>=0||fn>=0||p>=0||code==='KUM'||code==='EIN';
    const trail={enter:'ENTER',deep:'WINDOW',stat:'STAT',trace:'TRACE'}[action];
    let route=trail;
    if(op>=0)route='2nd  0  '+(op>=9?'←  ←':'←')+'  '+(op%9+1)+'  /  '+trail;
    else if(fn>=0)route='2nd  0  '+'→  '.repeat(Math.floor(fn/9))+(fn%9+1)+'  /  '+trail;
    else if(code==='EIN')route='APPS  →  →  →  WINDOW  /  '+trail;
    else if(code==='KUM')route='APPS  →  →  →  TRACE  /  '+trail;
    else if(p>=0){
        const page=Math.floor(p/9);
        route='APPS  '+(page<=3?'→  '.repeat(page):'←  '.repeat(6-page))+(p%9+1)+'  /  '+trail;
    }
    if(names.length>1||prefix)route+='    ·    PRGM enters a colon';
    library.push({title,code,names,initial,tip,action,prefix,route,wrap,rows});
}
add('Higher derivatives','DIFF','Function|Order|Point (optional)','EXP(SIN(X)):7:0','Differentiate in X. Leave the point blank for a formula, or use 0 for the value at the origin.');
add('Definite integral','∫','Integrand|Lower bound|Upper bound','SIN(X)^5*COS(X)^4:0:PI','Use rational bounds, rational multiples of π or ±INF.','enter','::');
add('Roots and antiderivative','ENTER','Function','X^2*EXP(X)','Find a simpler form, roots, derivative and antiderivative in one pass.');
add('Limit','STAT','Function|Approach point','SIN(X)/X:0','Compare left, right and two-sided limits. Try INF, -INF or PI/2.','stat');
add('Taylor polynomial','TAY','Function|Order|Center (optional)','COS(X):6:PI/4','Use order 0 to 32. The default center is 0. T is the displacement from the center.');
add('Substitution','SUB','Expression|Variable|Replacement','X^2+Y^2:Y:SIN(X)','Replace the variable with a number or expression.');
add('Mixed partials','DIFF','Expression|First variable|Second variable','SIN(X*Y):X:Y','Differentiate in the order shown.');
add('Expansion and gradient','WINDOW','Polynomial or fraction','(X+Y+A)^3','Use WINDOW to explore the factors and partial derivatives.','deep');
add('Complex roots','ROOTS','Polynomial','X^5-X-1','Find roots in the complex plane.');
add('Real equation','EQ','Left side|Right side (optional)','(X^2-1)/(X-1):X+1','The right side defaults to zero.');
add('Not equal ≠','NE','Left side|Right side (optional)','X^2:4','Find where both sides exist and differ.');
for(const [op,sign] of [['GE','≥'],['GT','>'],['LE','≤'],['LT','<']]){
    add('Inequality '+sign,op,'Left side|Right side (optional)','(X^2-1)/(X-1):0','Solve left '+sign+' right. A blank right side means zero. Denominator zeros stay excluded.');
}
add('Partial fractions','APART','Rational expression','(X^2+1)/(X*(X-1)^2)','Decompose a fraction into polynomial and proper rational terms.');
add('Polynomial division','DIV','Dividend|Divisor','X^3+1:X-2','Find the quotient and remainder.');
add('Greatest common divisor','GCD','First expression|Second expression','X^15-1:X^12-1','Find the common polynomial factor of greatest degree.');
add('Least common multiple','LCM','First expression|Second expression','X^3-1:X^2-1','Polynomial results have leading coefficient 1.');
add('Elimination and Gröbner basis','GB','Polynomial 1|Polynomial 2|Polynomial 3 (optional)|Polynomial 4 (optional)','X^2-Y:X^3-A::','Move all terms to the left. Lexicographic order is X, Y, A.');
add('Polynomial reduction','RED','Polynomial|Constraint 1|Constraint 2 (optional)|Constraint 3 (optional)','X^3+Y^3+A^3:X+Y+A-6:XY+YA+AX-11:XYA-6','Enter constraints as polynomials equal to zero. This gives a normal form modulo their ideal.');
add('Sums and series','SUM','Term in X|Start|End','1/(X*(X+1)):1:A','Use X as the index. INF gives an infinite upper bound.');
add('Product','PROD','Term in X|Start|End','1+1/X:1:50','Multiply terms over the given range.');
add('Two equations','ENTER','Polynomial 1|Polynomial 2','X^2+Y^2-5:X+Y-3','Move all terms to the left of each equation. Try linear or quadratic systems.');
add('Matrix inverse','ENTER','Row 1 (colon-separated)|Row 2|Row 3 (optional)|Row 4 (optional)','1:2:3:0:1:4:5:6:0','Enter a square matrix of size 2 through 4. The example returns the determinant, trace and inverse.');
add('Matrix eigensystem','WINDOW','Row 1 (colon-separated)|Row 2|Row 3 (optional)|Row 4 (optional)','4:5:7:4:1:8:1:6:5','Enter each row with colons between entries.','deep');
add('Value and tangent','TRACE','Function|Point','SIN(X):PI/6','Find the value, slope and tangent at a point.','trace');
add('Numerical root','TRACE','Function|Left endpoint|Right endpoint','COS(X)-X:0:1','Choose an interval with opposite signs at its endpoints.','trace');
add('Numerical integral','TRACE','Integrand|Lower bound|Upper bound','X^X:0:1','Use a finite interval and a continuous integrand.','trace','::');
add('First-order ODE','ODE','Y coefficient r|Right side g(X)','2:EXP(2X)','Solve Y′ + rY = g(X).','enter',':');
add('Second-order ODE','ODE','Y″ coefficient|Y′ coefficient|Y coefficient|Right side g(X)','1:0:1:SIN(X)','Use constant coefficients in aY″ + bY′ + cY = g(X).','enter',':');
add('Initial values','ODE','Y″ coefficient|Y′ coefficient|Y coefficient|Right side g(X)|Y(0)|Y′(0) (optional for first order)','1:-2:1:EXP(X):1:0','For first order, set the leading coefficient to zero and omit the slope.','enter',':');
add('Initial values at s','ODE','Y″ coefficient|Y′ coefficient|Y coefficient|Right side g(X)|Point s|Y(s)|Y′(s) (optional for first order)','1:-2:1:X^2:2:3:-4','Specify an initial value and, for second order, a slope at the same point.','enter',':');
add('Boundary values','ODE','Y″ coefficient (nonzero)|Y′ coefficient|Y coefficient|Right side g(X)|Point s|Y(s)|Point t|Y(t)','1:0:1:0:1:2:3:4','Specify the value at each of two points.','enter',':');
add('Separation of variables','ODE','Polynomial P(X)|Exponent n|Y(0) (optional)','X:2:1','Solve Y′ = P(X)Yⁿ.','enter',':::');
add('Simplify','SIMP','Expression','(X^2-1)/(X^2+3X+2)','Keep all exclusions from the original denominator.');
add('Parametric integral','INT','Function|Variable (optional)','1/(A^2+(B*X)^2):X','Integrate in the specified variable, treating other letters as constants.');
add('Variable bounds','INT','Function|Variable|Lower bound|Upper bound','T^2:T:A:Y','Use expressions for either bound.');
add('Repeated derivatives','DER','Function|Variable|Order (optional)','EXP(A*X):X:2','Leave the order empty for the first derivative.');
add('Solve with parameters','SOLVE','Left side|Right side|Unknown','X+Y-5:2*X-5*Y:X','Choose the unknown. The remaining letters are parameters.');
add('Real domain','DOM','Expression','SQRT(X-A)/(X+1)','Find the conditions under which the expression is real.');
add('Assumptions','WITH','Expression|Condition|Condition (optional)','SIMP(LN(X*Y)-LN(X)):GT(X:0):GT(Y:0)','Use sign conditions to simplify roots and absolute values.');
add('Evaluate at a point','AT','Function|Variable|Substitution','(X+Y)^2:Y:A-X','Use a value or an expression for the substitution.');
add('Symbolic limit','LIM','Function|Approach point','SIN(A*X)/X:0','Enter a finite point or INF.');
add('Symbolic series','SER','Function|Order|Center (optional)','EXP(A*X):4:0','Expand near the chosen center.');
add('Expand trig functions','TEXP','Expression','SIN(2X+Y)','Expand sums, differences and multiples of angles.');
add('Combine trig terms','TCOL','Expression','2*COS(X)^2-1','Rewrite products and powers as sums.');
add('Expand polynomial','EXPAND','Expression','(X+A)*(X+B)','Distribute products over sums.');
add('Factor integers or polynomials','FACTOR','Expression','1729','Find factors of an integer or polynomial.');
add('Symbolic determinant','DET','Entry 1|Entry 2|Entry 3|Entry 4','A:X:Y:B','Read the 2 × 2 matrix by rows.');
add('Analyze expression','SCAN','Function','Y*EXP(-X^2)+A/(X^2+A^2)','Analyze a formula with symbolic parameters.');
add('Define a function','DEF','Parameter 1|Parameter 2|Formula','X:Y:X*Y','Replaces H in this session. Try H(2:3) or DER(H(X:Y)). F, G and H take up to eight distinct parameters.','enter','DEF(H:');
add('Simultaneous substitution','AT','Expression|Variable 1|New value 1|Variable 2|New value 2','X/Y:X:Y:Y:X','Both replacements use the original expression. Swapping X and Y also swaps their domain restrictions.');
add('Gamma function Γ','GAMMA','Positive argument','1/2','Positive integers reduce to factorials. Some positive half-integers give exact multiples of √π.');
add('Digamma function ψ','PSI','Positive argument','X','ψ is the derivative of ln Γ. Try INT(PSI(X)) or DER(GAMMA(X)).');
add('Lower Lambert W branch','WM','Argument','-1/4','The lower real branch takes values at or below −1.');
add('Lambert W equation','SOLVE','Left side|Right side','X*EXP(X):A','Check the condition on each real branch.');
add('Radical substitution','INT','Integrand|Lower bound|Upper bound','SIN(SQRT(X)):A:B','A change of variable can remove a square root.');
add('Gamma integral','INT','Integrand|Lower bound|Upper bound','X^A*EXP(-B*X^Y):0:INF','Use INF as the upper bound.');
add('Beta integral','INT','Integrand|Lower bound|Upper bound','X^A*(1-X)^B:0:1','Combine powers of X and 1−X on the unit interval.');
add('Logarithmic powers','INT','Integrand|Lower bound|Upper bound','LN(X)^B/X^A:1:INF','Integrate a power of a logarithm on a finite interval.');
add('Differentiate an integral','DER','Expression with integral|Variable','INT(T^X*EXP(-T):T:0:INF):X','Take the derivative with respect to a parameter.');
add('Gamma derivatives','SIMP','Expression','GAMMA(X+3)/GAMMA(X)','Logarithmic factors can give derivatives of Γ.');
add('Logarithmic antiderivative','INT','Integrand|Variable','X^A*LN(X)^2:X','Integrate powers of logarithms with the specified variable.');
add('Common factors','SOLVE','Left side|Right side','(X-A)*EXP(X):-X*(X-A)','Check roots of each factor against the original domain.');
add('Nested integral','INT','Inner integral|Outer variable|Lower bound|Upper bound','INT(LN(X+Y):Y:0:X):X:0:A','Evaluate the inner integral before the outer one.');
add('Logarithmic endpoints','INT','Integrand|Lower bound|Upper bound','LN(X)+LN(1-X):0:1','Integrate a function with logarithmic singularities at both ends.');
add('Polygamma','PSI','Positive argument|Order','X:3','Order zero gives the digamma function.');
add('Higher Gamma derivatives','DER','Function|Order','GAMMA(X):2','Express repeated derivatives of Γ in terms of polygamma functions.');
add('Kummer function','KUM','Parameter a|Positive b|Argument z','2:3:X','KUM(a:b:z) denotes ₁F₁(a,b,z).');
add('Power times exponential','INT','Integrand|Lower bound|Upper bound','X^2*EXP(-A*X^5):0:Y','Integrate X raised to a parameter times an exponential.');
add('Differentiate the result','DER','Expression with integral','INT(X^2*EXP(X^5))','Check the antiderivative by differentiating it.');
const functionTitles=['Arcsine','Arccosine','Arctangent','Absolute value','Lambert W','Error function','Hyperbolic sine','Hyperbolic cosine','Hyperbolic tangent','Inverse hyperbolic sine','Inverse hyperbolic cosine','Inverse hyperbolic tangent','Imaginary error function','Exponential integral','Sine integral','Cosine integral','Fresnel sine integral','Fresnel cosine integral','','Sign','Clausen function','Dilogarithm','','Real part','Imaginary part','Complex conjugate'];
catalogue.forEach((token,i)=>{
    if(token.endsWith('('))add(functionTitles[i],token.slice(0,-1),'Argument',i>=23?'2+3*I':'X','Enclose the argument in parentheses. Angles are in radians.');
});
add('Entire exponential integral','EIN','Argument','X','Use WINDOW on page 4. Ein(0) = 0 and its derivative at 0 is 1.');
add('Trig power reduction','INT','Integrand','2*X*SIN(X^2)^7','The factor 2X is the derivative of X². Substitute X² before reducing the power.');
add('Beta integral for trig powers','INT','Integrand|Lower bound|Upper bound','SIN(X)^A*COS(X)^B:0:PI/2','Try different powers of sine and cosine.');
add('Singular radical endpoints','INT','Integrand|Lower bound|Upper bound','1/SQRT(X-A)/SQRT(B-X):A:B','Check both endpoints of the interval.');
add('Limit of a power','LIM','Function|Approach point','(1+SIN(A*X))^(B/X):0','Compare the behavior of the base and exponent.');
add('Second-order limit at infinity','LIM','Function|Approach point','COS(A/X)^(B*X^2):INF','Use INF for the approach point.');
add('Kummer integral','INT','Integrand','KUM(1:2:X)','The expression uses the confluent hypergeometric function.');
add('Removable singularity','INT','Integrand|Lower bound|Upper bound','(1-EXP(-X^2))/X:0:A','Check the limiting value at the lower bound.');
const palette=$('commands'),finder=$('findCommand');
let selected,inputs=[],choices=[],active=0,kept;
function previewFields(){
    if(!selected)return;
    const parts=inputs.map(x=>normalize(x.value));
    const missing=parts.some((s,i)=>!s&&!selected.names[i].includes('optional'));
    let invalid=missing?'Fill in the required fields.':'';
    while(parts.length>1&&!parts.at(-1))parts.pop();
    if(!invalid&&parts.some(s=>!s))invalid='Fill optional fields in order.';
    const count=parts.length,mat=selected.rows;
    if(!invalid&&selected.title==='Initial values'){
        if(/^[-+]?0(?:[.]0+)?$/.test(parts[0])&&count===6)invalid='Leave the last field blank for a first-order equation.';
        if(/^[-+]?([1-9]\d*|\d*[.]\d*[1-9]\d*)$/.test(parts[0])&&count===5)invalid='Enter Y′(0).';
    }
    const two=selected.title==='Boundary values',at=selected.title==='Initial values at s';
    if(!invalid&&(two||at)){
        const first=/^[-+]?0(?:[.]0+)?(?:\/[-+]?[1-9]\d*)?$/.test(parts[0]);
        if(two&&first)invalid='Use a second-order equation for boundary values.';
        if(at&&first&&count===7)invalid='Leave the last field blank for a first-order equation.';
        if(at&&!first&&count===6)invalid='Enter Y′(s).';
    }
    if(mat&&!invalid&&(count<2||parts.some(row=>row.split(':').length!==count||row.split(':').some(v=>!v))))invalid='The matrix must be square.';
    const hasOuterColon=s=>{let depth=0;for(const c of s){if(c==='(')depth++;if(c===')')depth--;if(c===':'&&!depth)return true}return false};
    if(!mat&&!invalid&&parts.some(hasOuterColon))invalid='Enter one argument per field. Separators are added automatically.';
    const body=(two||at)?parts.slice(0,4).join(':')+'::'+parts.slice(4).join(':'):parts.join(':');
    const raw=selected.code==='DEF'?selected.prefix+body+')':selected.wrap?selected.code+'('+body+')':selected.prefix+body;
    $('sample').textContent=raw;
    if(!invalid)invalid=parseKeys(raw).message||'';
    $('validation').textContent=invalid;
    $('runCommand').disabled=$('insertSample').disabled=!!invalid;
    return invalid?'':raw;
}
function choose(item){
    if(!item){
        $('options').hidden=true;
        selected=null;return;
    }
    $('options').hidden=false;
    selected=item;active=choices.findIndex(c=>c.item===item);
    for(const c of choices)c.button.setAttribute('aria-pressed',c.item===selected?'true':'false');
    $('itemName').textContent=item.title;
    $('keyRoute').textContent='Keys  '+item.route;
    $('explain').textContent=item.tip;
    $('fields').replaceChildren();
    $('fields').className=item.rows?'matrix':'';
    inputs=item.names.map((name,i)=>{
        const label=document.createElement('label'),box=document.createElement('input');
        label.textContent=name;
        box.type='text';box.value=item.initial[i];
        box.autocomplete='off';box.spellcheck=false;
        box.setAttribute('aria-label',name);
        box.addEventListener('input',previewFields);
        if(box.value.length>15||item.rows)label.className='wide';
        label.append(box);$('fields').append(label);
        return box;
    });
    $('fromEdit').hidden=!kept.raw.trim()||!!item.rows;
    previewFields();
}
function searchCommands(){
    const query=finder.value.toLowerCase().trim();
    $('commandList').replaceChildren();
    choices=[];
    for(const item of library){
        const text=(item.title+' '+item.code).toLowerCase();
        if(query&&!text.includes(query))continue;
        const b=document.createElement('button'),name=document.createElement('span'),key=document.createElement('code');
        name.textContent=item.title;key.textContent=item.code;
        b.append(name,key);
        b.dataset.command=item.code;
        b.addEventListener('click',()=>choose(item));
        $('commandList').append(b);
        choices.push({item,button:b});
    }
    if(!choices.length)$('commandList').textContent='No matching commands.';
    $('commandList').scrollTop=0;
    choose(choices[0]?.item);
}
function openCommands(){
    kept=snapshot();
    finder.value='';
    searchCommands();
    palette.showModal();
    finder.focus();
}
$('guide').addEventListener('click',openCommands);
$('closeCommands').addEventListener('click',()=>palette.close());
$('resetExample').addEventListener('click',()=>choose(selected));
$('fromEdit').addEventListener('click',()=>{
    const pos=selected.names.indexOf('Right side g(X)');
    const target=inputs[Math.max(pos,0)];
    target.value=kept.a!==kept.b?kept.raw.slice(kept.a,kept.b):kept.raw;
    previewFields();target.focus();target.select();
});
$('insertSample').addEventListener('click',()=>{
    const value=previewFields();
    if(!value)return;
    palette.close();
    if(mem[labels.HELPOPEN])advance(keys.clear);
    if(hasDraft())savePrevious();
    draftAt(value);
    guideSuggestion={expr:value,action:selected.action};
    field.focus();
});
$('builder').addEventListener('submit',event=>{
    event.preventDefault();
    const value=previewFields();
    if(value&&scan(value,selected.action))palette.close();
    else if(value)$('validation').textContent=warn.textContent;
});
finder.addEventListener('input',searchCommands);
finder.addEventListener('keydown',event=>{
    if(!choices.length||event.isComposing)return;
    if(event.key==='Enter'){
        event.preventDefault();
        inputs[0]?.focus();inputs[0]?.select();return;
    }
    if(!['ArrowUp','ArrowDown'].includes(event.key))return;
    event.preventDefault();
    const next=choices[(active+(event.key==='ArrowUp'?-1:1)+choices.length)%choices.length];
    choose(next.item);next.button.scrollIntoView({block:'nearest'});
});
