; Limits for a single extended function of a certified real affine
; argument. Endpoints use the same primitive as the ordinary integrator.
; A log singularity inside the interval is integrated on both sides only
; when the primitive is continuous there. No principal values.
#include "shared.inc"
#include "change.inc"
#define NEW_INTEGRAL 1
.org mathSlot
    jp xlMain
    jp tNo
    jp tNo
#include "definite.inc"
xlTag = base+57
xlRate = base+58
xlBad = base+60
xlMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld hl,xlRun
    call protect
    jr nc,xlPassed
    ld de,errDiv
    or a
    sbc hl,de
    jp z,xlOutside
    jp dfUncertain
xlPassed:
    ld a,(xlBad)
    or a
    jp nz,dfDiverges
    ld a,(tCount)
    ld (tMark),a
    ld a,48
    jp dfNext
xlOutside:
    ld hl,xlReal
    jp dfError
xlReal: .db "INT=OUTSIDE REAL DOMAIN",0
xlRun:
    xor a
    ld (xlBad),a
    ld (dfPolicy),a
    ld a,(dfRaw)
    call tGet
    ld (xlTag),a
    ld a,b
    call oRange
    ld hl,(oSlopeN)
    ld de,(oSlopeD)
    call mkRational
    ld (xlRate),a
    ld a,(dfLoTag)
    ld hl,(oLeftNum)
    ld de,(oLeftDen)
    call xlSide
    jr nc,xlUpper
    ld (dfAtLo),a
    ld hl,dfPolicy
    set 0,(hl)
xlUpper:
    ld a,(dfHiTag)
    ld hl,(oRightNum)
    ld de,(oRightDen)
    call xlSide
    ret nc
    ld (dfAtHi),a
    ld hl,dfPolicy
    set 1,(hl)
    or a
    ret
xlSide:
    cp 2
    jp z,xlInfinite
    ld a,(xlTag)
    cp 'c'
    jr z,xlEi
    cp 'e'
    jr z,xlCi
    cp 8
    jr z,xlLog
    cp 'b'
    jr z,xlClosed
    cp $80
    jr z,xlClosed
    cp $87
    jr z,xlAtanh
    cp 'w'
    jr z,xlDilog
    cp $86
    jr z,xlAcosh
    cp 'x'
    jr z,xlLambert
    call xlEntire
    jr xlOrdinary
xlLambert:
    ; The outward range pass can reject a valid affine cancellation.
    ; Re-check the actual endpoints using the exact branch comparison.
    call kCheckW
    jr xlOrdinary
xlAcosh:
    bit 7,h
    jp nz,xlOutside
    or a
    sbc hl,de
    jp c,xlOutside
    jr xlOrdinary
xlClosed:
    call absolute
    or a
    sbc hl,de
    jr z,xlOrdinary
    jp nc,xlOutside
xlOrdinary:
    or a
    ret
xlEi:
    ld a,h
    or l
    ret nz
    ; lim u*Ei(u) - exp(u) = -1.
    ld a,1
    call mkNegate
    jr xlScale
xlCi:
    bit 7,h
    jp nz,xlOutside
xlLog:
    ld a,h
    or l
    ret nz
xlZero:
    xor a
    scf
    ret
xlAtanh:
    call absolute
    or a
    sbc hl,de
    jr c,xlOrdinary
    jp nz,xlOutside
    ; u*atanh(u)+ln(1-u^2)/2 -> ln(2) at either endpoint.
    ld b,2
    ld c,0
    ld a,4
    call tIntern
    jr xlScale
xlDilog:
    bit 7,h
    jr nz,xlOrdinary
    or a
    sbc hl,de
    jr c,xlOrdinary
    jp nz,xlOutside
    ; u*Li2(u)-(1-u)*ln(1-u)-u -> pi^2/6-1.
    call mkPi
    ld b,a
    ld c,2
    ld a,'^'
    call tMake
    push af
    ld bc,6
    call tConst
    pop bc
    call mkOver
    ld b,a
    ld c,1
    ld a,'-'
    call tMake
xlScale:
    ld b,a
    ld a,(xlRate)
    call mkOver
    scf
    ret

xlInfinite:
    ld a,(xlTag)
    cp 'c'
    jr z,xlEiInf
    cp 'e'
    jr z,xlCiInf
    cp 'b'
    jp z,xlOutside
    cp $80
    jp z,xlOutside
    cp $87
    jp z,xlOutside
    cp $86
    jr z,xlPosInf
    cp 'x'
    jr z,xlPosInf
    cp 'w'
    jr z,xlNegInf
    call xlEntire
    jr xlMark
xlEntire:
    ld hl,xlDivergent
    ld d,a
xlScan:
    ld a,(hl)
    inc hl
    or a
    jp z,tNo
    cp d
    jr nz,xlScan
    ret
xlMark:
    ld a,1
    ld (xlBad),a
    or a
    ret
xlEiInf:
    bit 7,h
    jp nz,xlZero
    jr xlMark
xlCiInf:
    bit 7,h
    jp nz,xlOutside
    jp xlZero
xlPosInf:
    bit 7,h
    jp nz,xlOutside
    jr xlMark
xlNegInf:
    bit 7,h
    jp z,xlOutside
    jr xlMark
xlDivergent: .db 8,'a','l','m','o','p','d','u',$81,$82,$83,$84,$85,0
#include "affine.inc"
#include "eval.inc"
#include "construct.inc"
#include "wrange.inc"
