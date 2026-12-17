#include "shared.inc"
#include "eqstate.inc"
#include "numstate.inc"
#include "odstate.inc"
#define NEW_INTEGRAL 1
.org mathSlot
    jp xcMain
    jp tNo
    jp xcExtra
    jp xcDiff
#include "recipes.inc"
#include "polyvec.inc"
#include "xnames.inc"
xcMain:
    ld (oldsp),sp
    ld sp,stacktop
    call clearRows
    ld a,(special)
    cp 48
    jp z,xcDefinite
    cp nrDiffBank
    jp z,xcDerivativeAt
    ld a,(varFlags)
    or a
    jp nz,xcMulti
    ld hl,xcSet
    ld de,tags
    jp eachCard
xcSet: .dw tValue,xcZero,xcD,xcI
#include "xprint.inc"
xcMulti:
    ld a,'F'
    call tag
    ld hl,tValue
    call card
    ld a,'X'
    call xcPartial
    ld a,(varFlags)
    bit 0,a
    ld a,'Y'
    call nz,xcPartial
    ld a,(varFlags)
    bit 1,a
    ld a,'A'
    call nz,xcPartial
    jp doneEngine
xcPartial:
    ld (diffVar),a
    push af
    ld a,'D'
    call put
    pop af
    call tag
    ld hl,xcD
    jp card
xcInit:
    ld a,(tMark)
    ld (tCount),a
    ld a,4
    ld (wRhs),a
    ld a,'n'
    ld bc,0
    call tIntern
    ld (pE),a
    ld a,(tRoot)
    ret
xcD:
    ld a,(base+66)
    or a
    jr z,xcVariableD
    xor a
    jp tOutput
xcVariableD:
    call xcInit
    call tDiff
    jp tOutput
xcZero:
    ld a,(eiStatus)
    bit 7,a
    jp nz,xcEquation
    cp 2
    jp z,noRoots
    call xcInit
    or a
    jp z,allRoots
    call tGet
    jp z,noRoots
    cp 'n'
    jp z,noRoots
    cp $83
    jp z,noRoots
    cp $80
    jr z,xcAtOne
    cp $86
    jr z,xcAtOne
    ld hl,xcOrigin
    ld d,a
xcOriginTry:
    ld a,(hl)
    inc hl
    or a
    jp z,tNo
    cp d
    jr nz,xcOriginTry
    xor a
    jr xcAt
xcAtOne:
    ld a,1
xcAt:
    ld (pF),a
    ld a,b
    call pvParse
    call pvDegree
    cp 1
    jp nz,tNo
    ld a,(pvA)
    ld (pA),a
    ld a,(pvA+1)
    ld (pB),a
    ld hl,xcRoot
    call pRun
    jp tOutput
xcRoot: .db "FA-B/~",0
xcOrigin: .db "abxlmduw",$81,$82,$84,$85,$87,0

; Release temporary nodes before the next card. The count restored
; here is the cut-off for derivative and integration, not for the
; two roots about to be printed.
xcEquation:
    ld b,a
    xor a
    ld (eiStatus),a
    ld a,(eiOriginal)
    ld (tMark),a
    bit 0,b
    jp nz,noRoots
    ld a,(eiInner)
    call pvParse
    call pvDegree
    cp 1
    jp nz,tNo
    ld hl,(pvA)
    ld (pA),hl
    ld a,(eiTarget)
    call xcOne
    ld a,(eiPair)
    or a
    ret z
    ld a,','
    call put
    ld a,(eiTarget)
    ld c,a
    ld b,0
    ld a,'-'
    call tMake
xcOne:
    ld (pF),a
    ld hl,xcExpression
    call pRun
    call wFold
    jp tOutput
xcExpression: .db "FA-B/",0

; Ordinary tDiff sends only the new unary nodes here. Compute the
; child's derivative first so arbitrary nesting reuses just one frame
; of recipe slots. Derivatives are local on the real regular domain.
xcDiff:
    cp 'i'
    jr z,xcConst
    cp 'n'
    jr z,xcConst
    push af
    push bc
    ld a,b
    call tDiff
    pop bc
    ld (pD),a
    ld a,b
    ld (pA),a
    pop af
    push af
    call tIntern
    ld (pB),a
    pop af
    ld hl,xcDT
    jp xcRule
xcConst:
    xor a
    ret
xcRule:
    ld d,a
xcLookup:
    ld a,(hl)
    inc hl
    or a
    jp z,tNo
    cp d
    jp z,pRun
    call xSkip
    jr xcLookup
