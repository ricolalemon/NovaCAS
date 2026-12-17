; For f(k)=p(k) r^k, solve Q(k)-r Q(k+1)=p(k) by descending
; coefficients. Then G(k)=r^k Q(k) has G(k)-G(k+1)=f(k).
#include "shared.inc"
#include "opstate.inc"
#include "geomstate.inc"
#define INVERTER 1
.org mathSlot
    jp gsMain
    jp syntaxError
    jp syntaxError
gsMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld a,(sqType)
    dec a
    ld a,sqBigBank
    jp z,gsNext
    call clearRows
    ld hl,0
    ld (attempt),hl
    ld (firsterr),hl
    ld a,4
    ld (wRhs),a
    ld a,(tMark)
    ld (tCount),a
    ld a,(opID)
    or a
    jr nz,gsMiss
    ld hl,gsCompute
    call protect
    jp nc,doneEngine
gsMiss:
    ld a,gsNextBank
gsNext:
    ld (nextBank),a
    jp doneEngine
gsCompute:
    xor a
    ld (gsBase),a
    ld (gsFlip),a
    ld a,(sqRaw)
    call gsPeel
    ld (gsP),a
    ld a,(gsBase)
    or a
    jp z,tNo
    ld a,(gsExp)
    call pvParse
    call pvDegree
    cp 1
    jp nz,tNo
    ld a,(pvA+1)
    call gsInteger
    ld (gsStep),hl
    ld a,(pvA)
    call gsInteger
    ld (gsOffset),hl
    ld a,(gsP)
    call pvParse
    call pvDegree
    cp 255
    jp z,tNo
    ld (gsDegree),a
    ld a,(gsBase)
    call wEval
    jp c,gsParameter
    ld a,(sqLKind)
    or a
    jr nz,gsNormal
    ld a,(sqHKind)
    cp 5
    jp z,gsLong
gsNormal:
    ld a,(gsBase)
    ld hl,(gsStep)
    call gsPower
    call mkRational
    ld (gsRatio),a
    ld a,(gsBase)
    ld hl,(gsOffset)
    call gsPower
    call mkRational
    ld (gsScale),a
    ld a,(gsRatio)
    call wEval
    ld a,(sqHKind)
    cp 5
    jr nz,gsFinite
    call absolute
    or a
    sbc hl,de
    jr c,gsConverges
    ld a,1
    ld (gsJ),a
    jr gsView
gsFinite:
    or a
    sbc hl,de
    jp z,tNo
gsConverges:
    call gsRecur
    xor a
    ld (gsJ),a
    jr gsView
gsParameter:
    ld a,(gsDegree)
    or a
    jp nz,tNo
    ld a,(gsBase)
    call tGet
    cp 'Y'
    jr z,gsValid
    cp 'A'
    jp nz,tNo
gsValid:
    ld hl,(gsOffset)
    ld a,h
    or l
    jp nz,tNo
    ld hl,(gsStep)
    dec hl
    ld a,h
    or l
    jp nz,tNo
    ld a,(pvA)
    ld (gsP),a
    ld a,2
    ld (gsJ),a
gsView:
    ld a,gsViewBank
    ld (nextBank),a
    ret
gsInteger:
    call wEval
    jp c,tNo
    dec de
    ld a,d
    or e
    jp nz,tNo
    ld a,(gsDivide)
    or a
    ret z
    jp negative
; Peel one exponential factor from products or quotients only.
gsPeel:
    call tSafe
    push af
    call tGet
    cp '^'
    jr z,gsTry
    cp '*'
    jr z,gsPair
    cp '/'
    jr z,gsPair
    cp '-'
    jr nz,gsKeep
    inc b
    dec b
    jr nz,gsKeep
gsPair:
    pop hl
    push af
    push bc
    ld a,b
    call gsPeel
    pop bc
    pop de
    ld b,a
    push de
    push bc
    ld a,d
    cp '/'
    call z,gsNegExponent
    ld a,c
    call gsPeel
    pop bc
    ld c,a
    pop af
    push af
    cp '/'
    call z,gsNegExponent
    pop af
    jp tMake
gsNegExponent:
    ld a,(gsFlip)
    xor 1
    ld (gsFlip),a
    ret
gsTry:
    push bc
    ld a,c
    call wEval
    pop bc
    jr nc,gsKeep
    ld a,(gsBase)
    or a
    jp nz,tNo
    ld a,b
    ld (gsBase),a
    ld a,c
    ld (gsExp),a
    ld a,(gsFlip)
    ld (gsDivide),a
    pop af
    ld a,1
    ret
gsKeep:
    pop af
    ret
