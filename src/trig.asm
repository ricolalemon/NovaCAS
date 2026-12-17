; Real reductions for powers, products and reciprocal powers at any
; certified rational affine phase. Also handles products of unequal
; frequencies, including zero difference and negative slopes.
#include "shared.inc"
#include "change.inc"
#define NEW_INTEGRAL 1
.org mathSlot
    jp trMain
    jp tNo
    jp tNo
#include "recipes.inc"
#include "late.inc"
trM = pSlots+20
trN = pSlots+21
trT = pSlots+22
trMode = pSlots+23
trSin = pSlots+7
trCos = pSlots+8
trTan = pSlots+9
trK = pSlots+10
trL = pSlots+11
trTotal = pSlots+12
trPrev = pSlots+13
trAmp = pSlots+14
trFirst = pSlots+15
trOther = pSlots+16
trF1 = pSlots+17
trF2 = pSlots+18
trMain:
    ld (oldsp),sp
    ld sp,stacktop
    call lateEnter
    ld hl,trReduce
    call protect
    jp nc,lateSuccess
    call lateEnter
    ld hl,trTwoWaves
    call protect
    jp nc,lateSuccess
    call lateEnter
    ld hl,trBasePower
    call protect
    jp nc,lateSuccess
    ld a,34
    jp lateNext
; Constant positive base raised to an affine exponent. Preserve the
; input base symbolically instead of converting a^u to exp(ln(a)*u).
trBasePower:
    ld a,(uTerm)
    ld (pF),a
    call tGet
    cp '^'
    jp nz,tNo
    push bc
    ld a,c
    call pSlope
    ld (pD),a
    pop bc
    ld a,b
    call pNumber
    or a
    jp z,tNo
    cp 1
    ld (pA),a
    ld a,4
    ret z
    ld a,(pA)
    call wEval
    bit 7,h
    jp nz,tNo
    ld a,(pD)
    call wEval
    bit 7,h
    ld hl,trBaseRule
    jp z,pRun
    ld hl,trAbsSlope
    call pRun
    ld (pD),a
    ld hl,trNegativeRule
    jp pRun
trBaseRule: .db "FDA",4,"*/",0
trNegativeRule: .db "0FDA",4,"*/-",0
trAbsSlope: .db "0D-~",0
trReduce:
    xor a
    ld (pA),a
    ld (trM),a
    ld (trN),a
    ld (trT),a
    ld (trMode),a
    inc a
    ld (trAmp),a
    ld a,(uTerm)
    call trFactor
    ld a,(pA)
    or a
    jp z,tNo
    call pSlope
    ld (pD),a
    ld hl,trS
    call pRun
    ld (trSin),a
    ld hl,trC
    call pRun
    ld (trCos),a
    ld hl,trTg
    call pRun
    ld (trTan),a
    call trIntegral
    ld (trPrev),a
    ld hl,trFinish
    jp pRun
trS: .db "A",1,0
trC: .db "A",2,0
trTg: .db "A",3,0
trFinish: .db "ON*D/",0

; Collect exponents independently of product order. A quotient
; reverses the sign of the exponents on its right side only.
trFactor:
    call tSafe
    push af
    call tGet
    jr z,trLiteral
    pop de
    cp '*'
    jr z,trMul
    cp '/'
    jr z,trDiv
    cp 7
    jr z,trInv
    cp '-'
    jr nz,trMaybePower
    inc b
    dec b
    jp nz,tNo
    push bc
    ld a,(trAmp)
    ld c,a
    ld a,'-'
    call tMake
    ld (trAmp),a
    pop bc
    ld a,c
    jr trFactor
trMul:
    push bc
    ld a,b
    call trFactor
    pop bc
    ld a,c
    jr trFactor
trDiv:
    push bc
    ld a,b
    call trFactor
    pop bc
    ld b,c
trInv:
    call trFlip
    ld a,b
    call trFactor
trFlip:
    ld a,(trMode)
    xor 1
    ld (trMode),a
    ret
trLiteral:
    pop bc
    ld c,b
    ld a,(trAmp)
    ld b,a
    ld a,(trMode)
    or a
    ld a,'*'
    jr z,trScale
    ld a,'/'
