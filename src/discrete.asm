; Invert the backward difference on each X monomial. Accumulate
; like terms after substituting both endpoints, including parameters.
#include "shared.inc"
#include "spstate.inc"
#include "opstate.inc"
#define SP_ACC_ONLY 1
sqWork = qFence-1008
sqCur = lcd+380
sqEnd = lcd+382
sqHead = lcd+384
sqSide = lcd+386
sqKind = lcd+387
sqPower = lcd+388
sqBound = lcd+389
sqTerm = lcd+391
svSeen = lcd+400
svDegree = lcd+401
svCount = lcd+403
.org mathSlot
    jp sqMain
#include "delta.inc"
sqMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld hl,endout
    ld (outptr),hl
    ld hl,sqCompute
    call protect
    jp nc,doneEngine
    ld a,(sqType)
    dec a
    ld a,sqBigBank
    jr z,sqNext
    ld a,sqOtherBank
sqNext:
    ld (nextBank),a
    jp doneEngine
sqCompute:
    ld a,(sqHKind)
    cp 5
    jp z,sqInfinitePolynomial
    cp 4
    jp nc,syntaxError
    ld a,(sqLKind)
    cp 4
    jp nc,syntaxError
    ld ix,sqWork
    ld (spOut),ix
    ld hl,qFence-spStep
    ld (spStop),hl
    ld hl,result
    ld (sqCur),hl
    ld de,(spSize)
    add hl,de
    ld (sqEnd),hl
sqEach:
    ld hl,(sqCur)
    ld de,(sqEnd)
    or a
    sbc hl,de
    jp z,sqReady
    ld hl,(sqCur)
    ld de,sqTerm
    ld bc,7
    ldir
    ld (sqCur),hl
    ld a,(sqTerm)
    cp sqOrders
    jp nc,tooBig
    add a,a
    ld e,a
    ld d,0
    ld hl,sqByOrder
    add hl,de
    ld e,(hl)
    inc hl
    ld d,(hl)
    ld (sqHead),de
    xor a
    ld (sqSide),a
    ld a,(sqType)
    or a
    ld a,1
    jr nz,sqUpper
    ld a,(sqHKind)
sqUpper:
    ld (sqKind),a
    ld hl,(sqStop)
    ld (sqBound),hl
    call sqOneEnd
    ld a,(sqType)
    or a
    jr nz,sqEach
    ld a,1
    ld (sqSide),a
    ld a,(sqLKind)
    ld (sqKind),a
    or a
    jr nz,sqLowerLetter
    ld hl,(sqIndex)
    dec hl
    ld (sqBound),hl
    call sqOneEnd
    jr sqEach
sqLowerLetter:
    ; P(L-1) = P(L)-f(L), avoiding expansion of a shifted power.
    call sqOneEnd
    xor a
    ld (sqSide),a
    ld hl,sqTerm
    call spLoad
    call sqTermPower
    jp sqEach
; At small integer endpoints evaluate the moment before scaling
; by the symbolic coefficient. Intermediate Bernoulli denominators
; would otherwise cause unnecessary overflow at quite small bounds.
sqOneEnd:
    ld a,(sqKind)
    or a
    jr nz,sqOrdinary
    ld hl,(sqBound)
    ld de,32
    add hl,de
    ld a,h
    or a
    jr nz,sqOrdinary
    ld a,l
    cp 65
    jp c,sqMoment
sqOrdinary:
    ld hl,(sqHead)
sqBasis:
    ld a,(hl)
    or a
    ret z
    inc hl
    ld (sqPower),a
    ld c,(hl)
    inc hl
    ld b,(hl)
    inc hl
    ld (fLeft),bc
    ld c,(hl)
    inc hl
    ld b,(hl)
    inc hl
    ld (fBelow),bc
    push hl
    ld hl,sqTerm
    call spLoad
    ld a,(sqPower)
    ld (spTmp),a
    ld hl,(spNum)
    ld de,(spDen)
    call fTimes
    ld (spNum),hl
    ld (spDen),de
    call sqTermPower
    pop hl
    jr sqBasis
