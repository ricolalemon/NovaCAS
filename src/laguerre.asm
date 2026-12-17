; Real monic polynomial -> a complete list of real and conjugate roots.
; All complex arithmetic uses the same 48-bit significands as PROBE.
; The exact decomposition is retained when numerical iteration fails.
#include "shared.inc"
#include "realstate.inc"
#include "evstate.inc"
#include "cxstate.inc"
fmX = fpScratch
fmN = fpScratch+30
fmQ = fpScratch+24
cxA = qFence-896
cxB = cxA+16
cxC = cxB+16
cxTmp = cxC+16
cxNorm = cxTmp+16
caPoly = cxNorm+8
caQuot = caPoly+128
caZ = caQuot+128
caF = caZ+16
caD = caF+16
caH = caD+16
caS = caH+16
caT = caS+16
caU = caT+16
caDegree = caU+16
caMinus = caDegree+8
caTwice = caMinus+8
caScale = caTwice+8
caMag = caScale+8
caPrev = caMag+8
caPrior = caPrev+8
caIndex = caPrior+8
caN = caIndex+1
caIter = caN+1
caDrops = caIter+1
caBound = caDrops+1
caPointer = caBound+1
caRadius = caPointer+2
caSeed = caRadius+1
caRestart = caSeed+8

.org fullSlot
    jp caMain
#define FP_SOLVE_TINY 1
#include "fp.inc"
#include "fpsqrt.inc"
#include "cxmath.inc"
caMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld hl,endout
    ld (outptr),hl
    ld hl,0
    ld (attempt),hl
    ld ix,result+510
    xor a
    ld (cxCount),a
    ld (cxValid),a
    ld hl,caRun
    call protect
    jr c,caEnd
    ld a,(cxTask)
    or a
    jr nz,caSuccess
    ld a,(evDim)
    ld hl,cxCount
    cp (hl)
    jr nz,caEnd
    ld hl,result
    ld de,evU
    ld bc,64
    ldir
caSuccess:
    ld a,1
    ld (cxValid),a
caEnd:
    ld a,(cxTask)
    or a
    ld a,evViewBank
    jr z,caDispatch
    ld a,cxDisplay
caDispatch:
    ld (nextBank),a
    jp doneEngine

caRun:
    ld hl,cxData
caRecord:
    ld a,(hl)
    or a
    ret z
    ld (caN),a
    ld de,cxCount
    ld a,(de)
    add a,(hl)
    cp 16
    jp nc,badDiv
    inc hl
    xor a
caCoefficient:
    ld (caIndex),a
    ld e,(hl)
    inc hl
    ld d,(hl)
    inc hl
    push hl
    ex de,hl
    call fpInt
    pop hl
    ld e,(hl)
    inc hl
    ld d,(hl)
    inc hl
    push hl
    ex de,hl
    call fpUnsignedB
    call fpDiv
    ld a,(caIndex)
    call caPolyAt
    ex de,hl
    call fpStore
    pop hl
    ld a,(caIndex)
    inc a
    ld de,caN
    ex de,hl
    cp (hl)
    ex de,hl
    jr c,caCoefficient
    ld (caPointer),hl
    call fpOne
    ld a,(caN)
    call caPolyAt
    ex de,hl
    call fpStore
caNext:
    call caRoot
    call caDeflate
    ld a,(caN)
    or a
    jr nz,caNext
    ld hl,(caPointer)
    jr caRecord
caPolyAt:
    ld hl,caPoly
caAt:
    add a,a
    add a,a
    add a,a
    ld e,a
    ld d,0
    add hl,de
    ret
caZero:
    push de
    call fpClear
    pop de
    call fpStore
    jp fpStore
caRoot:
    ld de,caZ
    call caZero
    ld a,(caPoly+6)
    or a
    ret z
    ld a,(caN)
    cp 1
    jr nz,caInit
    ld hl,caPoly
    call fpLoad
    call fpNeg
    ld de,caZ
    jp fpStore
