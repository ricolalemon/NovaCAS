; Local Laurent expansions. The local variable q approaches zero
; through positive values; X=a+/-q^grid or X=+/-q^(-grid).
; Recursive calls return a signed order and a normalized Taylor vector
; with a nonzero leading coefficient. Cancelling a term consumes one
; known coefficient. Insufficient precision never certifies equality.
#include "shared.inc"
#include "limstate.inc"
#define LAURENT 1
.org mathSlot
    jp jtMain
    jp syntaxError
    jp sDivide
#include "series.inc"
jtZero = 100
; Classes: ordinary=0, logarithmic powers -15..15, rapid growth
; or decay (+/-64), a bounded oscillation (96), or exp(q) at a
; nonzero rational constant. The latter is a display-only value.
jtClass = base+66
jtOsc = 96
jtEx = 90
jtMagnitude = 25 ; known sign and order, unknown positive scale
jtOrder = base+67
jtLoop = base+68
jtMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld a,11
    ld (special),a
    xor a
    ld (liSide),a
    ld a,(liKind)
    cp 2
    jr z,jtRight
    ld hl,liLeft
    call jtSide
jtRight:
    ld a,1
    ld (liSide),a
    ld hl,liRight
    call jtSide
    ld a,(liKind)
    cp 2
    jr z,jtFinished
    ld a,(liLeft)
    cp liUnknown
    jr nz,jtFinished
    ld a,(liRight)
    cp liUnknown
    ld a,liRegular
    jr z,jtSend
jtFinished:
    ld a,liFinish
jtSend:
    ld hl,liOrigin
    ld b,a
    ld a,(hl)
    ld (liFun),a
    ld a,b
    ld (nextBank),a
    jp doneEngine
jtSide:
    ld (liOut),hl
    ld a,1
    ld (liGrid),a
jtReset:
    ld a,7
    ld (liMax),a
jtRetry:
    ld a,(liMax)
    ld (precision),a
    ld ix,poly
    ld hl,jtEval
    call protect
    jr nc,jtReady
    ld de,jtDomain
    or a
    sbc hl,de
    add hl,de
    ld a,liOutside
    jr z,jtStatus
    ld de,jtHalf
    or a
    sbc hl,de
    add hl,de
    jr nz,jtNotHalf
    ld a,(liGrid)
    add a,a
    cp 8
    jr nc,jtFail
    ld (liGrid),a
    jr jtReset
jtNotHalf:
    ld de,jtNthRefresh
    or a
    sbc hl,de
    jp z,jtReset
    add hl,de
    ld de,errRange
    or a
    sbc hl,de
    jr nz,jtFail
    ld hl,liMax
    dec (hl)
    jp p,jtRetry
jtFail:
    ld a,liUnknown
jtStatus:
    ld hl,(liOut)
    ld (hl),a
    ret
jtReady:
    ld ix,(liOut)
    ld (ix),a
    cp liExponential
    jr nc,jtSavePair
    or a
    ret nz
jtSavePair:
    ld (ix+1),l
    ld (ix+2),h
    ld (ix+3),e
    ld (ix+4),d
    ret
jtDomain: .db 1
jtHalf: .db 2
jtOutside:
    ld hl,jtDomain
    jp problem
jtNeedHalf:
    ld hl,jtHalf
    jp problem
jtEval:
    ld a,(liFun)
    call jtVal
    ld (jtOrder),a
    ld a,(jtClass)
    cp jtEx
    jr z,jtExpResult
    cp jtOsc
    jr z,jtOscResult
    cp 32
    jr z,jtPiResult
    cp 224
    jr z,jtPiResult
    cp 64
    jr z,jtHuge
    cp 192
    jr z,jtVanish
    ld b,a
    ld a,(jtOrder)
    or a
    jp m,jtHuge
    jr nz,jtVanish
    ld a,b
    add a,15
    cp 31
    jp nc,syntaxError
    sub 15
    jp m,jtVanish
    jr nz,jtHuge
    ld hl,(poly)
    ld de,(poly+16)
    call reduce
    xor a
    ret
