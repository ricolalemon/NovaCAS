kAbsolute:
    push bc
    push af
    ld a,b
    call moGet
    jp c,kRestore
    push af
    ld a,h
    or l
    jr z,kAbsZero
    pop af
    pop bc
    ld c,a
    ld a,b
    cp 'u'
    jr z,kSignum
    ld a,c
    pop bc
    push af
    call absolute
    pop af
    jp mkMono
kAbsZero:
    pop hl
    pop hl
    pop hl
    xor a
    ret
kSignum:
    pop bc
    bit 7,h
    jp z,kOne
    ld a,1
    jp mkNegate
kAcos:
    ld a,'b'
    call kArc
    push af
    call tGet
    cp 'b'
    jr nz,kComplement
    pop af
    ld a,$80
    jp tIntern
kComplement:
    ld hl,1
    ld de,2
    call mkPiFraction
    pop bc
    ld c,b
    ld b,a
    ld a,'-'
    jp kPlus


; Check real principal branches for rational constants, including
; special values created by endpoint substitution.
kDomain:
    push af
    ld a,b
    call moGet
    jr c,kIgnore
    or a
    jr nz,kIgnore
    pop af
    cp 'c'
    jr z,kExcludeZero
    cp 'e'
    jr z,kExcludeZero
    cp 'x'
    jr z,kCheckW
    cp $86
    jr z,kAcoshRange
    cp 'w'
    jr z,kLiRange
    cp $87
    jr z,kAtanhRange
    cp 'b'
    jr z,kArcRange
    cp $80
    ret nz
kArcRange:
    call absolute
    jr kUpper
kLiRange:
    bit 7,h
    ret nz
kUpper:
    or a
    sbc hl,de
    ret z
    ret c
    jp badDiv
kAcoshRange:
    bit 7,h
    jp nz,badDiv
    or a
    sbc hl,de
    jp c,badDiv
    jp m,badDiv
    ret
kAtanhRange:
    call absolute
    or a
    sbc hl,de
    ret c
    jp badDiv
kExcludeZero:
    ld a,h
    or l
    ret nz
    jp badDiv
kIgnore:
    pop af
    ret

#include "wrange.inc"

