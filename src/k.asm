; Evaluate both limits on a DAG. A fresh memo table per bound prevents
; repeated evaluation of common arguments and preserves the primitive.
#include "shared.inc"
#include "change.inc"
.org mathSlot
    jp kMain
    jp tNo
    jp tNo
#include "definite.inc"
kAt = base+43
kMap = lcd+288
kMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld a,(special)
    cp 56
    jp z,kContinuous
    cp 44
    jp z,kConstant
    call clearRows
    xor a
    ld (dfResult),a
    ld hl,kCompute
    call protect
    jr nc,kStoreResult
    ld de,errRange
    or a
    sbc hl,de
    add hl,de
    jp nz,dfError
    ld a,(dfResult)
    inc a
    jp nz,dfError
    ld a,(kAt)
    ld (tCount),a
    jr kShowResult
kStoreResult:
    ld (dfResult),a
kShowResult:
    ld a,dfShowBank
    jp dfNext
#include "compact.inc"
kRoots: .db uSum-base,dfLo-base,dfHi-base,dfAtLo-base,dfAtHi-base,0
kCollect:
    ld a,(tCount)
    cp 40
    ret c
    ld hl,kRoots
    jp gcCompact
kCompute:
    call kCollect
    ld a,(dfPolicy)
    bit 1,a
    ld a,(dfAtHi)
    call nz,kFixed
    ld hl,dfPolicy
    bit 1,(hl)
    jr nz,kGotUpper
    ld a,(dfHi)
    call kLimit
kGotUpper:
    ld (dfAtHi),a
    call kCollect
    ld a,(dfPolicy)
    bit 0,a
    ld a,(dfAtLo)
    call nz,kFixed
    ld hl,dfPolicy
    bit 0,(hl)
    jr nz,kGotLower
    ld a,(dfLo)
    call kLimit
kGotLower:
    ld (dfAtLo),a
    call kCollect
    ld a,(tCount)
    ld (kAt),a
    ld a,255
    ld (dfResult),a
    ld a,(dfAtHi)
    ld b,a
    ld a,(dfAtLo)
    ld c,a
    ld a,'-'
    jp kBuild
kLimit:
    call kFold
    ld (kAt),a
    ld a,(uSum)
#include "kbody.inc"
; The parser has proved there is no free variable in this expression.
; Share the endpoint algebra, including exact rational multiples of PI.
kConstant:
    ld a,1
    ld (base+66),a
    ld hl,kExact
    call protect
    jr nc,kContinue
    ld de,errDiv
    or a
    sbc hl,de
    add hl,de
    jp z,parseError
kContinue:
    ld a,42
    jp dfNext
kExact:
    ld a,(tRoot)
    call kFixed
    ld (tRoot),a
    ld a,(tCount)
    ld (tMark),a
    ld a,(tRoot)
    call moGet
    ret c
    ld a,h
    or l
    ret z
    ld a,2
    ld (base+66),a
    ret

#include "kdomain.inc"
kContinuous:
    ld a,(dfLo)
    ld (kAt),a
    ld hl,kEvaluate
    call protect
    jr c,kCondDone
    ld (dfResult),a
kCondDone:
    ld a,57
    jp dfNext
kEvaluate:
    ld a,(dfRaw)
    jp kFixed