jtPiResult:
    ld a,(jtOrder)
    or a
    jp m,jtHuge
    jr nz,jtVanish
    ld hl,(poly)
    ld de,(poly+16)
    call reduce
    ld a,(jtClass)
    cp 32
    ld a,liPiScale
    ret z
    ld a,liInversePi
    ret
jtExpResult:
    ld hl,(poly)
    ld de,(poly+16)
    call reduce
    ld a,liExponential
    ret
jtOscResult:
    ld a,(jtOrder)
    or a
    jr z,jtOscillate
    jp p,jtVanish
jtOscillate:
    ld a,liOsc
    ret
jtVanish:
    ld hl,0
    ld de,1
    xor a
    ret
jtHuge:
    ld a,(poly+1)
    rlca
    and 1
    inc a
    ret

; The original expression is immutable in the first 288 result bytes.
jtGet:
    ld l,a
    ld h,0
    ld e,l
    ld d,h
    add hl,hl
    add hl,de
    ld de,result
    add hl,de
    ld a,(hl)
    inc hl
    ld b,(hl)
    inc hl
    ld c,(hl)
    or a
    ret
jtVal:
    ld hl,-(lcd+430)
    add hl,sp
    jp nc,tooDeep
    ld hl,jtClass
    ld (hl),0
    call jtGet
    jr nz,jtOther
    push bc
    call initPoly
    pop hl
    ld (ix+0),l
    ld (ix+1),h
    ld a,h
    or l
    ld a,jtZero
    ret z
    xor a
    ret
jtOther:
    cp 'X'
    jp z,jtVariable
    cp 'n'
    jp z,jtPi
    cp '^'
    jp z,jtExponent
    cp $90
    jp z,jtRadicalN
    cp '+'
    jr z,jtBinary
    cp '-'
    jr z,jtBinary
    cp '*'
    jr z,jtBinary
    cp '/'
    jp nz,jtFunction
jtBinary:
    ; A shared expression minus itself vanishes on its real domain.
    cp '-'
    jr nz,jtDistinct
    ld a,b
    cp c
    jr nz,jtDifference
    call jtVal
    jp jtMakeZero
jtDifference:
    ld a,'-'
jtDistinct:
    push af
    ld a,(precision)
    push af
    push bc
    ld a,b
    call jtVal
    pop bc
    ld d,a
    ld a,(jtClass)
    ld e,a
    pop af
    ld hl,precision
    ld b,(hl)
    ld (hl),a
    push bc
    push de
    call pushPoly
    ld a,c
    call jtVal
    ld c,a
    pop de
    pop hl
    ld a,(precision)
    cp h
    jr c,jtShorter
    ld a,h
    ld (precision),a
jtShorter:
    pop af
jtCombine:
    ld b,a
    push af
    ld a,(jtClass)
    or e
    call nz,jtClasses
    pop af
    cp '*'
    jr z,jtMul
    cp '/'
    jr z,jtDivide
    cp '-'
    jr nz,jtAdd
    push bc
    push de
    call negPoly
    pop de
    pop bc
    jr jtAdd
jtMul:
    ld a,d
    cp jtZero
    jr z,jtZeroProduct
    ld a,c
    cp jtZero
    jr z,jtZeroProduct
    add a,d
    call jtCheck
    push af
    call multiply
    pop af
    ret
jtDivide:
    ld a,c
    cp jtZero
    jp z,jtOutside
    ld a,d
    cp jtZero
    jr z,jtZeroProduct
    sub c
    call jtCheck
    push af
    call sDivide
    pop af
    ret
jtZeroProduct:
    call popPoly
jtMakeZero:
    xor a
    ld (jtClass),a
    call initPoly
    ld a,jtZero
    ret
jtCheck:
    push af
    add a,63
    cp 127
    jp nc,syntaxError
    pop af
    ret
jtAdd:
    ld a,d
    cp jtZero
    jr nz,jtRightZero
    ld a,c
    push af
    push ix
    pop hl
    call popPoly
    push ix
    pop de
    call sCopy
    pop af
    ret
jtRightZero:
    ld a,c
    cp jtZero
    jr nz,jtAlign
    ld a,d
    jp popPoly
jtAlign:
    sub d
    jp m,jtBefore
    ld b,a
    ld a,d
    push af
    ld a,b
    call jtForward
    jr jtSum
