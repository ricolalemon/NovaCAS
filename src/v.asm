; Evaluate finite and infinite intervals using real affine transforms
; of the exponential, Gaussian, Cauchy and Dirichlet integrals. The
; endpoint overrides are actual limits of the displayed primitive.
#include "shared.inc"
#include "change.inc"
#define NEW_INTEGRAL 1
.org mathSlot
    jp vvMain
    jp tNo
    jp tNo
#include "definite.inc"
vvAmp = base+56
vvShape = base+57
vvRoot = base+58
vvScale = base+60
vvKind = base+61
vvExp = base+62
vvDen = base+63
vvHalf = base+64
vvConstant = base+65
vvQuadratic = base+66
vvShift = base+67
vvMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld a,(tMark)
    ld (tCount),a
    ld hl,vvDispatch
    call protect
    jp c,vvMiss
    ld a,dfEndpointBank
    jp dfNext
vvMiss:
    ld a,(tMark)
    ld (tCount),a
    xor a
    ld (dfPolicy),a
    ld a,(dfChecked)
    or a
    jp nz,dfIntegrate
    ld a,35
    jp dfNext
vvDispatch:
    call oInfMask
    ld (dfPolicy),a
    ld a,1
    ld (vvAmp),a
    ld (vvConstant),a
    ld a,(dfRaw)
    ld (vvRoot),a
    call tGet
    cp 5
    jp z,vvExponential
    cp '*'
    jr z,vvFactor
    cp 7
    jr z,vvRecip
    cp '/'
    jp nz,tNo
    ld a,c
    ld (vvDen),a
    push bc
    ld a,b
    call tGet
    cp 1
    jp z,vvSinc
    pop bc
    ld a,b
    ld (vvAmp),a
    ld b,c
vvRecip:
    ld a,b
    call tGet
    cp '+'
    jp nz,tNo
    push bc
    ld a,b
    call tGet
    pop bc
    jr z,vvPlain
    cp '/'
    jr z,vvPlain
    ld a,b
    ld b,c
    ld c,a
vvPlain:
    ld a,b
    ld (vvConstant),a
    call vvPositive
    ld a,'a'
    ld (vvKind),a
    ld a,c
    jp vvSquare
vvFactor:
    push bc
    ld a,b
    call tGet
    pop bc
    cp 5
    jr nz,vvFactorRight
    ld a,b
    ld b,c
    ld c,a
vvFactorRight:
    ld a,b
    ld (vvAmp),a
    ld a,c
    ld (vvRoot),a
    call tGet
    cp 5
    jp nz,tNo
vvExponential:
    ld a,b
    ld (vvExp),a
    call tGet
    cp '-'
    jr nz,vvCheckCoeff
    inc b
    dec b
    jr nz,vvLinear
    ld a,c
    push af
    call tGet
    pop de
    cp '^'
    jr z,vvNegativeSquare
    cp '*'
    jr nz,vvLinear
    push de
    ld a,c
    call tGet
    pop de
    cp '^'
    jr nz,vvLinear
vvNegativeSquare:
    ld a,'l'
    ld (vvKind),a
    ld a,d
    jp vvSquare
vvCheckCoeff:
    cp '^'
    jr nz,vvCheckScaled
    ld a,(vvExp)
    call vvReadSquare
    jr vvIncreasing
vvCheckScaled:
    cp '*'
    jr nz,vvLinear
    push bc
    ld a,c
    call tGet
    pop bc
    cp '^'
    jr nz,vvLinear
    ld a,'l'
    ld (vvKind),a
    ld a,(vvExp)
    call vvReadSquare
    ld a,(vvQuadratic)
    call oConstant
    bit 7,h
    jr z,vvIncreasing
    call negative
    call mkRational
    ld (vvQuadratic),a
    jp vvHaveSquare
vvIncreasing:
    ld a,(dfPolicy)
    or a
    jp z,tNo
    ld a,(vvAmp)
    call vvNonzero
    ld a,(vvShape)
    call oAffine
    jp dfDiverges
