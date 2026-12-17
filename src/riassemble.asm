#include "shared.inc"
#include "change.inc"
#define NEW_INTEGRAL 1
.org fullSlot
    jp raMain
    jp tNo
    jp tNo
#include "ristate.inc"
raMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld a,(riVia)
    cp riRational
    jr nz,raReady
    ld hl,raSeed
    ld de,lcd
    ld bc,15
    ldir
    ld a,5
    ld (tCount),a
    ld (tMark),a
raReady:
    ld hl,lcd+288
    ld de,riTail
    ld bc,96
    ldir
    ld hl,riTransfer
    ld bc,108
    ldir
    ld hl,riTransfer
    ld de,riTransfer+1
    ld bc,107
    ld (hl),' '
    ldir
    ld hl,raCompute
    call protect
    jp c,riRestore
    ld a,(riVia)
    cp riDefinite
    jr nz,raWhole
    ld a,(raSum)
    ld (uSum),a
    ld a,dfEndpointBank
    jp riNext
raWhole:
    cp riRational
    ld a,(raSum)
    jr nz,raResume
    ld (uSum),a
    ld a,6
    ld (uState),a
    ld a,26
    jp riNext
raResume:
    ld (pResult),a
    ld a,5
    ld (uState),a
    ld a,23
    jp riNext
raSeed: .db 0,0,0, 0,0,1, 0,0,2, 0,0,3, 'X',0,0
raSum = lcd+288
raI = lcd+289
raOrder = lcd+290
raNum = lcd+291
raDen = lcd+292
raSign = lcd+293
raLoad:
    ld c,(hl)
    inc hl
    ld b,(hl)
    inc hl
    ld e,(hl)
    inc hl
    ld d,(hl)
    ld h,b
    ld l,c
    ld a,h
    or l
    ret
raBuild:
    xor a
    ld (raSum),a
    ld a,16
raPolynomial:
    ld (raI),a
    dec a
    add a,a
    add a,a
    ld e,a
    ld d,0
    ld hl,riPoly
    add hl,de
    call raLoad
    jr z,raPolyNext
    call fKeep
    ld a,(raI)
    ld l,a
    ld h,0
    ld d,h
    ld e,l
    ld hl,1
    call fTimes
    push hl
    push de
    ld b,4
    ld a,(raI)
    call raPower
    pop de
    pop hl
    call raAcc
raPolyNext:
    ld a,(raI)
    dec a
    jr nz,raPolynomial
    ld ix,riRemainders
    ld a,(riLength)
    or a
    jp z,raQuadratics
raLinear:
    ld (raI),a
    ld a,(ix+5)
    or (ix+6)
    jr z,raAdvance
    push ix
    pop hl
    call raLoad
    call negative
    call raShift
    ld b,a
    ld a,(ix+4)
    dec a
    jr nz,raInverse
    ld c,0
    ld a,8
    call tMake
    push af
    call raWeight
    pop af
    call raAcc
    jr raAdvance
raInverse:
    ld (raOrder),a
    call raPower
    ld (raDen),a
    call raWeight
    call fKeep
    ld a,(raOrder)
    ld e,a
    ld d,0
    ld hl,-1
    call fTimes
    ld a,1
    call raDivide
raAdvance:
    ld de,9
    add ix,de
    ld a,(raI)
    dec a
    jr nz,raLinear
#include "raquad.inc"
raWeight:
    push ix
    pop hl
    ld de,5
    add hl,de
    jp raLoad
raShift:
    bit 7,h
    ld a,'+'
    jr z,raOffset
    call negative
    ld a,'-'
raOffset:
    push af
    call mkRational
    ld c,a
    ld b,4
    pop af
    jp tMake
raPower:
    cp 1
    jr nz,raPowWide
    ld a,b
    ret
raPowWide:
    push bc
    ld c,a
    ld b,0
    call tConst
    pop bc
    ld c,a
    ld a,'^'
    jp tMake
; Add a signed coefficient times an expression. Keep a single sign
; at the sum and a single division for a rational coefficient.
raAcc:
    ld (raNum),a
    ld a,1
    ld (raDen),a
    ld a,(raNum)
raDivide:
    ld (raNum),a
    ld a,h
    or l
    ret z
    ld a,h
    ld (raSign),a
    call absolute
    push de
    call mkInteger
    ld b,a
    ld a,(raNum)
    call mkTimes
    pop hl
    push af
    call mkInteger
    ld b,a
    ld a,(raDen)
    call mkTimes
    pop bc
    call mkOver
raSigned:
    ld c,a
    ld a,(raSum)
    ld b,a
    ld a,(raSign)
    bit 7,a
    ld a,'+'
    jr z,raCombine
    ld a,'-'
raCombine:
    call tMake
    ld (raSum),a
    ret
#include "raquart.inc"
#include "construct.inc"

#include "ralimit.inc"