jtBefore:
    neg
    ld b,a
    ld a,c
    push af
    ld a,b
    push ix
    call popPoly
    call jtForward
    pop ix
jtSum:
    call addPoly
    pop af
jtNormalize:
    ld b,a
    ld a,(ix+0)
    or (ix+1)
    ld a,b
    ret nz
    ld hl,precision
    dec (hl)
    jp m,syntaxError
    inc a
    call jtCheck
    push af
    call sShift
    pop af
    jr jtNormalize
jtForward:
    or a
    ret z
    cp 8
    jp nc,initPoly
    push af
    push ix
    pop hl
    ld de,13
    add hl,de
    ld d,h
    ld e,l
    inc de
    inc de
    ld bc,14
    lddr
    ld (ix),0
    ld (ix+1),0
    pop af
    dec a
    jr jtForward

jtVariable:
    call initPoly
    ld a,(liKind)
    cp 2
    jr z,jtInfinity
    or a
    jr z,jtRational
    ld a,32
    ld (jtClass),a
jtRational:
    ld hl,(liNum)
    ld a,h
    or l
    jr z,jtAtZero
    ld (ix),l
    ld (ix+1),h
    ld hl,(liDen)
    ld (ix+16),l
    ld (ix+17),h
    ld a,(liSide)
    or a
    call z,negative
    ld a,(liGrid)
    cp 8
    jr nc,jtAtOffset
    add a,a
    ld e,a
    ld d,0
    push ix
    add ix,de
    ld (ix),l
    ld (ix+1),h
    pop ix
jtAtOffset:
    xor a
    ret
jtInfinity:
    ld a,(liGrid)
    neg
    push af
    ld a,(liNum+1)
    bit 7,a
    jr z,jtPosOne
    jr jtNegOne
jtAtZero:
    ld a,(liGrid)
    push af
    ld a,(liSide)
    or a
    jr nz,jtPosOne
jtNegOne:
    ld (ix),255
    ld (ix+1),255
    pop af
    ret
jtPosOne:
    ld (ix),1
    pop af
    ret

jtExponent:
    push bc
    ld a,b
    call jtVal
    pop bc
    push af
    push bc
    ld a,c
    call jtGet
    jr z,jtLiteralExp
    cp '-'
    jp nz,jtVariablePower
    inc b
    dec b
    jp nz,jtVariablePower
    ld a,c
    call jtGet
    jp nz,jtVariablePower
    pop de
    ld a,b
    or a
    jp nz,syntaxError
    ld a,c
    cp 64
    jp nc,syntaxError
    ld a,c
    neg
    ld c,a
    jr jtPower
jtLiteralExp:
    pop de
jtExpNum:
    inc b
    dec b
    jp nz,syntaxError
    ld a,c
    cp 64
    jp nc,syntaxError
jtPower:
    ld a,(jtClass)
    or a
    call nz,jtPowerClass
    pop af
    cp jtZero
    jr nz,jtBase
    bit 7,c
    jp nz,jtOutside
    inc c
    dec c
    jp z,jtOutside
    ret
jtBase:
    ld b,a
    ld a,c
    or a
    jp z,jtOne
    push af
    jp p,jtMultiplyBy
    neg
jtMultiplyBy:
    ld c,a
    ld d,a
    xor a
jtPowerN:
    add a,b
    call jtCheck
    dec d
    jr nz,jtPowerN
    push af
    dec c
    jr z,jtPowerDone
    ld a,c
    ld (jtLoop),a
    push ix
    pop hl
    ld de,powers
    call sCopy
jtPowerLoop:
    call pushPoly
    push ix
    pop de
    ld hl,powers
    call sCopy
    call multiply
    ld hl,jtLoop
    dec (hl)
    jr nz,jtPowerLoop
jtPowerDone:
    pop bc
    pop af
    or a
    ld a,b
    ret p
    neg
    push af
    call sInverse
    pop af
    ret
jtOne:
    call initPoly
    ld (ix),1
    xor a
    ret