vvLinear:
    ld a,(vvExp)
    call oAffine
    ld a,(vvAmp)
    call vvNonzero
    ld a,(dfPolicy)
    bit 0,a
    ld hl,(dfLoN)
    call nz,vvDecay
    ld a,(dfPolicy)
    bit 1,a
    ld hl,(dfHiN)
    call nz,vvDecay
    ld hl,(oSlopeN)
    ld de,(oSlopeD)
    call mkRational
    ld c,a
    ld a,(vvAmp)
    ld b,a
    ld a,'/'
    call tMake
    ld b,a
    ld a,(vvRoot)
    call mkTimes
    ld (uSum),a
    ret
vvDecay:
    ld a,(oSlopeN+1)
    xor h
    ret m
    jp dfDiverges
vvPositive:
    push bc
    call oConstant
    bit 7,h
    jp nz,tNo
    ld a,h
    or l
    jp z,tNo
    pop bc
    ret
vvNonzero:
    call oConstant
    ld a,h
    or l
    jp z,tNo
    ret
vvSquare:
    call vvReadSquare
    ld a,(vvQuadratic)
    call vvPositive
vvHaveSquare:
    ld a,(vvAmp)
    call vvNonzero
    ld a,(vvShape)
    call oAffine
    ; z = sqrt(q/c). The Cauchy scale is amp/(a*c*z).
    ; The Gaussian has c=1 and an extra factor sqrt(pi)/2.
    ld a,(vvQuadratic)
    ld b,a
    ld a,(vvConstant)
    call mkOver
    call vvSqrt
    ld (vvShift),a
    ld hl,(oSlopeN)
    ld de,(oSlopeD)
    call mkRational
    ld b,a
    ld a,(vvConstant)
    call mkTimes
    ld b,a
    ld a,(vvShift)
    call mkTimes
    ld c,a
    ld a,(vvAmp)
    ld b,a
    ld a,'/'
    call tMake
    ld (vvScale),a
    ld a,(vvKind)
    cp 'l'
    jr nz,vvCauchy
    call mkPi
    call mkRoot
    ld b,a
    ld a,2
    call mkOver
    ld b,a
    ld a,(vvScale)
    call mkTimes
    ld (vvScale),a
    jr vvLimit
vvCauchy:
    call vvPiHalf
vvLimit:
    ld (vvHalf),a
    ld a,(vvShift)
    ld b,a
    ld a,(vvShape)
    call mkTimes
    jp vvPrimitive
vvReadSquare:
    push af
    call tGet
    cp '*'
    jr nz,vvBareSquare
    pop de
    ld a,b
    ld (vvQuadratic),a
    ld a,c
    jr vvGetSquare
vvBareSquare:
    ld a,1
    ld (vvQuadratic),a
    pop af
vvGetSquare:
    call tGet
    cp '^'
    jp nz,tNo
    ld a,c
    cp 2
    jp nz,tNo
    ld a,b
    ld (vvShape),a
    ret
vvSqrt:
    cp 1
    ret z
    jp mkRoot
vvPiHalf:
    call mkPi
    ld b,a
    ld a,2
    call mkOver
    ld b,a
    ld a,(vvScale)
    jp mkTimes
vvSinc:
    pop de
    ld a,b
    call oAffine
    ld a,(vvDen)
    cp 4
    jr nz,vvSincU
    xor a
    call oAtRational
    or a
    jp nz,tNo
    ld a,1
    jr vvSincScale
vvSincU:
    ld hl,oArg
    cp (hl)
    jp nz,tNo
    ld hl,(oSlopeN)
    ld de,(oSlopeD)
    call mkRational
    ld c,a
    ld b,1
    ld a,'/'
    call tMake
vvSincScale:
    ld (vvScale),a
    call vvPiHalf
    ld (vvHalf),a
    ld a,'d'
    ld (vvKind),a
    ld a,(oArg)
vvPrimitive:
    ld b,a
    ld c,0
    ld a,(vvKind)
    call tIntern
    ld b,a
    ld a,(vvScale)
    call mkTimes
    ld (uSum),a
    ld a,(dfPolicy)
    bit 0,a
    jr z,vvUpper
    ld hl,(dfLoN)
    call vvAtInf
    ld (dfAtLo),a
vvUpper:
    ld a,(dfPolicy)
    bit 1,a
    ret z
    ld hl,(dfHiN)
    call vvAtInf
    ld (dfAtHi),a
    ret
vvAtInf:
    ld a,(oSlopeN+1)
    xor h
    ld a,(vvHalf)
    ret p
    jp mkNegate
#include "affine.inc"
#include "eval.inc"
#include "construct.inc"