sqTermPower:
    ld a,(sqSide)
    or a
    jr z,sqSubstitute
    ld hl,(spNum)
    call negative
    ld (spNum),hl
sqSubstitute:
    ld a,(sqKind)
    or a
    jr z,sqAtInteger
    ld e,a
    ld d,0
    ld hl,spTmp-1
    add hl,de
    ld a,(spTmp)
    ld b,a
    xor a
    ld (spTmp),a
    ld a,(hl)
    add a,b
    jp m,tooBig
    ld (hl),a
    jp spAcc
sqAtInteger:
    ld a,(spTmp)
    ld b,a
    xor a
    ld (spTmp),a
    inc b
    dec b
    jp z,spAcc
    ld hl,(sqBound)
    ld a,h
    or l
    ret z
    ld hl,(spNum)
    ld de,(spDen)
sqScale:
    push bc
    call fKeep
    ld hl,(sqBound)
    ld de,1
    call fTimes
    pop bc
    djnz sqScale
    ld (spNum),hl
    ld (spDen),de
    jp spAcc
sqReady:
    ld (sqEnd),ix
    ld a,(sqType)
    or a
    jr z,sqPrint
    ; A univariate antidifference contains at most 18 terms.
    push ix
    pop hl
    ld de,sqWork
    or a
    sbc hl,de
    ld de,127
    or a
    sbc hl,de
    jp nc,tooBig
    add hl,de
    ld a,l
    ld (opF),a
    ld b,h
    ld c,l
    ld hl,sqWork
    ld de,lcd
    call spCopy
    ld a,sqEvalBank
    ld (nextBank),a
    ret
sqPrint:
    call clearRows
    ld a,'Y'
    call tag
    xor a
    ld (svSeen),a
    ld (svCount),a
    ld hl,0
    ld (svDegree),hl
    ld hl,sqWork
sqDisplay:
    ld de,(sqEnd)
    or a
    sbc hl,de
    jr z,sqFinish
    add hl,de
    call spLoad
    push hl
    call svWrite
    pop hl
    jr sqDisplay
sqFinish:
    ld a,(svSeen)
    or a
    ld a,'0'
    call z,put
    call newline
    ld a,(lines)
    cp 25
    ret c
    call clearRows
    ld hl,sqOutLimit
    call puts
    jp newline
sqOutLimit: .db "OUTPUT LIMIT",0
#include "spops.inc"
#include "fractions.inc"
#include "spwrite.inc"

sqMoment:
    ld hl,sqTerm
    call spLoad
    ld a,(spTmp)
    ld c,a
    xor a
    ld (spTmp),a
    ld hl,(sqBound)
    inc c
    dec c
    jr z,sqGotMoment
    bit 7,h
    jr z,sqPosSum
    inc hl
    call negative
sqPosSum:
    ld b,l
    ld hl,0
    inc b
    dec b
    ret z
sqMomentLoop:
    push bc
    push hl
    ld l,b
    ld h,0
    ld d,h
    ld e,l
    ld b,c
    dec b
    jr z,sqOnePower
sqPowerLoop:
    push bc
    push de
    call mul16
    pop de
    pop bc
    djnz sqPowerLoop
sqOnePower:
    pop de
    call add16
    pop bc
    djnz sqMomentLoop
    ld a,(sqBound+1)
    bit 7,a
    jr z,sqGotMoment
    bit 0,c
    call z,negative
sqGotMoment:
    ld a,(sqSide)
    or a
    call nz,negative
    ld de,1
    call fKeep
    ld hl,(spNum)
    ld de,(spDen)
    call fTimes
    ld (spNum),hl
    ld (spDen),de
    jp spAcc

sqInfinitePolynomial:
    ; spEvaluate has proved that the polynomial is defined at every
    ; integer. A nonzero parameter-free polynomial never tends to zero.
    ld a,(sqVars)
    or a
    jp nz,syntaxError
    call clearRows
    ld a,'Y'
    call tag
    ld hl,(spSize)
    ld a,h
    or l
    jr nz,sqDiverge
    ld a,'0'
    call put
    jp newline
sqDiverge:
    ld hl,sqDivergence
    call puts
    jp newline
sqDivergence: .db "DIVERGES",0
