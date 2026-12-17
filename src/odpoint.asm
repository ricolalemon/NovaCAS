; Rational data at any finite point and separated Dirichlet conditions.
; For the homogeneous correction H use Q=X-s, M=-b/(2a), S^2=|M^2-c/a|.
; Particular P(X) has already been found, independently of these data.
; All shorthand is local to this solution, including evaluations of P.
#include "shared.inc"
#include "odstate.inc"
.org mathSlot
obM = lcd+344
obW = lcd+348
obSign = lcd+352
obA = lcd+353
obB = lcd+357
obArg = lcd+361
obDiff = lcd+363
obK = lcd+364
obTemp = lcd+365
obGap = lcd+369
obUnit = lcd+371
    ld (oldsp),sp
    ld sp,stacktop
    ld hl,obClass
    call protect
    jp c,obError
    ld a,(obSimple)
    or a
    jr z,obSolve
    ld hl,obConvert
    call protect
    jr nc,obSolve
    ; A materialized evaluation may overflow. The explicit P is intact.
    xor a
    ld (obSimple),a
obSolve:
    ld hl,obRender
    call protect
    jr c,obError
    ld a,(lines)
    cp 25
    ld hl,obLimit
    jr nc,obError
    jp doneEngine
obError:
    push hl
    call clearRows
    pop hl
    call puts
    call newline
    jp doneEngine
obClass:
    ld a,(odStyle)
    cp 3
    ret nz
    ld hl,odEnd
    call obLoad
    call fKeep
    ld hl,odStart
    call obLoad
    call fMinus
    ld (obGap),hl
    ld (obGap+2),de
    ld a,h
    or l
    ret nz
    ; Coincident points reduce to one scalar condition, or none if
    ; inconsistent. Do not evaluate a vanishing interpolation denominator.
    ld hl,odU
    ld de,odV
    ld b,4
obEqual:
    ld a,(de)
    cp (hl)
    jp nz,obIncompatible
    inc hl
    inc de
    djnz obEqual
    ld a,4
    ld (odStyle),a
    ret
obIncompatible:
    ld hl,obConflict
    jp problem

; Evaluate a real polynomial or its derivative with Horner's rule.
; This path is valid only when the solver left its entire polynomial
; in osTable. For other forcings use P(s), P'(s), P(t) as exact values.
obConvert:
    ld hl,odU
    ld de,obA
    ld bc,8
    ldir
    ld a,(obSimple)
    cp 2
    ret z
    ld hl,odStart
    xor a
    call obEval
    ld ix,obA
    call obSubtract
    ld a,(odStyle)
    cp 2
    jr z,obSlope
    cp 3
    ret nz
    ld hl,odEnd
    xor a
    jr obSecond
obSlope:
    ld hl,odStart
    ld a,1
obSecond:
    call obEval
    ld ix,obB
obSubtract:
    push hl
    push de
    push ix
    pop hl
    call obLoad
    call fKeep
    pop de
    pop hl
    call fMinus
    ld (ix+0),l
    ld (ix+1),h
    ld (ix+2),e
    ld (ix+3),d
    ret
obEval:
    ld (obArg),hl
    ld (obDiff),a
    ld a,(osMax)
    ld (obK),a
    ld hl,0
    ld de,1
obStep:
    call checkStop
    ld a,(obDiff)
    ld b,a
    ld a,(obK)
    cp b
    ret c
    call fKeep
    ld hl,(obArg)
    call obLoad
    call fTimes
    ld (obTemp),hl
    ld (obTemp+2),de
    ld a,(obK)
    add a,a
    add a,a
    add a,a
    ld e,a
    ld d,0
    ld hl,osTable
    add hl,de
    call obLoad
    ld a,(obDiff)
    or a
    jr z,obAdd
    call fKeep
    ld a,(obK)
    ld h,0
    ld l,a
    ld de,1
    call fTimes
obAdd:
    call fKeep
    ld hl,obTemp
    call obLoad
    call fPlus
    ld a,(obK)
    sub 1
    ret c
    ld (obK),a
    jr obStep
obRender:
    ld a,'A'
    call tag
    ld a,(obSimple)
    or a
    ld hl,obA
    jr nz,obFirst
    ld hl,odU
    call obAmount
    ld hl,odStart
    call obAt
    jr obPrinted
obFirst:
    call obPrint
obPrinted:
    call newline
    ld a,(odStyle)
    cp 1
    jr z,obShift
    ld a,'B'
    call tag
    ld a,(odStyle)
    cp 4
    ld hl,obFree
    jr z,obNamed
    ld a,(obSimple)
    or a
    ld hl,obB
    jr nz,obScalar
    ld hl,odV
    call obAmount
    ld a,(odStyle)
    cp 3
    ld hl,odEnd
    jr z,obAtSecond
    ld a,$27
    call put
    ld hl,odStart
obAtSecond:
    call obAt
    jr obNext
obNamed:
    call puts
    jr obNext
obScalar:
    call obPrint
obNext:
    call newline
obShift:
    ld hl,obVar
    call puts
    ld hl,odStart
    call obLoad
    ld a,h
    or l
    jr z,obRange
    call negative
    bit 7,h
    call z,plusSign
    call frac
obRange:
    ld a,(odStyle)
    cp 3
    jr nz,obParam
    ld hl,obDist
    call puts
    ld hl,obGap
    call obPrint
obParam:
    call newline
    ld a,(odStyle)
    cp 1
    jr nz,obSecondOrder
    ld hl,odC
    ld de,odB
    call obDiv
    call negative
    call obRate
    ld hl,obLinear
    call puts
    call obExp
    jp obFinish
