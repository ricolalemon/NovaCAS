; Elementary functions for the real-number bank. All inputs/outputs in
; fpA. Reduction constants are split so the leading product is exact.
fmX = fpScratch
fmP = fmX+8
fmZ = fmP+8
fmK = fmZ+8
fmQ = fmK+2
fmPhase = fmQ+2
fmSign = fmPhase+1
fmN = fmSign+1
fmY = fmN+1
fmOuter = fmY+8
fmFlag = fmOuter+8
fmW = fmFlag+1
fmIter = fmW+8
fmMore = fmIter+1

; A nonnegative rounded integer in HL. The sign of A is copied after
; rounding. Range reduction never relies on a wrapped quadrant.
fmNearest:
    ld a,(fpAE)
    cp 143
    jp nc,tooBig
    cp 127
    ld hl,0
    ret c
    ld hl,(fpA+4)
    ld b,a
    ld a,143
    sub b
    ld b,a
fmIntegerBit:
    srl h
    rr l
    djnz fmIntegerBit
    jr nc,fmRounded
    inc hl
    bit 7,h
    jp nz,tooBig
fmRounded:
    ld a,(fpAS)
    or a
    ret z
    jp negative
fmReduce:
    push hl
    call fpPush
    call fpLoadB
    call fpMul
    call fmNearest
    ld (fmK),hl
    call fpInt
    ld de,fmZ
    call fpStore
    pop hl
    ld de,8
    add hl,de
    push hl
    call fpLoadB
    call fpMul
    call fpPop
    call fpSwap
    call fpSub
    call fpPush
    ld hl,fmZ
    call fpLoad
    pop hl
    ld de,8
    add hl,de
    call fpLoadB
    call fpMul
    call fpPop
    call fpSwap
    jp fpSub
; Horner with coefficients ordered from the highest degree.
fmPolynomial:
    push hl
    ld de,fmP
    call fpStore
    pop hl
    ld a,(hl)
    inc hl
    ld (fmN),a
    call fpLoad
fmHorner:
    push hl
    ld hl,fmP
    call fpLoadB
    call fpMul
    pop hl
    call fpLoadB
    push hl
    call fpAdd
    pop hl
    ld a,(fmN)
    dec a
    ld (fmN),a
    jr nz,fmHorner
    ret
fmTimesX:
    ld hl,fmX
    call fpLoadB
    jp fpMul
fmOdd:
    push hl
    ld de,fmX
    call fpStore
    call fpSquare
    pop hl
    call fmPolynomial
    jr fmTimesX
#include "fpsqrt.inc"
fmExp:
    ld a,(fpAE)
    cp 135
    jp nc,tooBig
    cp 80
    jp c,fpOne
    ld hl,fpNat
    call fmReduce
    ld hl,fpPolExp
    call fmPolynomial
    ld de,(fmK)
    jp fmScale
fmLog:
    ld a,(fpAS)
    or a
    jp nz,badDiv
    ld a,(fpAE)
    or a
    jp z,badDiv
    ld l,a
    ld h,0
    ld de,-128
    add hl,de
    ld a,(fpA+5)
    cp 181
    ld a,128
    jr c,fmLogMant
    dec a
    inc hl
fmLogMant:
    ld (fpAE),a
    ld (fmK),hl
    call fmFraction
    ld hl,fpPolLog
    call fmOdd
    call fpTwice
    ld hl,(fmK)
    ld a,h
    or l
    ret z
    push hl
    call fpPush
    pop hl
    call fpInt
    ld hl,fpLog2
    call fpLoadB
    call fpMul
    call fpPop
    jp fpAdd
; (x-1)/(x+1)
fmFraction:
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
    jp fpDiv

fmSin:
    xor a
    jr fmTrig
fmCos:
    ld a,1
    jr fmTrig
fmTan:
    ld a,2
fmTrig:
    ld (fmSign),a
    ld a,(fpAE)
    cp 101
    jr nc,fmNormalAngle
    ld a,(fmSign)
    cp 1
    ret nz
    jp fpOne
