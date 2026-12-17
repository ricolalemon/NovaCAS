; A translated even quartic Y^4+B Y^2+C with numerator
; D+E Y+F Y^2+G Y^3. All coefficients here are genuine nodes.
; For 4C>B^2 use the conjugate pair Y^2 +/- JY+A, where
; A=sqrt(C), J=sqrt(2A-B), K=sqrt(2A+B).
wRhs = lcd+339
pSlots = lcd+340
rbShift = pSlots+7
rbDiscriminant = pSlots+8
rbJ = pSlots+9
rbK = pSlots+10
rbP = pSlots+15
rbQ = pSlots+16
rbS = pSlots+18
rbR = pSlots+17
rbSign = pSlots+26
rbWeight = pSlots+27
rbNumerator = pSlots+28
rbDivisor = pSlots+29
rbIndex = pSlots+30
rbTag = pSlots+31
rbSide = pSlots+32
rbPlus = pSlots+33
rbMinus = pSlots+34
rbQuartic:
    ld a,4
    ld (wRhs),a
    push ix
    pop hl
    call raLoad
    ld a,h
    ld (rbMinus),a
    call mkRational
    ld (pSlots+2),a
    ld l,(ix+4)
    ld h,(ix+5)
    ld e,(ix+6)
    ld d,(ix+7)
    ld a,h
    ld (rbPlus),a
    call mkRational
    ld (pSlots+1),a
    ld b,4
    ld de,8
    add ix,de
    ld hl,pSlots+3
rbCoefs:
    push bc
    push hl
    push ix
    pop hl
    call raLoad
    call mkRational
    pop hl
    ld (hl),a
    inc hl
    ld de,4
    add ix,de
    pop bc
    djnz rbCoefs
    push ix
    pop hl
    call raLoad
    call raShift
    ld (rbShift),a
    ld de,4
    add ix,de
    push ix
    pop hl
    call raLoad
    bit 7,h
    jp z,rbDirect
    ld a,(pSlots+2)
    call rbSqrt
    ld (pSlots),a
    ld hl,rbFactor
    call pRun
    push hl
    call rbSqrt
    ld (rbJ),a
    pop hl
    call pRun
    push hl
    call rbSqrt
    ld (rbK),a
    pop hl
    ld de,pSlots+11
    ld b,6
rbBuild:
    push bc
    push de
    call pRun
    pop de
    pop bc
    ld (de),a
    inc de
    djnz rbBuild
    ld hl,rbConjugate
    call rbLog
    call rbLog
    call rbAtan
    jp rbAtan
rbFactor:
    .db "2A*B-~",0,"2A*B+~",0
    ; L=D/A; M=(L-F)/J; N=(GB-2E)/J; O=L+F
    .db "DA/~",0,"LF-J/~",0,"GB*2E*-J/~",0,"LF+~",0
    .db "H2^JH*+A+",0,"H2^JH*-A+",0
rbConjugate:
    .db "GM+~",0,"P",4,0,"22*~",0
    .db "GM-~",0,"Q",4,0,"22*~",0
    .db "ON+~",0,"2H*J+K/a",0,"2K*~",0
    .db "ON-~",0,"2H*J-K/a",0,"2K*~",0

; Positive discriminant: (Y^2+P)(Y^2+Q), Q-P=sqrt(B^2-4C).
rbDirect:
    call mkRational
    call rbSqrt
    ld (rbDiscriminant),a
    ld hl,rbBoth
    call pRun
    ld (rbP),a
    call pRun
    ld (rbQ),a
    ld a,(rbMinus)
    bit 7,a
    jr z,rbSameSign
    ld a,128
    ld (rbMinus),a
    xor a
    ld (rbPlus),a
    jr rbLeft
rbSameSign:
    ld a,(rbPlus)
    ld (rbMinus),a
rbLeft:
    ld hl,rbFirst
    call rbPair
    ld hl,rbSecond
    ld a,(rbPlus)
    ld (rbMinus),a
rbPair:
    call pRun
    ld (rbS),a
    call pRun
    ld (pSlots+19),a
    call pRun
    ld (pSlots+20),a
    ld a,(rbMinus)
    bit 7,a
    ld a,(rbS)
    jr z,rbPosRoot
    call mkNegate
    call rbSqrt
    ld (rbR),a
    ld hl,rbNegQuad
    call rbLog
    jp rbLog
rbPosRoot:
    call rbSqrt
    ld (rbR),a
    ld hl,rbPosQuad
    call rbLog
    jp rbAtan
rbBoth: .db "BI-2/~",0,"BI+2/~",0
rbFirst: .db "P",0,"EGP*-I/~",0,"DFP*-I/~",0
rbSecond: .db "Q",0,"GQ*E-I/~",0,"FQ*D-I/~",0
rbNegQuad:
    .db "T",0,"H2^S+",8,0,"2",0
    .db "U",0,"HR-HR+/",8,0,"2R*~",0
rbPosQuad:
    .db "T",0,"H2^S+",4,0,"2",0
    .db "U",0,"HR/a",0,"R",0
rbSqrt:
    push af
    call wEval
    jr c,rbRootExpr
    pop af
    bit 7,h
    jp nz,tNo
    push de
    call raRootInt
    pop hl
    push af
    call raRootInt
    pop bc
    jp mkOver
rbRootExpr:
    pop af
    jp mkRoot
rbLog:
    xor a
    jr rbOne
rbAtan:
    ld a,1
rbOne:
    ld (rbTag),a
    call pRun
    ld (rbWeight),a
    call pRun
    ld (rbNumerator),a
    call pRun
    ld (rbDivisor),a
    push hl
    call rbAcc
    ld a,(rbTag)
    or a
    jr z,rbReturn
    ld a,(riVia)
    cp riDefinite
    jr nz,rbReturn
    ld a,(dfPolicy)
    or a
    jr z,rbReturn
    ld a,(raSum)
    push af
    ld a,(raInfinity)
    ld (raSum),a
    call mkPi
    ld (rbNumerator),a
    ld a,(rbDivisor)
    ld b,2
    call mkTimes
    call wFold
    ld (rbDivisor),a
    call rbAcc
    ld a,(raSum)
    ld (raInfinity),a
    pop af
    ld (raSum),a
rbReturn:
    pop hl
    ret
; Pull a leading sign and a denominator out of the scalar.
rbAcc:
    xor a
    ld (raSign),a
    ld a,(rbDivisor)
    ld (raDen),a
    ld a,(rbWeight)
rbUnpack:
    or a
    ret z
    push af
    call tGet
    cp '-'
    jr nz,rbCheckDiv
    inc b
    dec b
    jr nz,rbScalar
    pop af
    ld a,(raSign)
    xor 128
    ld (raSign),a
    ld a,c
    jr rbUnpack
rbCheckDiv:
    cp '/'
    jr nz,rbScalar
    pop af
    push bc
    ld b,c
    ld a,(raDen)
    call mkTimes
    call wFold
    ld (raDen),a
    pop bc
    ld a,b
    jr rbUnpack
rbScalar:
    pop bc
    ld a,(rbNumerator)
    call mkTimes
    ld b,a
    ld a,(raDen)
    call mkOver
    jp raSigned
pNumber:
    jp wFold
#include "postfix.inc"
#include "eval.inc"
