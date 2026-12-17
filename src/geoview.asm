#include "shared.inc"
#include "opstate.inc"
#include "geomstate.inc"
#define INVERTER 1
gvTop = base+67
gvBottom = base+68
gvVariable = base+69
gvShift = base+70
.org mathSlot
    jp gvMain
    jp syntaxError
    jp syntaxError
gvMain:
    ld (oldsp),sp
    ld sp,stacktop
    call clearRows
    ld hl,gvCompute
    call protect
    jp nc,doneEngine
    call clearRows
    ld hl,unknown
    call puts
    call newline
    jp doneEngine
gvCompute:
    call seStart
    ld a,(gsJ)
    dec a
    jp z,seInf
    dec a
    jp z,gvParameter
    ld a,(sqLKind)
    or a
    jr nz,gvLetterLow
    ld hl,(sqIndex)
    call gvAt
    jr gvHaveLow
gvLetterLow:
    xor a
    ld (gvShift),a
    ld a,(sqLo)
    call gvForm
gvHaveLow:
    ld (gvBottom),a
    ld a,(sqHKind)
    cp 5
    ld a,(gvBottom)
    jp z,sePrint
    ld a,(sqHKind)
    or a
    jr nz,gvLetterHigh
    ld hl,(sqStop)
    inc hl
    ld a,h
    xor $80
    or l
    jp z,tNo
    call gvAt
    jr gvHaveHigh
gvLetterHigh:
    ld a,1
    ld (gvShift),a
    ld a,(sqHi)
    call gvForm
gvHaveHigh:
    ld hl,gvBottom
    ld b,(hl)
    call seMinus
    jp sePrint
; Horner evaluation at integer n. Perform cancellation in fractions.
gvAt:
    ld (gsStep),hl
    ld a,(gsDegree)
    ld hl,0
    ld de,1
gvHorner:
    ld (gsI),a
    call fKeep
    ld hl,(gsStep)
    ld de,1
    call fTimes
    push hl
    push de
    call gvCoefficient
    call wEval
    call fKeep
    pop de
    pop hl
    call fPlus
    ld a,(gsI)
    dec a
    jp p,gvHorner
    ld a,h
    or l
    ret z
    push hl
    push de
    ld a,(gsRatio)
    ld hl,(gsStep)
    call gsPower
    call fKeep
    pop de
    pop hl
    call fTimes
    jp mkRational
gvCoefficient:
    ld a,(gsI)
    ld e,a
    ld d,0
    ld hl,gsQ
    add hl,de
    ld a,(hl)
    ret
; Use Q(x+1)=(Q(x)-p(x))/r at the upper endpoint. The polynomial
; stays in x even when the geometric exponent needs x+1.
gvForm:
    ld (gvVariable),a
    ld a,(gsDegree)
    ld b,0
gvBuild:
    ld (gsI),a
    ld a,b
    ld hl,gvVariable
    ld b,(hl)
    call seTimes
    push af
    call gvCoefficient
    ld b,a
    ld a,(gvShift)
    or a
    ld a,b
    jr z,gvJoin
    ld hl,gsSource
    add hl,de
    ld c,(hl)
    ld a,'-'
    call tMake
    ld b,a
    ld a,(gsRatio)
    call mkOver
    call wFold
gvJoin:
    pop bc
    call sePlus
    ld b,a
    ld a,(gsI)
    dec a
    jp p,gvBuild
    push bc
    ld a,(gvShift)
    or a
    ld a,(gvVariable)
    call nz,seInc
    ld hl,gsRatio
    ld b,(hl)
    call sePower
    ld b,a
    pop af
    jp seTimes
gvParameter:
    ld a,(sqLo)
    ld hl,gsBase
    ld b,(hl)
    call sePower
    ld (gvBottom),a
    ld a,(sqHKind)
    cp 5
    ld a,(gvBottom)
    jr z,gvNumerator
    ld a,(sqHi)
    call seInc
    ld (gvTop),a
    ld hl,gsBase
    ld b,(hl)
    call sePower
    ld hl,gvBottom
    ld b,(hl)
    call seMinus
gvNumerator:
    ld hl,gsP
    ld b,(hl)
    call seTimes
    push af
    ld b,1
    ld a,(gsBase)
    call seMinus
    pop bc
    call mkOver
    call sePrint
    ld a,(sqLKind)
    or a
    jr nz,gvRequire
    ld hl,(sqIndex)
    bit 7,h
    jr nz,gvRequire
    ld a,h
    or l
    jr z,gvRequire
    ld a,(sqHKind)
    cp 5
    jr z,gvDomain
    or a
    jr nz,gvRequire
    ld hl,(sqStop)
    bit 7,h
    jr z,gvDomain
gvRequire:
    call gvIfBase
    ld hl,gvNoZero
    call puts
    call newline
gvDomain:
    ld a,(sqHKind)
    cp 5
    jr nz,gvFinite
    ld hl,gvAbs
    call puts
    call gvBase
    ld hl,gvLess
    call puts
    jp newline
gvFinite:
    call gvIfBase
    ld hl,gvNotOne
    call puts
    call newline
    call gvIfBase
    ld hl,gvIsOne
    call puts
    ld a,(sqLo)
    cp 1
    ld a,(sqHi)
    jr z,gvCount
    ld a,(gvTop)
    ld b,a
    ld a,(sqLo)
    call seMinus
    call wFold
gvCount:
    ld hl,gsP
    ld b,(hl)
    call seTimes
    jp sePrint
gvIfBase:
    ld hl,gvIf
    call puts
gvBase:
    ld a,(gsBase)
    jp tOutput
gvIf: .db "IF ",0
gvAbs: .db "IF ABS(",0
gvLess: .db ")<1",0
gvNotOne: .db "!=1",0
gvNoZero: .db "!=0",0
gvIsOne: .db "=1 Y=",0
#include "eval.inc"
#include "construct.inc"
#include "seqexpr.inc"
#include "geopower.inc"
