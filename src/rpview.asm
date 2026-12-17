; APART. A non-split higher degree denominator remains visible.
; The original denominator is shown even if a residue cancelled.
#include "shared.inc"
#include "opstate.inc"
#include "rpstate.inc"
#include "rfstate.inc"
rvStore = qFence-256
rvPoly = rvStore
rvNumer = rvStore+64
rvDenom = rvStore+128
rvOriginal = rvStore+192
rvSeen = lcd+380
rvI = lcd+381
.org mathSlot
    ld (oldsp),sp
    ld sp,stacktop
    ld hl,rpG
    ld de,rvPoly
    call rpMove
    ld hl,rpN
    ld de,rvNumer
    ld bc,128
    ldir
    ld hl,rpM
    ld de,rvOriginal
    call rpMove
    call clearRows
    ld hl,rvCompute
    call protect
    jr nc,rvCheck
    push hl
    call clearRows
    pop hl
    call puts
    call newline
rvCheck:
    ld a,(lines)
    cp 25
    jp c,doneEngine
    call clearRows
    ld hl,rvLimit
    call puts
    call newline
    jp doneEngine
rvCompute:
    ld a,'Y'
    call tag
    xor a
    ld (rvSeen),a
    ld hl,rvPoly
    call rpDegree
    jp m,rvPoles
    ld hl,rvPoly
    call rpWrite
    call rvMark
rvPoles:
    ld ix,rfList
    ld a,(rfCount)
    or a
    jp z,rvResidual
rvEach:
    ld (rvI),a
    ld l,(ix+5)
    ld h,(ix+6)
    ld a,h
    or l
    jr z,rvAdvance
    bit 7,h
    jr z,rvPos
    call minus
    call negative
    jr rvScale
rvPos:
    call rvPlus
rvScale:
    call number
    call slash
    ld l,(ix+7)
    ld h,(ix+8)
    ld a,h
    or a
    jr nz,rvOuter
    ld a,l
    dec a
    jr z,rvBase
rvOuter:
    call number
    call slash
rvBase:
    ld l,(ix)
    ld h,(ix+1)
    ld a,h
    or l
    jr nz,rvRoot
    call symbolX
    jr rvExp
rvRoot:
    call bracket
    call symbolX
    bit 7,h
    jr z,rvMinus
    call plusSign
    call negative
    jr rvAbs
rvMinus:
    call minus
rvAbs:
    ld e,(ix+2)
    ld d,(ix+3)
    call frac
    call endBracket
rvExp:
    ld a,(ix+4)
    dec a
    jr z,rvHave
    ld a,'^'
    call put
    ld l,(ix+4)
    ld h,0
    call number
rvHave:
    call rvMark
rvAdvance:
    ld de,9
    add ix,de
    ld a,(rvI)
    dec a
    jp nz,rvEach
rvResidual:
    ld a,(rfQuadratics)
    or a
    jp nz,rvQuadratics
    ld hl,rvNumer
    call rpDegree
    jp m,rvFinish
    call rvPlus
    call bracket
    ld hl,rvNumer
    call rpWrite
    call endBracket
    call slash
    call bracket
    ld hl,rvDenom
    call rpWrite
    call endBracket
    call rvMark
rvFinish:
    ld a,(rvSeen)
    or a
    call z,rpWriteZero
    call newline
    ld a,(rfDenDegree)
    or a
    ret z
    ld hl,rvIf
    call puts
    ld hl,rvOriginal
    call rpWrite
    ld hl,rvNonzero
    call puts
    call newline
    ld a,(rfIncomplete)
    or a
    ret z
    ld hl,rvPartial
    call puts
    jp newline
rvMark:
    ld a,1
    ld (rvSeen),a
    ret
rvPlus:
    ld a,(rvSeen)
    or a
    ret z
    jp plusSign
rvIf: .db "IF ",0
rvNonzero: .db "!=0",0
rvLimit: .db "OUTPUT LIMIT",0
rvPartial: .db "REST MAY FACTOR",0
#include "rpbase.inc"
#include "rpwrite.inc"
#include "fractions.inc"

#include "rvquad.inc"