trScale:
    call tMake
    call pNumber
    ld (trAmp),a
    ret
trMaybePower:
    ld d,1
    cp '^'
    jr nz,trUnary
    push bc
    ld a,c
    call tGet
    jr z,trUnsigned
    cp '-'
    jp nz,tNo
    inc b
    dec b
    jp nz,tNo
    ld a,c
    call tGet
    jp nz,tNo
    call trExponent
    neg
    jr trPower
trUnsigned:
    call trExponent
trPower:
    pop bc
    push af
    ld a,b
    call tGet
    pop de
trUnary:
    cp 1
    jp c,tNo
    cp 4
    jp nc,tNo
    ld e,a
    ld a,(pA)
    or a
    jr z,trNew
    cp b
    jp nz,tNo
trNew:
    ld a,b
    ld (pA),a
    ld a,(trMode)
    or a
    ld a,d
    jr z,trAddPower
    neg
trAddPower:
    ld d,0
    ld hl,trM-1
    add hl,de
    add a,(hl)
    call trRange
    ld (hl),a
    ret
trRange:
    add a,16
    cp 33
    jp nc,tNo
    sub 16
    ret
trExponent:
    ld a,b
    or a
    jp nz,tNo
    ld a,c
    or a
    jp z,tNo
    cp 17
    jp nc,tNo
    ret
trIntegral:
    ld a,(trT)
    or a
    jr z,trPair
    ld b,a
    ld a,(trM)
    ld hl,trN
    or (hl)
    jr nz,trMixed
    bit 7,b
    jp z,trTangent
trMixed:
    ld a,(trM)
    add a,b
    call trRange
    ld (trM),a
    ld a,(trN)
    sub b
    call trRange
    ld (trN),a
; Reduce odd m first, then odd n. With both even, one power
; decreases strictly by two at each step.
trPair:
    call tSafe
    ld a,(trM)
    ld b,a
    ld a,(trN)
    ld c,a
    bit 7,b
    jr z,trCheckN
    ld a,b
    cp -1
    jp nz,trRaiseM
trCheckN:
    bit 7,c
    jr z,trNonnegativeN
    ld a,c
    cp -1
    jp nz,trRaiseN
    ld a,b
    cp -1
    ld hl,trBothInv
    jp z,pRun
    or a
    ld hl,trRecSec
    jp z,pRun
    dec a
    ld hl,trMinusLog
    jp z,pRun
    jr trLowerM
trNonnegativeN:
    bit 7,b
    jr z,trPositive
    ld a,c
    or a
    ld hl,trRecCsc
    jp z,pRun
    dec a
    ld hl,trPlusLog
    jp z,pRun
    jr trLowerN
trPositive:
    bit 0,b
    jr nz,trLowerM
    bit 0,c
    jr nz,trLowerN
    ld a,b
    or a
    jr nz,trLowerM
    ld a,c
    or a
    ld a,(pA)
    ret z
trLowerN:
    ld a,b
    inc a
    ld b,a
    dec c
    jr z,trN1
    ld hl,trN
    dec (hl)
    dec (hl)
    push bc
    call trPair
    pop bc
    ld (trPrev),a
    call trExponents
    ld hl,trCosStep
    jp pRun
trN1:
    ld a,b
    call trSmall
    ld (trK),a
    ld hl,trCosOne
    jp pRun
trLowerM:
    inc c
    dec b
    jr z,trM1
    ld hl,trM
    dec (hl)
    dec (hl)
    push bc
    call trPair
    pop bc
    ld (trPrev),a
    ld a,b
    ld b,c
    ld c,a
    call trExponents
    ld hl,trSinStep
    jp pRun
trM1:
    ld a,c
    call trSmall
    ld (trK),a
    ld hl,trSinOne
    jp pRun
; B holds the incremented exponent (K), C the decremented one (L).
trExponents:
    push bc
    ld a,b
    add a,c
    call trSmall
    ld (trTotal),a
    pop bc
    push bc
    ld a,b
    call trSmall
    ld (trK),a
    pop bc
    ld a,c
    call trSmall
    ld (trL),a
    ret