gsRecur:
    ld a,(gsDegree)
gsRow:
    ld (gsI),a
    ld hl,pvA
    call pvIndex
    ld a,(hl)
    call wEval
    jp c,tNo
    call fKeep
    ld a,(gsScale)
    call wEvalKeep
    call fTimes
    call mkRational
    push af
    ld a,(gsI)
    ld hl,gsSource
    call pvIndex
    pop af
    ld (hl),a
    ; S = sum_{j>i} C(j,i) Q_j.
    ld hl,0
    ld de,1
    ld a,(gsI)
gsHigher:
    inc a
    ld (gsJ),a
    ld b,a
    ld a,(gsDegree)
    cp b
    jr c,gsRowDone
    push hl
    push de
    ld a,b
    ld hl,gsQ
    call pvIndex
    ld a,(hl)
    call wEval
    call fKeep
    ld a,(gsJ)
    add a,a
    add a,a
    add a,a
    ld b,a
    ld a,(gsI)
    add a,b
    ld hl,gsChoose
    call pvIndex
    ld l,(hl)
    ld h,0
    ld de,1
    call fTimes
    call fKeep
    pop de
    pop hl
    call fPlus
    ld a,(gsJ)
    jr gsHigher
gsRowDone:
    call fKeep
    ld a,(gsRatio)
    call wEvalKeep
    call fTimes
    call fKeep
    ld a,(gsI)
    ld hl,gsSource
    call pvIndex
    ld a,(hl)
    call wEvalKeep
    call fPlus
    push hl
    push de
    ld a,(gsRatio)
    call wEval
    call negative
    push de
    call add16
    pop de
    ex de,hl
    call fNormalize
    call fKeep
    pop de
    pop hl
    call fTimes
    call mkRational
    ld b,a
    ld a,(gsI)
    ld hl,gsQ
    call pvIndex
    ld (hl),b
    ld a,(gsI)
    dec a
    jp p,gsRow
    ret
wEvalKeep:
    ld hl,(fLeft)
    push hl
    ld hl,(fBelow)
    push hl
    call wEval
    jp c,tNo
    pop bc
    ld (fBelow),bc
    pop bc
    ld (fLeft),bc
    ret
gsChoose:
    .db 1,0,0,0,0,0,0,0, 1,1,0,0,0,0,0,0
    .db 1,2,1,0,0,0,0,0, 1,3,3,1,0,0,0,0
    .db 1,4,6,4,1,0,0,0, 1,5,10,10,5,1,0,0
    .db 1,6,15,20,15,6,1,0, 1,7,21,35,35,21,7,1
pNumber:
    push af
    call wEval
    jp c,tNo
    pop af
    jp wFold
#include "eval.inc"
#define FORMAL_MOMENT 1
#include "polyvec.inc"
#include "construct.inc"
#include "geopower.inc"

#include "geomargs.inc"
; Test convergence on the base and signed exponent step. Multiplying
; by a nonzero polynomial changes no geometric convergence threshold.
gsLong:
    ld (lcd+432),hl
    ld (lcd+434),de
    ld a,h
    or l
    jp z,badDiv
    call absolute
    or a
    sbc hl,de
    jr z,gsInfinite
    ld hl,(gsStep)
    bit 7,h
    jr z,gsPositiveStep
    ccf
gsPositiveStep:
    jr nc,gsInfinite
    xor a
gsConvert:
    ld (gsI),a
    ld hl,pvA
    call pvIndex
    ld a,(hl)
    call wEval
    jp c,tNo
    push de
    push hl
    ld a,(gsI)
    add a,a
    add a,a
    ld hl,lcd+400
    call pvIndex
    pop bc
    ld (hl),c
    inc hl
    ld (hl),b
    inc hl
    pop bc
    ld (hl),c
    inc hl
    ld (hl),b
    ld a,(gsI)
    ld hl,gsDegree
    cp (hl)
    jr z,gsSendLong
    inc a
    jr gsConvert
gsSendLong:
    ld hl,(sqIndex)
    ld de,(gsStep)
    call mul16
    ld de,(gsOffset)
    call add16
    ld (gbExpo),hl
    ld hl,lcd+400
    ld de,gbCoeffs
    ld bc,36
    ldir
    ld hl,(gsStep)
    ld (gbStep),hl
    ld a,(gsDegree)
    ld (gbDegree),a
    ld hl,gsChoose
    ld de,gbChoose
    ld bc,64
    ldir
    ld a,gbBank
    ld (nextBank),a
    ret
gsInfinite:
    ld a,1
    ld (gsJ),a
    jp gsView