#include "xdtable.inc"
xcI:
    ; On an unsupported primitive use the original DAG. A domain or
    ; range diagnostic by a specific rule has priority over the retry.
    ld hl,xcDirect
    call protect
    ret nc
    ld de,unknown
    or a
    sbc hl,de
    add hl,de
    jp nz,puts
    ld a,42
    ld (oiCaller),a
    ld a,oiExpandBank
    ld (nextBank),a
    jp doneEngine
xcDirect:
    call xcInit
    ld hl,base+66
    bit 0,(hl)
    jr nz,xcConstantI
    bit 1,(hl)
    jr nz,xcConstantI
    call xcInt
    jr xcOut
xcConstantI:
    or a
    jr z,xcIntegrationC
    ld b,a
    ld c,4
    ld a,'*'
    call tMake
xcOut:
    call tOutput
    call plusSign
xcIntegrationC:
    ld a,'C'
    jp put
xcInt:
    push af
    call xcContainsX
    pop bc
    ld a,b
    jr nz,xcDepends
    ld c,4
    ld a,'*'
    jp tMake
xcDepends:
    call tSafe
    push af
    call tGet
    jp z,xcTimesX
    cp 'n'
    jp z,xcTimesX
    cp 'i'
    jp z,xcTimesX
    cp 'X'
    jp z,xcMonomial
    cp '+'
    jr z,xcSum
    cp '-'
    jr z,xcSum
    cp '*'
    jr z,xcProduct
    cp '/'
    jp z,xcFraction
    cp '^'
    jp z,xcPower
    pop de
    push af
    push bc
    push de
    ld a,b
    call xcSlope
    ld (pD),a
    pop de
    pop bc
    pop af
    call xcPrimitive
    ld b,a
    ld a,(pD)
    ld c,a
    ld a,'/'
    jp tMake
xcSum:
    pop de
    push af
    push bc
    ld a,b
    call xcInt
    pop bc
    push af
    ld a,c
    call xcInt
    pop bc
    ld c,a
    pop af
    jp tMake
xcProduct:
    pop af
    call xcPeel
    ld b,a
    ld a,(xcScale)
    push af
    ld a,b
    push af
    call tGet
    cp '*'
    jr nz,xcStripped
    pop af
    call xcPair
    jr xcRestore
xcStripped:
    pop af
    call xcInt
xcRestore:
    pop bc
    ld c,a
    ld a,'*'
    jp tMake
xcPair:
    push bc
    ld a,b
    call xcContainsX
    pop bc
    jr z,xcConstantLeft
    push bc
    ld a,c
    call xcContainsX
    pop bc
    jr nz,xcTrySubst
    ld a,b
    ld b,c
    ld c,a
xcConstantLeft:
    push bc
    ld a,c
    call xcInt
    pop bc
    ld c,a
    ld a,'*'
    jp tMake
xcTrySubst:
    push bc
    call xcCheck
    pop bc
    jr z,xcHasSubst
    ld a,b
    ld b,c
    ld c,a
    push bc
    call xcCheck
    pop bc
    jp nz,tNo
xcHasSubst:
    push bc
    ld a,c
    call tGet
    pop de
    ld d,e
    call xcPrimitive
    ld b,a
    ld a,(xcScale)
    ld c,a
    ld a,'/'
    jp tMake
xcCheck:
    push bc
    ld a,c
    call tGet
    jr z,xcNo
    cp '^'
    jr z,xcNo
    cp 9
    jr c,xcCheckFn
    cp 'a'
    jr c,xcNo
xcCheckFn:
    ld a,b
    call tDiff
    or a
    jr z,xcNo
    call xcPeel
    pop bc
    cp b
    ret
xcNo:
    pop bc
    xor a
    inc a
    ret
xcPrimitive:
    ld hl,pA
    ld (hl),b
    inc hl
    ld (hl),d
    ld hl,xcIT
    jp xcRule
xcFraction:
    pop de
    push bc
    ld a,c
    call xcContainsX
    pop bc
    jp nz,tNo
    push bc
    ld a,b
    call xcInt
    pop bc
    ld b,a
    ld a,'/'
    jp tMake
xcMonomial:
    pop af
    ld hl,xcX2
    jp pRun
xcTimesX:
    pop bc
    ld c,4
    ld a,'*'
    jp tMake
xcPower:
    pop af
    push bc
    ld a,c
    call tGet
    jp nz,tNo
    inc bc
    bit 7,b
    jp nz,tNo
    call tConst
    pop bc
    ld (pB),a
    ld a,b
    ld (pA),a
    call xcSlope
    ld (pD),a
    ld hl,xcPow
    jp pRun
