; Real powers. Exact small integer exponents use repeated squaring.
; A separately certified real odd-denominator power may use a
; negative base. All other variable exponents require a positive base.
fmPower = fmMore
fmBase = fmPower+2
fmPowerSign = fmBase+8
fmIntPower:
    ld a,(fpAE)
    or a
    jr nz,fmNonzeroBase
    ld a,(fpBE)
    or a
    jp z,badDiv
    ld a,(fpBS)
    or a
    jp nz,badDiv
    ret
fmNonzeroBase:
    ld a,(fpBE)
    or a
    jp z,fpOne
    cp 128
    jr c,fmGeneralPower
    cp 143
    jr nc,fmGeneralPower
    ld b,a
    ld hl,(fpB)
    ld de,(fpB+2)
    ld a,h
    or l
    or d
    or e
    jr nz,fmGeneralPower
    ld a,143
    sub b
    ld b,a
    ld hl,(fpB+4)
fmInspectExp:
    srl h
    rr l
    jr c,fmGeneralPower
    djnz fmInspectExp
    ld (fmPower),hl
    ld a,(fpBS)
    or a
    call nz,fpRecip
    ld de,fmBase
    call fpStore
    call fpOne
fmPowLoop:
    ld hl,(fmPower)
    srl h
    rr l
    ld (fmPower),hl
    jr nc,fmEven
    ld hl,fmBase
    call fpLoadB
    call fpMul
fmEven:
    ld hl,(fmPower)
    ld a,h
    or l
    ret z
    call fpPush
    ld hl,fmBase
    call fpLoad
    call fpSquare
    ld de,fmBase
    call fpStore
    call fpPop
    call fpSwap
    jr fmPowLoop
fmGeneralPower:
    ld a,(fpAS)
    or a
    jr z,fmPositiveBase
    ld a,(fmPowerSign)
    or a
    jp z,badDiv
    call fpAbs
    jr fmRaise
fmPositiveBase:
    ld (fmPowerSign),a
fmRaise:
    call fpSwap
    call fpPush
    call fpSwap
    call fmLog
    call fpPop
    call fpMul
    call fmExp
    ld a,(fmPowerSign)
    cp 1
    ret nz
    jp fpNeg

fmSinh:
    ld a,(fpAE)
    cp 101
    ret c
    cp 127
    jr nc,fmBigSinh
    ld de,fmY
    call fpStore
    call fpSquare
    call fpNeg
    ld hl,fpPolSin
    call fmPolynomial
    ld hl,fmY
    call fpLoadB
    jp fpMul
fmBigSinh:
    ld a,(fpAS)
    ld (fmFlag),a
    call fpAbs
    call fmExp
    call fpPush
    call fpRecip
    call fpPop
    call fpSwap
    call fpSub
    call fpHalf
    jr fmApplySign
fmCosh:
    ld a,(fpAE)
    cp 101
    jp c,fpOne
    cp 127
    jr nc,fmBigCosh
    call fpSquare
    call fpNeg
    ld hl,fpPolCos
    jp fmPolynomial
fmBigCosh:
    call fpAbs
    call fmExp
    call fpPush
    call fpRecip
    call fpPop
    call fpAdd
    jp fpHalf
fmTanh:
    ld a,(fpAE)
    cp 101
    ret c
    cp 133
    jr nc,fmSaturate
    call fpPush
    call fmCosh
    call fpPop
    call fpPush
    call fpSwap
    call fmSinh
    call fpPop
    jp fpDiv
fmSaturate:
    ld a,(fpAS)
    ld (fmFlag),a
    call fpOne
fmApplySign:
    ld a,(fmFlag)
    or a
    ret z
    jp fpNeg
fmAtanh:
    ld a,(fpAS)
    ld (fmFlag),a
    call fpAbs
    call fmAtanhAbs
    jr fmApplySign
