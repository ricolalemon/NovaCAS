; Reconstruct small primitive integer affine forms from modular fits.
; Repeated exact division is the certificate for each multiplicity.
; Work from an immutable snapshot, so overflow in a discarded candidate
; never changes a previously verified factor or the current residual.
#include "shared.inc"
#include "spstate.inc"
spWork = qFence-1008
spCeil = qFence
stP = lcd+379
stEnd = lcd+381
stScale = lcd+383
stRow = lcd+384
stTerm = lcd+388
stSeen = lcd+389
.org mathSlot
    jp stMain
stMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld hl,result
    ld de,spWork
    ld bc,(spSize)
    call spCopy
    ld (stEnd),de
    ld a,(spFbase)
    ld c,a
    add a,a
    add a,a
    add a,a
    ld e,a
    ld d,0
    ld hl,spFactors
    add hl,de
    ld (stP),hl
    ld a,(spFcount)
    sub c
    ld (spFnext),a
stGuess:
    ld a,1
    ld (stScale),a
    xor a
    ld (stSeen),a
stNextScale:
    ld hl,stAttempt
    call protect
    ld hl,0
    ld (spRest),hl
    ld hl,(stP)
    ld de,4
    add hl,de
    ld a,(hl)
    or a
    jr nz,stAdvance
    ld hl,stScale
    inc (hl)
    ld a,(hl)
    cp 9
    jr c,stNextScale
stAdvance:
    ld hl,(stP)
    ld de,spStride
    add hl,de
    ld (stP),hl
    ld hl,spFnext
    dec (hl)
    jr nz,stGuess
    ld hl,spWork
    ld de,result
    ld bc,(spSize)
    call spCopy
    ld a,spResumeBank
    ld (nextBank),a
    jp doneEngine
stAttempt:
    ld hl,(stP)
    ld de,stRow
    ld b,4
stConvert:
    push bc
    ld c,(hl)
    ld a,(stScale)
    ld b,a
    xor a
stReduce:
    add a,c
    cp 17
    jr c,stReduced
    sub 17
stReduced:
    djnz stReduce
    cp 9
    jr c,stSmall
    sub 17
stSmall:
    ld (de),a
    inc hl
    inc de
    pop bc
    djnz stConvert
    ld hl,stPoint1
    call stScreen
    ret nz
    ld hl,stPoint2
    call stScreen
    ret nz
stTryAgain:
    ld hl,spWork
    ld (spL),hl
    ld (spDest),hl
    ld hl,(stEnd)
    ld (spR),hl
    push hl
    pop ix
    ld hl,stRow
    xor a
stTermNext:
    ld (stTerm),a
    ld a,(hl)
    inc hl
    or a
    jr z,stSkip
    ld (ix),0
    ld (ix+1),0
    ld (ix+2),0
    ld (ix+3),a
    add a,a
    sbc a,a
    ld (ix+4),a
    ld (ix+5),1
    ld (ix+6),0
    ld a,(stTerm)
    cp 3
    jr z,stDoneKey
    push ix
    ld e,a
    ld d,0
    add ix,de
    ld (ix),1
    pop ix
stDoneKey:
    ld de,7
    add ix,de
stSkip:
    ld a,(stTerm)
    inc a
    cp 4
    jr c,stTermNext
    ld (spE),ix
    call spDivide
    ld hl,(spRest)
    ld a,h
    or l
    ret nz
    ; The quotient lies over the old dividend only on exact success.
    ld (stEnd),ix
    push ix
    pop hl
    ld de,spWork
    or a
    sbc hl,de
    ld (spSize),hl
    ld hl,stRow
    ld de,(stP)
    ld bc,4
    ldir
    ld a,(de)
    inc a
    ld (de),a
    ld hl,(spSize)
    ld de,7
    or a
    sbc hl,de
    jp nz,stTryAgain
    ret
#include "spscreen.inc"
#define TRIAL_DIVISION 1
#include "spops.inc"
#include "fractions.inc"
