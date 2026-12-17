; Gaussian rationals. Left, right and answer occupy eight bytes each,
; the real part first. Every component is reduced before storage.
odL = lcd+288
odR = odL+8
odZ = odR+8
odTmp = odZ+8
odValue:
    ld c,(hl)
    inc hl
    ld b,(hl)
    inc hl
    ld e,(hl)
    inc hl
    ld d,(hl)
    ld h,b
    ld l,c
    ret
odWrite:
    ld a,l
    ld (bc),a
    inc bc
    ld a,h
    ld (bc),a
    inc bc
    ld a,e
    ld (bc),a
    inc bc
    ld a,d
    ld (bc),a
    ret
odQLeft:
    push de
    call odValue
    call fKeep
    pop hl
    jp odValue
odQAdd:
    call odQLeft
    jp fPlus
odQMult:
    call odQLeft
    jp fTimes
odEight:
    ld bc,8
    ldir
    ret
odFour:
    ld bc,4
    ldir
    ret
odLoadL:
    ld de,odL
    jr odEight
odLoadR:
    ld de,odR
    jr odEight
odSave:
    ld hl,odZ
    jr odEight
odSum:
    ld hl,odL
    ld de,odR
    call odQAdd
    ld (odZ),hl
    ld (odZ+2),de
    ld hl,odL+4
    ld de,odR+4
    call odQAdd
    ld (odZ+4),hl
    ld (odZ+6),de
    ret
odProduct:
    ld hl,odL
    ld de,odR
    call odQMult
    ld (odTmp),hl
    ld (odTmp+2),de
    ld hl,odL+4
    ld de,odR+4
    call odQMult
    call negative
    call fKeep
    ld hl,(odTmp)
    ld de,(odTmp+2)
    call fPlus
    ld (odZ),hl
    ld (odZ+2),de
    ld hl,odL
    ld de,odR+4
    call odQMult
    ld (odTmp),hl
    ld (odTmp+2),de
    ld hl,odL+4
    ld de,odR
    call odQMult
    call fKeep
    ld hl,(odTmp)
    ld de,(odTmp+2)
    call fPlus
    ld (odZ+4),hl
    ld (odZ+6),de
    ret
odZero:
    ld a,(hl)
    inc hl
    or (hl)
    inc hl
    inc hl
    inc hl
    or (hl)
    inc hl
    or (hl)
    ret
odNegate:
    push hl
    call odOpposite
    pop hl
    ld de,4
    add hl,de
odOpposite:
    ld e,(hl)
    inc hl
    ld d,(hl)
    ex de,hl
    call negative
    ex de,hl
    ld (hl),d
    dec hl
    ld (hl),e
    ret
odBlank: .dw 0,1,0,1
odOne: .dw 1,1,0,1
#include "fractions.inc"
