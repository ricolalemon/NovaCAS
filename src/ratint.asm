; Decompose an arbitrary rational integrand over Q without disturbing
; the enclosing substitution, linearity stack, bound nodes or cards.
#include "shared.inc"
#include "change.inc"
#define RI_ENABLED 1
#define NEW_INTEGRAL 1
rrWork = qFence-1792
#include "rpstate.inc"
#include "rfstate.inc"
.org fullSlot
    jp riMain
#include "ristate.inc"
riMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld a,(special)
    ld (riVia),a
    cp riInside
    jr z,riStart
    cp rfSplitBank
    jp z,riApart
    cp riDefinite
    jr nz,riCheckQuick
    ld a,(tMark)
    ld (tCount),a
    ld a,(dfRaw)
    ld (uTerm),a
    jr riStart
riCheckQuick:
    cp riRational
    jr nz,riLate
    ld hl,lcd+300
    ld de,riBackup
    ld bc,36
    ldir
    jr riStart
riLate:
    ld a,(uMark)
    ld (tCount),a
    xor a
    ld (uVar),a
riStart:
    ld hl,(outptr)
    ld de,riTransfer+1
    or a
    sbc hl,de
    jp nc,riRestore
    ld hl,riSplit
    call protect
    jp c,riRestore
    ld a,riBuildBank
    jp riNext
riSplit:
    ld a,(riVia)
    cp riRational
    jr z,riFast
    ld ix,rrWork
    cp riInside
    ld a,(uExpr)
    jr z,riRead
    ld a,(uTerm)
riRead:
    call rrRead
    jr riFactor
riFast:
    ld ix,riBackup
    ld hl,rpN
    call riConvert
    ld de,18
    add ix,de
    ld hl,rpD
    call riConvert
riFactor:
    xor a
    ld (rfCount),a
    ld (rfIncomplete),a
    ld (riNumQuad),a
    ld (riHas4),a
    call rfCompute
    ld a,(rfIncomplete)
    or a
    call nz,riQuadratics
    ld a,(riVia)
    cp riDefinite
    call z,riCheckInterval
    ld a,(riNumQuad)
    ld (riQuadCount),a
    ld a,(riHas4)
    ld (riQuartic),a
    ld hl,rpG
    ld de,riPoly
    call rpMove
    ld a,(rfCount)
    ld (riLength),a
    ld hl,rfList
    ld de,riRemainders
    ld bc,135
    ldir
    ld hl,riTail
    ld de,lcd+288
    ld bc,96
    ldir
    ld de,riTransfer
    ld bc,108
    ldir
    ret
; Copy a legacy degree-seven vector with a common denominator.
riConvert:
    push hl
    call rpClear
    pop bc
    ld e,(ix+16)
    ld d,(ix+17)
    ld (riSDen),de
    push ix
    ld a,8
riConvertNext:
    push af
    ld l,(ix)
    ld h,(ix+1)
    ld de,(riSDen)
    call reduce
    call rpPut
    inc bc
    inc ix
    inc ix
    pop af
    dec a
    jr nz,riConvertNext
    pop ix
    ret
riSDen = lcd+400
#include "riquad.inc"
#include "rpread.inc"
#include "rfcore.inc"
#include "rpbase.inc"
#include "rpops.inc"
#include "fractions.inc"

#include "riinterval.inc"

#include "riapart.inc"