jtFunction:
    push af
    ld a,b
    call jtVal
    pop bc
    ld c,a
    ld a,(jtClass)
    ld d,a
    ld a,b
    cp $81
    jr z,jtKnownAbs
    cp 'u'
    jr nz,jtOtherClass
    call jtSignAllowed
    xor a
    ld (jtClass),a
    jp jtSign
jtKnownAbs:
    call jtSignAllowed
    jp jtAbs
jtOtherClass:
    ld a,d
    or a
    jr z,jtCheckedClass
    ld a,b
    cp 5
    jp z,jtExpOfClass
    ld a,d
    cp jtMagnitude
    jr z,jtUnscaled
    cp 256-jtMagnitude
    jr nz,jtCheckedClass
jtUnscaled:
    ld a,b
    cp 'a'
    jp z,jtAtan
    cp $92
    jp z,jtSmallAsinh
    cp 4
    jp nz,syntaxError
    ld a,c
    or a
    jp z,syntaxError
    jp jtLog
jtCheckedClass:
    cp 32
    jp z,jtPiFunction
    or a
    jp nz,syntaxError
    ld a,b
    cp 7
    jp z,jtInv
    cp 'a'
    jp z,jtAtan
    cp $92
    jp z,jtSmallAsinh
    cp 'x'
    jr nz,jtNoLambert
    ld a,c
    or a
    jp z,syntaxError
    jp m,syntaxError
    jp jtLeadDone
jtNoLambert:
    cp 6
    jp z,jtRoot
    cp 8
    jr nz,jtReg
    call jtAbs
    ld b,4
    ld c,a
jtReg:
    ld a,b
    cp 6
    jp nc,syntaxError
    cp 4
    jr z,jtLog
    ld a,c
    cp jtZero
    jr nz,jtRegular
    ld a,b
    cp 5
    jp z,jtOne
    cp 2
    jp z,jtOne
    ld a,jtZero
    ret
jtRegular:
    or a
    jp m,jtLargeFunction
    cp 4
    jr c,jtRegularShort
    ld a,b
    cp 1
    jr z,jtLikeArgument
    cp 3
    jr z,jtLikeArgument
    cp 8
    jr nz,jtRegularShort
jtLikeArgument:
    ld a,c
    ret
jtRegularShort:
    ld a,c
    push bc
    call jtForward
    pop bc
jtCompose:
    call sExpand
    xor a
    jp jtNormalize
jtLog:
    ld a,c
    cp jtZero
    jp z,jtOutside
    bit 7,(ix+1)
    jp nz,jtOutside
    or a
    jp nz,jtLogLead
    ld l,(ix)
    ld h,(ix+1)
    ld e,(ix+16)
    ld d,(ix+17)
    or a
    sbc hl,de
    jr z,jtCompose
    ; A constant different from one gives a real nonzero logarithm.
    ; Its sign suffices when it ultimately multiplies a zero or pole.
    ld a,h
    push af
    call jtOne
    pop af
    or a
    call m,negPoly
    ld a,jtMagnitude
    ld (jtClass),a
    ld c,0
    jp jtLeadDone
jtInv:
    ld a,c
    cp jtZero
    jp z,jtOutside
    neg
    push af
    call sInverse
    pop af
    ret
jtAbs:
    ld a,c
    bit 7,(ix+1)
    ret z
    push af
    call negPoly
    pop af
    ret
jtSign:
    ld a,c
    cp jtZero
    ret z
    bit 7,(ix+1)
    jp z,jtOne
    call jtOne
    call negPoly
    xor a
    ret

; Square roots may require a new local variable with q^2 or q^4.
; Extract a positive rational leading square before using the Taylor
; coefficients of sqrt(1+u). Negative arguments have no real side.
jtRoot:
    ld a,c
    cp jtZero
    ret z
    bit 7,(ix+1)
    jp nz,jtOutside
    bit 0,c
    jp nz,jtNeedHalf
    sra c
    push bc
    ld l,(ix+0)
    ld h,(ix+1)
    ld e,(ix+16)
    ld d,(ix+17)
    call reduce
    push de
    call jtSqrtN
    jr c,jtIrrational
    ex (sp),hl
    call jtSqrtN
    jr c,jtIrrational
    ex de,hl
    pop hl
    push hl
    push de
    ld e,(ix+16)
    ld d,(ix+17)
    ld l,(ix+0)
    ld h,(ix+1)
    ex de,hl
    call reduce
    call jtScale
    ld b,6
    call sExpand
    pop de
    pop hl
    call jtScale
    pop bc
    ld a,c
    ret