xcX2: .db "42^2/",0
xcPow: .db "AB^BD*/",0
xcIT:
    .db 1,"0A",2,"-",0,2,"A",1,0
    .db 3,"0A",2,8,"-",0,4,"AB1-*",0,5,"B",0
    .db 6,"2A*B*3/",0,7,"A",8,0,8,"AB1-*",0
    .db 'a',"AB*1A2^+",4,"2/-",0
    .db 'b',"AB*1A2^-",6,"+",0
    .db $80,"AB*1A2^-",6,"-",0
    .db $81,"AB*2/",0
    .db $82,"A",$83,0,$83,"A",$82,0,$84,"A",$83,4,0
    .db $85,"AB*1A2^+",6,"-",0
    .db $86,"AB*A2^1-",6,"-",0
    .db $87,"AB*1A2^-",4,"2/+",0
    .db 'x',"B",5,"B2^B-1+*",0
    .db 'l',"AB*0A2^-",5,"E",6,"/+",0
    .db 'm',"AB*A2^",5,"E",6,"/-",0
    .db 'c',"AB*A",5,"-",0
    .db 'd',"AB*A",2,"+",0
    .db 'e',"AB*A",1,"-",0
    .db 'o',"AB*EA2^*2/",2,"E/+",0
    .db 'p',"AB*EA2^*2/",1,"E/-",0
    .db 'u',"A",$81,0
    .db 'w',"AB*1A-",4,"1A-*-A-",0
    .db 0

; Pull rational factors into an independent scalar for a substitution.
; Compare both symbolic cores, then divide by the exact derivative scale.
xcScale = pSlots+25
xcCore = pSlots+24
xcPeel:
    push af
    ld a,1
    ld (xcCore),a
    ld (xcScale),a
    pop af
    call xcTake
    ld a,(xcCore)
    ret
xcTake:
    call tSafe
    push af
    call tGet
    jr z,xcNumeric
    cp '*'
    jr z,xcPeelBoth
    cp '-'
    jr z,xcPeelSign
    cp '/'
    jr nz,xcOpaque
    push bc
    ld a,c
    call tGet
    pop bc
    jr nz,xcOpaque
    pop af
    push bc
    ld a,(xcScale)
    ld b,a
    ld a,'/'
    call pvBinary
    ld (xcScale),a
    pop bc
    ld a,b
    jr xcTake
xcPeelSign:
    inc b
    dec b
    jr nz,xcOpaque
    pop af
    push bc
    ld a,(xcScale)
    ld c,a
    ld a,'-'
    call pvBinary
    ld (xcScale),a
    pop bc
    ld a,c
    jr xcTake
xcPeelBoth:
    pop af
    push bc
    ld a,b
    call xcTake
    pop bc
    ld a,c
    jr xcTake
xcOpaque:
    pop bc
    ld c,b
    ld a,(xcCore)
    ld b,a
    ld a,'*'
    call tMake
    ld (xcCore),a
    ret
xcNumeric:
    pop bc
    ld a,(xcScale)
    ld c,a
    ld a,'*'
    call pvBinary
    ld (xcScale),a
    ret

; A zero derivative does not certify constancy for SIGN or an
; expression with excluded points. Inspect the variables themselves.
xcContainsX:
    call tSafe
    call tGet
    ret z
    cp 'X'
    jr z,xcYesX
    push bc
    ld a,b
    call xcContainsX
    pop bc
    ret nz
    ld a,c
    jr xcContainsX
xcYesX:
    or a
    ret
xcSlope:
    call tDiff
    or a
    jp z,tNo
    push af
    call xcNonzero
    pop af
    ret
xcNonzero:
    call tSafe
    push af
    call tGet
    cp 'n'
    jr z,xcGood
    cp '*'
    jr z,xcFactors
    cp '/'
    jr z,xcFactors
    pop af
    call pNumber
    or a
    ret nz
    jp tNo
xcFactors:
    pop de
    push bc
    ld a,b
    call xcNonzero
    pop bc
    ld a,c
    jr xcNonzero
xcGood:
    pop af
    ret
xcDefinite:
    ld a,42
    ld (special),a
    xor a
    ld (base+66),a
    ld hl,xcDefInt
    call protect
    jr c,xcUnsolved
    ld (base+59),a  ; uSum
    ld a,29
    ld (nextBank),a
    jp doneEngine
xcDefInt:
    call xcInit
    jp xcInt
xcUnsolved:
    ld hl,xcNoPrimitive
    call puts
    call newline
    ld a,16
    ld (special),a
    jp doneEngine
xcNoPrimitive: .db "INT=NO CLOSED FORM",0

xcDerivativeAt:
    ld a,42
    ld (special),a
    ld hl,endout
    ld (outptr),hl
    ld hl,xcNumericD
    call protect
    jr nc,xcHaveD
    ld a,255
xcHaveD:
    ld (nrDerivative),a
    ld a,nrBank
    ld (nextBank),a
    jp doneEngine
xcNumericD:
    call xcInit
    jp tDiff