caInit:
    call caSmall
    ld de,caDegree
    call fpStore
    call fpTwice
    ld de,caTwice
    call fpStore
    ld a,(caN)
    dec a
    call caSmall
    ld de,caMinus
    call fpStore
    ; The nearest zero is at most the geometric mean |p0|^(1/n).
    ; Bound escapes from near-stationary points by a few times this
    ; scale. Use true floor even for a negative binary exponent.
    ld a,(caPoly+6)
    sub 128
    ld hl,caN
    ld b,128
    jr c,caSmallScale
caBigScale:
    sub (hl)
    jr c,caAdjust
    inc b
    jr caBigScale
caAdjust:
    add a,(hl)
    jr caHaveScale
caSmallScale:
    dec b
    add a,(hl)
    jr nc,caSmallScale
caHaveScale:
    ; Use the remainder to interpolate a starting magnitude inside
    ; the octave. Different restarts also change the angle.
    ld c,a
    ld a,b
    ld (caRadius),a
    ld a,c
    add a,a
    inc a
    ld c,a
    add a,a
    add a,c
    call caSmall
    ld a,(caN)
    add a,a
    add a,a
    add a,a
    call fpSmallB
    call fpDiv
    ld hl,fpConst1
    call fpLoadB
    call fpAdd
    ld a,(caRadius)
    sub 132
    ld e,a
    sbc a,a
    ld d,a
    call fmScale
    ld de,caSeed
    call fpStore
    xor a
    ld (caRestart),a
    ld (caIter),a
caStep:
    call checkStop
    ld hl,caIter
    inc (hl)
    ld a,(hl)
    cp 33
    jp nc,badDiv
    cp 17
    jp z,caDisplace
    ; Suppress round-off components before squaring them can
    ; underflow in a subsequent Horner step (near the axes).
    ld hl,caZ
    call caMagnitude
    sub 47
    push af
    ld hl,caZ+6
    call caPrune
    pop af
    ld hl,caZ+14
    call caPrune
    call caHorner
    ld hl,caF
    call caExponent
    ret z
    ; S^2=(n-1) ((n-1) D^2 - 2 n F H), H=P''/2.
    cxop(caS,caD,cxMul,caD)
    cxop(caS,caS,cxScale,caMinus)
    cxop(caU,caF,cxMul,caH)
    cxop(caU,caU,cxScale,caTwice)
    cxop(caS,caS,cxMinus,caU)
    cxop(caS,caS,cxScale,caMinus)
    ld hl,caS
    call cxSquareRoot
    ld de,caS
    call cxStore
    ; Pick the larger denominator by the dot product of S and D.
    fbin(caT,caD,fpMul,caS)
    fbin(caT+8,caD+8,fpMul,caS+8)
    fbin(caT,caT,fpAdd,caT+8)
    ld a,(caT+7)
    or a
    ld hl,caS
    call nz,cxNegate
    cxop(caT,caD,cxPlus,caS)
    ld hl,caT
    call caExponent
    jr nz,caDen
caDisplace:
    ld hl,caRestart
    ld a,(hl)
    inc (hl)
    and 7
    add a,a
    ld e,a
    ld d,0
    ld hl,caAngles
    add hl,de
    ld c,(hl)
    inc hl
    ld b,(hl)
    push bc
    ld a,c
    call caSeedPart
    ld de,caZ
    call fpStore
    pop bc
    ld a,b
    call caSeedPart
    ld de,caZ+8
    call fpStore
    jp caStep
caAngles:
    .db 15,5,-11,12,4,-15,-14,-8,7,14,14,-9,-6,15,-16,2
caSeedPart:
    ld l,a
    add a,a
    sbc a,a
    ld h,a
    call fpInt
    ld hl,caSeed
    call fpLoadB
    jp fpMul
caDen:
    cxop(caU,caF,cxScale,caDegree)
    cxop(caU,caU,cxDivide,caT)
    cxop(caZ,caZ,cxMinus,caU)
    ld a,(caN)
    cp 2
    ret z
    ld hl,caZ
    call caExponent
    ld hl,caRadius
    sub (hl)
    jr c,caClose
    cp 2
    jp nc,caDisplace
caClose:
    ld hl,caZ
    call caMagnitude
    sub 39
    ld b,a
    ld hl,caU
    call caExponent
    cp b
    jp nc,caStep
    ret
caPrune:
    cp (hl)
    ret c
    ld de,-6
    add hl,de
    push hl
    call fpClear
    pop de
    jp fpStore