jtIrrational:
    pop hl
    pop bc
    ld a,jtMagnitude
    ld (jtClass),a
    push bc
    call jtOne
    pop bc
    jp jtLeadDone
jtSqrtN:
    ld bc,0
    ld de,1
jtSqrtNext:
    inc bc
    or a
    sbc hl,de
    ret c
    inc de
    inc de
    ld a,h
    or l
    jr nz,jtSqrtNext
    ld h,b
    ld l,c
    ret
jtScale:
    push hl
    push de
    call pushPoly
    call initPoly
    pop de
    pop hl
    ld (ix+0),l
    ld (ix+1),h
    ld (ix+16),e
    ld (ix+17),d
    jp multiply

; The factor log(1/q) is positive. For f~c*q^n with c>0 and
; n nonzero, ln(f) has leading coefficient -n in this scale.
jtLogLead:
    ld (jtOrder),a
    call jtOne
    ld a,1
    ld (jtClass),a
    xor a
    ld (precision),a
    ; Restore the order after clearing the slot.
    ld a,(jtOrder)
    neg
    ld (ix),a
    add a,a
    sbc a,a
    ld (ix+1),a
    xor a
    ret
jtLargeFunction:
    ld a,b
    cp 5
    jr z,jtRapid
    cp 3
    jp nc,syntaxError
    ld a,jtOsc
    jr jtNewClass
jtRapid:
    ld a,64
    bit 7,(ix+1)
    jr z,jtNewClass
    neg
jtNewClass:
    ld (jtClass),a
    jp jtOne
; B=operator, E=left scale, jtClass=right scale. A rational order
; dominates every finite power of a logarithm. Unresolved differences
; of two rapid exponentials or oscillations are never cancelled.
jtClasses:
    ld a,e
    cp jtEx
    jp z,syntaxError
    ld a,(jtClass)
    cp jtEx
    jp z,syntaxError
    ld a,b
    cp '*'
    jr z,jtProductClass
    cp '/'
    jr z,jtProductClass
    ld a,(jtClass)
    cp 32
    jr nz,jtNoPiAdd
    cp e
    ret z
jtNoPiAdd:
    ld a,d
    cp jtZero
    ret z
    ld a,c
    cp jtZero
    jr nz,jtDominance
    ld a,e
    ld (jtClass),a
    ret
jtDominance:
    ; Drop a strictly smaller term only at leading precision. The
    ; discarded remainder can no longer participate in cancellation.
    xor a
    ld (precision),a
    ld a,(jtClass)
    cp jtOsc
    jp z,syntaxError
    ld a,e
    cp jtOsc
    jp z,syntaxError
    ld a,(jtClass)
    cp e
    jr nz,jtCompare
    add a,15
    cp 31
    ret c
    jp syntaxError
jtCompare:
    ld a,(jtClass)
    cp 64
    jr z,jtRightWins
    cp 192
    jr z,jtLeftWins
    ld a,e
    cp 64
    jr z,jtLeftWins
    cp 192
    jr z,jtRightWins
    ld a,d
    sub c
    jp m,jtLeftWins
    jr nz,jtRightWins
    ; At equal powers compare the logarithmic exponents.
    ld a,(jtClass)
    add a,15
    cp 31
    jp nc,syntaxError
    ld h,a
    ld a,e
    add a,15
    cp 31
    jp nc,syntaxError
    cp h
    jr c,jtRightWins
jtLeftWins:
    ld c,jtZero
    ld a,e
    ld (jtClass),a
    ret
jtRightWins:
    ld d,jtZero
    ret
jtProductClass:
    ld a,(jtClass)
    or a
    jr z,jtUseLeft
    cp jtOsc
    jr nz,jtQual
    ld a,b
    cp '/'
    jp z,syntaxError
    ld a,e
    or a
    ret z
    jp syntaxError