fmAtanhAbs:
    ld a,(fpAE)
    cp 128
    jp nc,badDiv
    cp 101
    ret c
    cp 125
    jr nc,fmAtanhLog
    ld hl,fpPolLog
    jp fmOdd
fmAtanhLog:
    call fmFraction
    call fpNeg
    call fmLog
    call fpNeg
    jp fpHalf
fmAsinh:
    ld a,(fpAE)
    cp 101
    ret c
    ld a,(fpAS)
    ld (fmFlag),a
    call fpAbs
    ld a,(fpAE)
    cp 155
    jp nc,fmHypLarge
    cp 125
    jr nc,fmAsinhRegular
    call fpPush
    call fpSquare
    ld hl,fpConst1
    call fpLoadB
    call fpAdd
    call fmSqrt
    call fpPop
    call fpSwap
    call fpDiv
    call fmAtanhAbs
    jp fmApplySign
fmAsinhRegular:
    call fpPush
    call fpSquare
    ld hl,fpConst1
    call fpLoadB
    call fpAdd
    jr fmHypRoot
fmAcosh:
    ld hl,fpConst1
    call fpLoadB
    call fpCompare
    jp c,badDiv
    jp z,fpClear
    xor a
    ld (fmFlag),a
    ld a,(fpAE)
    cp 155
    jr nc,fmHypLarge
    call fpPush
    call fpPush
    ld hl,fpConst1
    call fpLoadB
    call fpAdd
    call fpPop
    call fpPush
    call fpSwap
    ld hl,fpConst1
    call fpLoadB
    call fpSub
    call fpPop
    call fpMul
fmHypRoot:
    call fmSqrt
    call fpPop
    call fpAdd
    call fmLog
    jp fmApplySign
fmHypLarge:
    call fmLog
    ld hl,fpLog2
    call fpLoadB
    call fpAdd
    jp fmApplySign

; Principal W, on x>=-1/e. For x<0 start from the leading
; square-root term at the branch point. Newton's update uses
; (w^2+x/exp(w))/(1+w) to avoid forming w*exp(w).
fmLambert:
    ld a,(fpAE)
    cp 79
    ret c
    ld de,fmOuter
    call fpStore
    ld a,(fpAS)
    or a
    jr z,fmWPositive
    ld hl,fpCut
    call fpLoadB
    call fpCompare
    jp c,badDiv
    jr nz,fmWNear
    call fpOne
    jp fpNeg
fmWNear:
    ld hl,fpEuler
    call fpLoadB
    call fpMul
    ld hl,fpConst1
    call fpLoadB
    call fpAdd
    call fpTwice
    call fmSqrt
    ld hl,fpConst1
    call fpLoadB
    call fpSub
    jr fmWStart
fmWPositive:
    ld a,(fpAE)
    cp 127
    jr c,fmWStart
    cp 130
    jr nc,fmWLarge
    ld hl,fpConst1
    call fpLoadB
    call fpAdd
    call fmLog
    jr fmWStart
fmWLarge:
    call fmLog
    call fpPush
    call fmLog
    call fpPop
    call fpSwap
    call fpSub
fmWStart:
    ld a,12
    ld (fmIter),a
fmWNext:
    ld de,fmW
    call fpStore
    call fmExp
    ld hl,fmOuter
    call fpLoadB
    call fpSwap
    call fpDiv
    call fpPush
    ld hl,fmW
    call fpLoad
    call fpSquare
    call fpPop
    call fpAdd
    call fpPush
    ld hl,fmW
    call fpLoad
    ld hl,fpConst1
    call fpLoadB
    call fpAdd
    call fpPop
    call fpSwap
    call fpDiv
    call fpPush
    ld hl,fmW
    call fpLoadB
    call fpSub
    ld a,(fpAE)
    push af
    call fpPop
    call fpSwap
    pop af
    cp 89
    ret c
    ld hl,fmIter
    dec (hl)
    jr nz,fmWNext
    jp tooBig