caSmall:
    ld l,a
    ld h,0
    jp fpInt
caMagnitude:
    call caExponent
    cp 128
    ret nc
    ld a,128
    ret
caExponent:
    ld de,6
    add hl,de
    ld a,(hl)
    ld de,8
    add hl,de
    cp (hl)
    jr nc,caMax
    ld a,(hl)
caMax:
    or a
    ret
caHorner:
    ld hl,caZ
    call caExponent
    jr nz,caFull
    ld hl,caPoly
    ld de,caF
    ld b,3
caAtZero:
    push bc
    call fpCopy
    push hl
    push de
    call fpClear
    pop de
    call fpStore
    pop hl
    pop bc
    djnz caAtZero
    ret
caFull:
    ld de,caH
    call caZero
    ld de,caD
    call caZero
    ld de,caF
    call caZero
    call fpOne
    ld de,caF
    call fpStore
    ld a,(caN)
caEval:
    dec a
    ld (caIndex),a
    cxop(caH,caH,cxMul,caZ)
    cxop(caH,caH,cxPlus,caD)
    cxop(caD,caD,cxMul,caZ)
    cxop(caD,caD,cxPlus,caF)
    cxop(caF,caF,cxMul,caZ)
    ld a,(caIndex)
    call caPolyAt
    call fpLoadB
    ld hl,caF
    call fpLoad
    call fpAdd
    ld de,caF
    call fpStore
    ld a,(caIndex)
    or a
    jr nz,caEval
    ret
caEmit:
    ld a,(cxCount)
    cp 15
    jp nc,badDiv
    ld hl,cxCount
    inc (hl)
    add a,a
    ld hl,result
    call caAt
    ex de,hl
    ld hl,caZ
    jp cxCopy

; Divide by X-r or X^2-2Re(r)X+|r|^2. Require the one or two
; remainders to be small relative to the original coefficients.
caDeflate:
    ld hl,caZ
    call caMagnitude
    sub 36
    ld hl,caZ+14
    cp (hl)
    jr c,caPair
    call fpClear
    ld de,caZ+8
    call fpStore
    ld de,caMag
    call fpStore
    call caEmit
    ld hl,caZ
    ld de,caScale
    call fpCopy
    ld a,1
    jr caSynthetic
caPair:
    ld hl,caZ+6
    cp (hl)
    jr c,caKeep
    call fpClear
    ld de,caZ
    call fpStore
caKeep:
    call caEmit
    ld hl,caZ+15
    ld a,(hl)
    xor $80
    ld (hl),a
    call caEmit
    ld hl,caZ
    call fpLoad
    call fpTwice
    ld de,caScale
    call fpStore
    ld hl,caZ
    call cxNormOf
    ld de,caMag
    call fpStore
    ld a,2
caSynthetic:
    ld (caDrops),a
    ld de,caPrev
    call caZero
    ld a,128
    ld (caBound),a
    ld a,(caN)
caDescend:
    ld (caIndex),a
    fbin(caT,caScale,fpMul,caPrev)
    fbin(caT+8,caMag,fpMul,caPrior)
    fbin(caT,caT,fpSub,caT+8)
    ld a,(caIndex)
    call caPolyAt
    call fpLoad
    ld a,(fpAE)
    ld hl,caBound
    cp (hl)
    jr c,caNoChange
    ld (hl),a
caNoChange:
    ld hl,caT
    call fpLoadB
    call fpAdd
    ld hl,caPrev
    ld de,caPrior
    call fpCopy
    ld a,(caIndex)
    ld hl,caDrops
    sub (hl)
    jr c,caCheck
    ld hl,caQuot
    call caAt
    ex de,hl
    call fpStore
    jr caShift
caCheck:
    ld a,(caBound)
    sub 27
    ld hl,fpAE
    cp (hl)
    jp c,badDiv
    call fpClear
caShift:
    ld de,caPrev
    call fpStore
    ld a,(caIndex)
    or a
    jr z,caReduce
    dec a
    jp caDescend
caReduce:
    ld hl,caQuot
    ld de,caPoly
    ld bc,128
    ldir
    ld a,(caN)
    ld hl,caDrops
    sub (hl)
    jp c,badDiv
    ld (caN),a
    ret