jtQual:
    ld a,e
    or a
    jr z,jtUseRight
    cp 32
    jp z,jtPiPair
    cp 224
    jp z,jtPiPair
    add a,15
    cp 31
    jp nc,syntaxError
    ld a,(jtClass)
    add a,15
    cp 31
    jp nc,syntaxError
jtUseRight:
    ld a,b
    cp '/'
    ld a,(jtClass)
    jr nz,jtTimesClass
    neg
jtTimesClass:
    add a,e
    jr z,jtCancelClass
    ld h,a
    ld a,e
    or a
    ld a,h
    jr z,jtAssign
    add a,15
    cp 31
    jp nc,syntaxError
    sub 15
    jr jtAssign
jtCancelClass:
    ld (precision),a
    jr jtAssign
jtUseLeft:
    ld a,e
jtAssign:
    ld (jtClass),a
    ret

; A variable exponent on a positive base is evaluated via
; exp(exponent*ln(base)). Preserve exp(r) symbolically for a finite r.
jtVariablePower:
    pop bc
    pop af
    push af
    push bc
    ld a,c
    call jtGet
    cp '/'
    jr nz,jtNotRoot
    dec b
    jr nz,jtNotRoot
    dec c
    dec c
    jr nz,jtNotRoot
    ld a,(jtClass)
    or a
    jp nz,syntaxError
    pop bc
    pop af
    ld c,a
    jp jtRoot
jtNotRoot:
    pop bc
    pop af
    push bc
    ld c,a
    ld a,(jtClass)
    or a
    jp nz,syntaxError
    ld b,4
    call jtLog
    pop bc
    ld d,a
    ld a,(jtClass)
    ld e,a
    push de
    call pushPoly
    ld a,c
    call jtVal
    ld c,a
    pop de
    ld a,'*'
    call jtCombine
    ld c,a
jtExpOfClass:
    ld a,(jtClass)
    cp jtMagnitude
    jr z,jtNonunit
    cp 256-jtMagnitude
    jr z,jtNonunit
    add a,15
    cp 31
    jp nc,syntaxError
    sub 15
    ld b,a
jtExScale:
    ld a,c
    or a
    jp m,jtRapid
    jr nz,jtSmallExp
    ld a,b
    or a
    jp m,jtSmallExp
    jp nz,syntaxError
    ld a,jtEx
    ld (jtClass),a
    xor a
    ret
jtNonunit:
    ld a,c
    or a
    jp z,syntaxError
    jr jtExScale
jtSmallExp:
    xor a
    ld (precision),a
    ld (jtClass),a
    jp jtOne

jtPiPair:
    ld a,b
    cp '/'
    ld a,(jtClass)
    jr nz,jtPiTimes
    neg
jtPiTimes:
    add a,e
    jp nz,syntaxError
    ld (jtClass),a
    ret
jtPi:
    ld a,32
    jp jtNewClass

; With a PI center choose X=PI*(a+/-q). Cancel offsets before
; measuring the order of a sine, cosine or tangent zero or pole.
; The retained leading term is exact; omit uncomputed corrections.
jtPiFunction:
    ld a,b
    cp 4
    jp nc,syntaxError
    ld a,c
    or a
    jp m,jtLargeFunction
    jr z,jtPiCenter
    xor a
    jr jtPiPhase
jtPiCenter:
    push bc
    ld l,(ix)
    ld h,(ix+1)
    ld e,(ix+16)
    ld d,(ix+17)
    ld a,h
    or a
    push af
    call absolute
    add hl,hl
    call divide
    ld a,b
    or c
    jp nz,syntaxError
    pop af
    ld a,l
    jp p,jtPiPos
    neg
jtPiPos:
    pop bc
    ld (ix),0
    ld (ix+1),0
jtPiPhase:
    ld d,a
    ld a,b
    cp 3
    jr z,jtTanPhase
    cp 2
    jr nz,jtPiSine
    inc d
jtPiSine:
    bit 0,d
    jr z,jtPiZero
    push de
    xor a
    ld (jtClass),a
    call jtOne
    pop de
    ld c,a
    jr jtPiSign
jtPiZero:
    push de
    ld a,c
    call jtNormalize
    ld c,a
    pop de