fmNormalAngle:
    ld hl,fpCirc
    call fmReduce
    ld a,(fmK)
    ld b,a
    ; A multiple of a rounded PI input may leave a sub-ulp residual.
    ; A pole at that resolution cannot safely be evaluated.
    ld a,(fmK+1)
    or b
    jr z,fmHaveAngle
    ld a,(fmZ+6)
    sub 46
    ld hl,fpAE
    cp (hl)
    call nc,fpClear
fmHaveAngle:
    ld a,(fmSign)
    cp 2
    jr z,fmTangent
    ld hl,fmK
    add a,(hl)
    ld (fmPhase),a
    bit 0,a
    jr nz,fmUseCos
    call fmSinR
    jr fmTrigSign
fmUseCos:
    call fmCosR
fmTrigSign:
    ld a,(fmPhase)
    bit 1,a
    ret z
    jp fpNeg
fmSinR:
    ld a,(fpAE)
    cp 101
    ret c
    ld hl,fpPolSin
    jp fmOdd
fmCosR:
    ld a,(fpAE)
    cp 101
    jp c,fpOne
    call fpSquare
    ld hl,fpPolCos
    jp fmPolynomial
fmTangent:
    call fpPush
    call fmSinR
    call fpPop
    call fpPush
    call fpSwap
    call fmCosR
    call fpPop
    ld a,(fmK)
    bit 0,a
    jr z,fmTanEven
    call fpNeg
    jp fpDiv
fmTanEven:
    call fpSwap
    jp fpDiv

fmAtan:
    ld a,(fpAE)
    cp 101
    ret c
    ld a,(fpAS)
    ld (fmSign),a
    call fpAbs
    ld a,(fpAE)
    cp 128
    jr c,fmAtanSmall
    ld hl,fmSign
    set 1,(hl)
    call fpRecip
fmAtanSmall:
    ld hl,fpTan8
    call fpLoadB
    call fpCompare
    jr c,fmAtanPoly
    ld hl,fmSign
    set 0,(hl)
    call fmFraction
fmAtanPoly:
    ld a,(fpAE)
    cp 101
    jr c,fmAtanOffset
    ld hl,fpPolAtan
    call fmOdd
fmAtanOffset:
    ld a,(fmSign)
    bit 0,a
    jr z,fmAtanRec
    ld hl,fpPi4
    call fpLoadB
    call fpAdd
fmAtanRec:
    ld a,(fmSign)
    bit 1,a
    jr z,fmAtanSign
    ld hl,fpPi2
    call fpLoadB
    call fpSwap
    call fpSub
fmAtanSign:
    ld a,(fmSign)
    bit 7,a
    ret z
    jp fpNeg
fmAsin:
    ld a,(fpAE)
    cp 101
    ret c
    ld a,(fpAS)
    ld (fmFlag),a
    call fpAbs
    ld hl,fpConst1
    call fpLoadB
    call fpCompare
    jr c,fmUnit
    jp nz,badDiv
    ld hl,fpPi2
    call fpLoad
    jr fmAsinSign
fmUnit:
    call fpPush
    call fpPush
    ld hl,fpConst1
    call fpLoadB
    call fpAdd
    call fpPop
    call fpPush
    call fpSwap
    call fpNeg
    ld hl,fpConst1
    call fpLoadB
    call fpAdd
    call fpPop
    call fpMul
    call fmSqrt
    call fpPop
    call fpSwap
    call fpDiv
    call fmAtan
fmAsinSign:
    ld a,(fmFlag)
    or a
    ret z
    jp fpNeg
fmAcos:
    ld a,(fpAS)
    or a
    jr nz,fmNegativeCos
    call fmFraction
    call fpNeg
    call fmSqrt
    call fmAtan
    jp fpTwice
fmNegativeCos:
    call fmAsin
    ld hl,fpPi2
    call fpLoadB
    call fpSwap
    jp fpSub
#include "realconst.inc"