trSmall:
    or a
    jp p,trMagnitude
    neg
    call trMagnitude
    ld c,a
    ld b,0
    ld a,'-'
    jp tMake
trMagnitude:
    ld b,0
    ld c,a
    jp tConst
trSinStep: .db "LN*HL^IK^*-M/",0
trCosStep: .db "LN*HK^IL^*+M/",0
trCosOne: .db "HK^K/",0
trSinOne: .db "0IK^K/-",0
trTangent:
    call tSafe
    ld a,(trT)
    or a
    ld a,(pA)
    ret z
    ld a,(trT)
    dec a
    ld hl,trLogC
    jp z,pRun
    push af
    dec a
    ld (trT),a
    call trTangent
    ld (trPrev),a
    pop af
    call trSmall
    ld (trK),a
    ld hl,trTanStep
    jp pRun
trLogC: .db "0I",8,"-",0
trTanStep: .db "JK^K/N-",0
; For m<-1 or n<-1, solve the reduction formula in the other
; direction. Each step decreases |m|+|n| by two. Handle the log
; cases separately so no denominator can be zero.
trRaiseM:
    ld hl,trM
    ld de,trUpM
    jr trRaise
trRaiseN:
    ld hl,trN
    ld de,trUpN
trRaise:
    inc (hl)
    inc (hl)
    inc b
    inc c
    push de
    push bc
    ld a,b
    add a,c
    call nz,trPair
    pop bc
    ld (trPrev),a
    call trExponents
    pop hl
    jp pRun
trUpM: .db "MN*HK^IL^*+K/",0
trUpN: .db "MN*HK^IL^*-L/",0
trRecSec: .db "1H+I/",8,0
trRecCsc: .db "H1I+/",8,0
trBothInv: .db "HI/",8,0
trMinusLog: .db "0I",8,"-",0
trPlusLog: .db "H",8,0

; Product-to-sum. Integrate harmonics with zero slopes as constants,
; so equal frequencies need no division by zero.
trTwoWaves:
    ld a,(uTerm)
    call tGet
    cp '*'
    jp nz,tNo
    push bc
    ld a,b
    call trTrigOnly
    ld (trF1),a
    ld a,b
    ld (pA),a
    pop bc
    ld a,c
    call trTrigOnly
    ld (trF2),a
    ld a,b
    ld (pB),a
    ld a,(pA)
    call pSlope
    ld a,(pB)
    call pSlope
    ld a,(trF1)
    ld hl,trF2
    cp (hl)
    jr z,trBothSame
    ld a,2
    ld (trMode),a
    ld a,(trF1)
    cp 1
    jr z,trBoth
    ld hl,(pA)
    ld a,l
    ld l,h
    ld h,a
    ld (pA),hl
    jr trBoth
trBothSame:
    xor a
    ld (trMode),a
trBoth:
    ld hl,trDiff
    call trFrequency
    ld (trFirst),a
    ld hl,trSum
    call trFrequency
    ld (trOther),a
    ld a,(trMode)
    or a
    ld hl,trAdd
    jp nz,pRun
    ld a,(trF1)
    cp 2
    jp z,pRun
    ld hl,trMinus
    jp pRun
trTrigOnly:
    call tGet
    cp 1
    ret z
    cp 2
    ret z
    jp tNo
trFrequency:
    call pRun
    ld (pF),a
    call tDiff
    call pNumber
    ld (pD),a
    or a
    jr z,trDC
    ld a,(trMode)
    or a
    ld hl,trIntCos
    jp z,pRun
    ld hl,trIntSin
    jp pRun
trDC:
    ld a,(trMode)
    or a
    ld hl,trFixCos
    jp z,pRun
    ld hl,trFixSin
    jp pRun
trDiff: .db "AB-",0
trSum: .db "AB+",0
trIntSin: .db "0F",2,"-D/",0
trIntCos: .db "F",1,"D/",0
trFixSin: .db "F",1,"4*",0
trFixCos: .db "F",2,"4*",0
trAdd: .db "PQ+2/",0
trMinus: .db "PQ-2/",0