jtPiSign:
    bit 1,d
    jr z,jtLeadDone
    push bc
    call negPoly
    pop bc
jtLeadDone:
    xor a
    ld (precision),a
    ld a,c
    ret
jtTanPhase:
    push de
    ld a,c
    call jtNormalize
    ld c,a
    pop de
    bit 0,d
    jr z,jtLeadDone
    ld a,224
    ld (jtClass),a
    xor a
    ld (precision),a
    ld a,c
    neg
    push af
    call sInverse
    call negPoly
    pop af
    ret

jtSignAllowed:
    ld a,d
    cp jtEx
    jp z,syntaxError
    cp jtOsc
    jp z,syntaxError
    ret
jtPowerClass:
    ; A finite integer power acts linearly on log multiplicity.
    add a,15
    cp 31
    jp nc,syntaxError
    ld a,c
    or a
    jr z,jtAssignPower
    jp p,jtPositiveN
    neg
jtPositiveN:
    ld b,a
    ld hl,jtClass
    xor a
jtLogPower:
    add a,(hl)
    add a,15
    cp 31
    jp nc,syntaxError
    sub 15
    djnz jtLogPower
    bit 7,c
    jr z,jtAssignPower
    neg
jtAssignPower:
    ld (jtClass),a
    ret

jtAtan:
    ld a,c
    cp jtZero
    ret z
    or a
    jp m,jtAtanHuge
    jp z,syntaxError
    ld a,(jtClass)
    or a
    ld a,c
    ret nz
    ld b,8
    jp jtRegular
jtAtanHuge:
    ld a,(ix+1)
    push af
    call jtOne
    ld (ix+16),2
    pop af
    or a
    call m,negPoly
    ld a,32
    ld (jtClass),a
    ld c,0
    jp jtLeadDone

; The preparatory pass encodes a reduced rational power with a
; special real n-th root. Refine q until the order is integral.
jtRadicalN:
    push bc
    ld a,b
    call jtVal
    pop bc
    cp jtZero
    ret z
    push af
    ld a,(jtClass)
    or a
    jp nz,syntaxError
    bit 0,c
    jr nz,jtAllowNegative
    bit 7,(ix+1)
    jp nz,jtOutside
jtAllowNegative:
    pop af
    push af
    or a
    jp p,jtNthAbs
    neg
jtNthAbs:
    ld b,0
    jr jtNthTest
jtNthSub:
    sub c
    inc b
jtNthTest:
    cp c
    jr nc,jtNthSub
    or a
    jr z,jtNthEnough
    ld a,(liGrid)
    ld b,c
    ld d,a
    xor a
jtNthGrid:
    add a,d
    cp 64
    jp nc,syntaxError
    djnz jtNthGrid
    ld (liGrid),a
    ld hl,jtNthRefresh
    jp problem
jtNthEnough:
    ld d,c
    pop af
    or a
    ld a,b
    jp p,jtNthPos
    neg
jtNthPos:
    ld c,a
    ld b,d
    ld l,(ix+0)
    ld h,(ix+1)
    ld a,h
    push af
    call absolute
    ld e,(ix+16)
    ld d,(ix+17)
    or a
    sbc hl,de
    jr z,jtNthOne
    ld a,jtMagnitude
    ld (jtClass),a
    push bc
    call jtOne
    pop bc
    pop af
    or a
    jp p,jtLeadDone
    push bc
    call negPoly
    pop bc
    jp jtLeadDone
jtNthOne:
    pop af
    push af
    push bc
    or a
    call m,negPoly
    ld b,4
    call sExpand
    pop bc
    push bc
    ld e,b
    ld d,0
    ld hl,1
    call jtScale
    ld b,5
    call sExpand
    pop bc
    pop af
    push bc
    or a
    call m,negPoly
    pop bc
    ld a,c
    ret
jtSmallAsinh:
    ld a,c
    or a
    jp z,syntaxError
    jp p,jtLeadDone
    ld a,1
    ld (jtClass),a
    ld (ix+16),1
    ld (ix+17),0
    bit 7,(ix+1)
    jp nz,syntaxError
    ld a,c
    jp jtLogLead
jtNthRefresh: .db 3
