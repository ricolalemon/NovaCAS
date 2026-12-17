; Classify singular intervals structurally. Never use a Cauchy
; principal value for a divergent ordinary improper integral.
#include "shared.inc"
#include "change.inc"
#define NEW_INTEGRAL 1
.org mathSlot
    jp oMain
    jp tNo
    jp tNo
#include "definite.inc"
oMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld hl,oClassify
    call protect
    jp c,oNext
    jp dfIntegrate
oNext:
    ld a,dfImproperBank
    jp dfNext
oClassify:
    ld a,(dfRaw)
    call tGet
    cp 4
    jp z,oLog
    cp 6
    jp z,oRadical
    cp 3
    jp z,oTangent
    cp 7
    jr z,oReciprocal
    cp '^'
    jr z,oSignedPower
    cp '/'
    jp nz,tNo
    push bc
    ld a,b
    call oConstant
    ld a,h
    or l
    jp z,tNo
    pop bc
    ld b,c
oReciprocal:
    ld a,b
    push af
    call tGet
    cp 6
    jp z,oRadDen
    cp '^'
    jr z,oPositivePower
    pop af
    ld c,0
    jr oPole
oPositivePower:
    pop af
    ld a,c
    push bc
    call oConstant
    bit 7,h
    jp nz,tNo
    jr oCheckPower
oSignedPower:
    ld a,c
    push bc
    call oConstant
    bit 7,h
    jp z,tNo
    call negative
oCheckPower:
    dec de
    ld a,d
    or e
    jp nz,tNo
    ld a,h
    or l
    jp z,tNo
    pop bc
    dec hl
    ld a,h
    or l
    ld c,a
    ld a,b
oPole:
    push bc
    call oRange
    call oSameSide
    jp nz,dfDiverges
    pop bc
    call oInfMask
    ret z
    inc c
    dec c
    jp z,dfDiverges
    ; 1/(aX+b)^n has primitive tending to zero for n>1.
    ld (dfPolicy),a
    ret
oLog:
    ld a,b
    call oRange
    call oPositiveRange
    ; u(ln u - 1) -> 0 at the open endpoint u -> 0+.
    ld (dfPolicy),a
    call oInfMask
    jp nz,dfDiverges
    ret
oRadical:
    ld a,b
    call oRange
    call oPositiveRange
    call oInfMask
    jp nz,dfDiverges
    ret
oRadDen:
    pop af
    ld a,b
    push af
    call tGet
    cp '-'
    jr nz,oRadLinear
    dec b
    jr nz,oRadLinear
    ld a,c
    call tGet
    cp '^'
    jr nz,oRadLinear
    ld a,c
    cp 2
    jr nz,oRadLinear
    pop hl
    ld a,b
    call oRange
    call oInfMask
    jp nz,oOutside
    ld hl,(oLeftNum)
    ld de,(oLeftDen)
    call oInUnit
    ld hl,(oRightNum)
    ld de,(oRightDen)
oInUnit:
    call absolute
    or a
    sbc hl,de
    ret c
    ret z
    jr oOutside
oRadLinear:
    pop af
    call oRange
    call oPositiveRange
    call oInfMask
    jp nz,dfDiverges
    ret
oPositiveRange:
    ld a,(oLeftSign)
    or a
    jr z,oStartsZero
    jp m,oOutside
    ld a,(oRightSign)
    or a
    jp m,oOutside
    ld a,2
    ret z
    xor a
    ret
oStartsZero:
    ld a,(oRightSign)
    or a
    jp m,oOutside
    jp z,tNo
    ld a,1
    ret
oOutside:
    ld hl,oRealMsg
    jp dfError
oRealMsg: .db "INT=OUTSIDE REAL DOMAIN",0
oSameSide:
    ld a,(oLeftSign)
    or a
    jr z,oNotSafe
    ld hl,oRightSign
    cp (hl)
    ret
oNotSafe:
    inc a
    ret

; A tangent pole occurs when u/pi+1/2 is integral or passes an
; integer. For rational radian arguments bracket pi between 333/106
; and 22/7. Only accept if the resulting floors agree.
oTangent:
    ld a,b
    call oAffine
    call oInfMask
    jp nz,dfDiverges
    ld a,(dfLo)
    ld b,a
    ld a,(dfLoTag)
    ld hl,(dfLoN)
    ld de,(dfLoD)
    call oHalfPeriod
    push hl
    ld a,(dfHi)
    ld b,a
    ld a,(dfHiTag)
    ld hl,(dfHiN)
    ld de,(dfHiD)
    call oHalfPeriod
    pop de
    or a
    sbc hl,de
    jp nz,dfDiverges
    ret
oHalfPeriod:
    or a
    jr z,oRadians
    push hl
    push de
    xor a
    call oAtRational
    or a
    jp nz,tNo
    pop de
    pop hl
    call fKeep
    ld hl,(oSlopeN)
    ld de,(oSlopeD)
    call fTimes
    call oFloor
    jp z,dfDiverges
    ret
oRadians:
    ld a,b
    call oAtRational
    push hl
    push de
    call fKeep
    ld hl,106
    ld de,333
    call fTimes
    call oFloor
    jp z,tNo
    pop bc
    ld (fBelow),bc
    pop bc
    ld (fLeft),bc
    push hl
    ld hl,7
    ld de,22
    call fTimes
    call oFloor
    jp z,tNo
    pop de
    or a
    sbc hl,de
    jp nz,tNo
    ex de,hl
    ret
oFloor:
    call fKeep
    ld hl,1
    ld de,2
    call fPlus
    bit 7,h
    push af
    call absolute
    call divide
    pop af
    jr z,oRemainder
    call negative
    ld a,b
    or c
    ret z
    dec hl
oRemainder:
    ld a,b
    or c
    ret
#include "affine.inc"
#include "eval.inc"