obSecondOrder:
    ld hl,odB
    ld de,odA
    call obDiv
    call fKeep
    ld hl,-1
    ld de,2
    call fTimes
    call obRate
    ld hl,odC
    ld de,odA
    call obDiv
    ld (obW),hl
    ld (obW+2),de
    ld hl,obM
    call obLoad
    call fKeep
    call fTimes
    call fKeep
    ld hl,obW
    call obLoad
    call fMinus
    ld a,h
    or l
    ld a,0
    jr z,obSet
    inc a
    bit 7,h
    jr nz,obPositive
    inc a
obPositive:
    push af
    call absolute
    ld (obW),hl
    ld (obW+2),de
    or a
    sbc hl,de
    ld a,1
    jr z,obUnitSet
    call obOmega
    xor a
obUnitSet:
    ld (obUnit),a
    pop af
obSet:
    ld (obSign),a
    ld a,(odStyle)
    cp 3
    jr z,obBound
    ld a,'H'
    call tag
    call obMNonzero
    call nz,bracket
    ld a,'A'
    call put
    ld a,(obSign)
    or a
    jr z,obMixed
    ld hl,obCos
    ld de,obCosh
    ld bc,obCosShort
    call obWave
obUseCos:
    call puts
obMixed:
    call obMNonzero
    ld hl,obSlope0
    jr z,obUseSlope
    ld hl,obSlopeM
obUseSlope:
    call puts
    ld a,(obSign)
    or a
    ld hl,obT
    jr z,obUseSin
    ld hl,obSin
    ld de,obSinh
    ld bc,obSinShort
    call obWave
obUseSin:
    call puts
    call obMNonzero
    jr z,obFinish
    call endBracket
    call obExp
    jr obFinish

; Both columns of the interpolation basis vanish at the opposite end.
; For two distinct rational points and rational a,b,c the nonzero
; frequency times the distance cannot be a nonzero multiple of pi.
obBound:
    ld a,(obSign)
    or a
    ld hl,obIdentity
    jr z,obG
    ld hl,obGsin
    ld de,obGsinh
    ld bc,obGShort
    call obWave
obG:
    call obLine
    ld hl,obLeft
    call puts
    call obExp
    ld hl,obRight
    call puts
    call obMNonzero
    ld hl,obExpR
    call nz,puts
    ld hl,obOver
    call puts
obFinish:
    call newline
    ld hl,obY
    jp obLine
obWave:
    ld a,(obUnit)
    or a
    jr z,obWideWave
    ; The unit strings have equal relative offsets in the parallel
    ; trigonometric and hyperbolic lists.
    ld h,b
    ld l,c
    ld de,obGShortH-obGShort
    add hl,de
    ex de,hl
    ld h,b
    ld l,c
obWideWave:
    ld a,(obSign)
    cp 1
    ret z
    ex de,hl
    ret
obExp:
    call obMNonzero
    ret z
    ld hl,obExpQ
    jp puts
obMNonzero:
    ld hl,(obM)
    ld a,h
    or l
    ret
obRate:
    ld (obM),hl
    ld (obM+2),de
    ld a,h
    or l
    ret z
    ld a,'M'
    call tag
    call frac
    jp newline
obOmega:
    ld a,'S'
    call tag
    ld hl,(obW)
    call splitSquare
    ld hl,(rad)
    dec hl
    ld a,h
    or l
    jr nz,obIrr
    ld hl,(outside)
    push hl
    ld hl,(obW+2)
    call splitSquare
    ld hl,(rad)
    dec hl
    ld a,h
    or l
    ld de,(outside)
    pop hl
    jr nz,obIrr
    call frac
    jp newline
obIrr:
    ld hl,obSquare
    call puts
    ld hl,obW
    call obAt
    jp newline
obAmount:
    ld a,(hl)
    inc hl
    or (hl)
    dec hl
    call nz,obPrint
    call minus
    ld a,'P'
    jp put
obAt:
    call bracket
    call obPrint
    jp endBracket
obDiv:
    push de
    call obLoad
    call fKeep
    pop hl
    call obLoad
    ex de,hl
    call fNormalize
    jp fTimes
obPrint:
    call obLoad
    jp frac
obLoad:
    ld c,(hl)
    inc hl
    ld b,(hl)
    inc hl
    ld e,(hl)
    inc hl
    ld d,(hl)
    ld h,b
    ld l,c
    ret
obLine:
    call puts
    jp newline
obFree: .db "C1",0
obVar: .db "Q=X",0
obDist: .db " D=",0
obLinear: .db "H=A",0
obCos: .db "*COS(S*Q)",0
obCosh: .db "*COSH(S*Q)",0
obSlope0: .db "+B",0
obSlopeM: .db "+(B-M*A)",0
obT: .db "*Q",0
obSin: .db "*SIN(S*Q)/S",0
obSinh: .db "*SINH(S*Q)/S",0
obGShort: .db "G(X)=SIN(X)",0,0
obCosShort: .db "*COS(Q)",0,0
obSinShort: .db "*SIN(Q)",0
obGShortH: .db "G(X)=SINH(X)",0
obCosShortH: .db "*COSH(Q)",0
obSinShortH: .db "*SINH(Q)",0
obIdentity: .db "G(X)=X",0
obGsin: .db "G(X)=SIN(S*X)",0
obGsinh: .db "G(X)=SINH(S*X)",0
obLeft: .db "H=(A*G(D-Q)",0
obRight: .db "+B*G(Q)",0
obExpQ: .db "*EXP(M*Q)",0
obExpR: .db "*EXP(M*(Q-D))",0
obOver: .db ")/G(D)",0
obSquare: .db "SQRT",0
obY: .db "Y=H+P",0
obConflict: .db "SAME POINT: NO SOLUTION",0
obLimit: .db "ODE OUTPUT LIMIT",0
#include "fractions.inc"
