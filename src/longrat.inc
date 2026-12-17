; Difference of two reduced, signed rational numbers. A 16-bit bound
; on each component allows the two cross products and their difference
; to fit a signed 32-bit pair. For g=gcd(b,d) define
; N=a*(d/g)-c*(b/g), D=b*(d/g). Because both inputs are reduced,
; gcd(|N|,D)=gcd(|N|,g), so only 32-by-16 division is needed.
lrAN = base+40
lrAD = base+42
lrCN = base+44
lrCD = base+46
lrG = base+48
lrDivisor = base+50
lrScale = base+52
lrH = base+54
lrDifference:
    ld a,(dfAtHi)
    call moGet
    jr c,lrFallback
    or a
    jr nz,lrFallback
    ld (lrAN),hl
    ld (lrAD),de
    ld a,(dfAtLo)
    call moGet
    jr c,lrFallback
    or a
    jr nz,lrFallback
    ld (lrCN),hl
    ld (lrCD),de
    jr lrNumeric
lrFallback:
    ld a,(dfAtHi)
    ld d,1
    call tWrite
    call minus
    ld a,(dfAtLo)
    ld d,2
    jp tWrite
lrNumeric:
    ld hl,(lrAD)
    call gcd
    ld (lrG),hl
    ex de,hl
    ld hl,(lrCD)
    call quot
    ld (lrScale),hl
    ex de,hl
    ld hl,(lrAN)
    call lrSigned
    push bc
    push hl
    ld hl,(lrAD)
    ld de,(lrG)
    call quot
    ex de,hl
    ld hl,(lrCN)
    call lrSigned
    ex de,hl
    pop hl
    or a
    sbc hl,de
    ex de,hl
    pop hl
    sbc hl,bc
    ld b,h
    ld c,l
    ex de,hl
    bit 7,b
    jr z,lrPositive
    call minus
    call lrNegate
lrPositive:
    push bc
    push hl
    ld de,(lrG)
    call lrDivide
    ld hl,(lrG)
    call gcd
    ld (lrH),hl
    ex de,hl
    pop hl
    pop bc
    call lrDivide
    call lrNumber
    ld hl,(lrScale)
    ld de,(lrAD)
    call lgProduct
    ld de,(lrH)
    call lrDivide
    ld a,b
    or c
    or h
    jr nz,lrShowDen
    ld a,l
    dec a
    ret z
lrShowDen:
    call slash
#include "wideprint.inc"
lrSigned:
    ld a,h
    or a
    push af
    call absolute
    call lgProduct
    pop af
    ret p
lrNegate:
    call negative
    ex de,hl
    ld hl,0
    ld a,d
    or e
    jr z,lrHigh
    scf
lrHigh:
    sbc hl,bc
    ld b,h
    ld c,l
    ex de,hl
    ret
#include "product.inc"
#include "mono.inc"
#include "fractions.inc"
