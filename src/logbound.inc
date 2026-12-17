; Given 0 < HL/DE with both words <=32767, approximate 2048*ln(HL/DE)
; with absolute error <5 units. Invert for x<1, remove 2^j, and sum
; y+y^3/3+...+y^9/9, y=(m-1)/(m+1) in [0,1/3). Q14 truncations
; cost <1 unit for y and <2 per power, <6.5 for the sum including
; the <0.01-unit tail. Scale by 1/4 and truncate once more. For j<=14
; the Q11 ln2 approximation 1419+9/16 adds <1.05 units including floor.
lgSum = lcd+350
lgBase = lcd+352
lgSquare = lcd+354
lgPower = lcd+356
lgLog:
    ld a,h
    or l
    jp z,tNo
    ld a,h
    cp d
    jr nz,lgCompared
    ld a,l
    cp e
lgCompared:
    jr nc,lgPositive
    ex de,hl
    call lgPositive
    jp negative
lgPositive:
    ld b,0
lgNormalize:
    sla e
    rl d
    or a
    sbc hl,de
    jr c,lgFraction
    add hl,de
    inc b
    jr lgNormalize
lgFraction:
    add hl,de
    srl d
    rr e
    push bc
    ; numerator m-1 and denominator m+1, before division by d
    push hl
    add hl,de
    ex (sp),hl
    or a
    sbc hl,de
    pop de
    ld bc,0
    ld a,14
    call lgQuotient
    ld (lgPower),hl
    ld (lgSum),hl
    ld d,h
    ld e,l
    call lgQ14
    ld (lgSquare),hl
    ld a,3
lgOdd:
    push af
    ld hl,(lgPower)
    ld de,(lgSquare)
    call lgQ14
    ld (lgPower),hl
    pop af
    push af
    ld e,a
    ld d,0
    call divide
    ld de,(lgSum)
    add hl,de
    ld (lgSum),hl
    pop af
    add a,2
    cp 11
    jr c,lgOdd
    srl h
    rr l
    srl h
    rr l
    pop bc
    ld a,b
    or a
    ret z
    ld a,b
    add a,a
    add a,a
    add a,a
    add a,b
    srl a
    srl a
    srl a
    srl a
    ld e,a
    ld d,0
    add hl,de
    ld de,1419
lgWhole:
    add hl,de
    djnz lgWhole
    ret

; Divide the unsigned pair HL:BC by DE in A steps. HL<DE initially.
; With A=14 and BC=0 this is floor(2^14 * HL/DE).
lgQuotient:
    sla c
    rl b
    adc hl,hl
    jr c,lgOverflow
    sbc hl,de
    jr nc,lgBit
    add hl,de
    jr lgAdvance
lgOverflow:
    or a
    sbc hl,de
lgBit:
    inc bc
lgAdvance:
    dec a
    jr nz,lgQuotient
    ld h,b
    ld l,c
    ret
lgQ14:
    call lgProduct
    add hl,hl
    rl c
    rl b
    add hl,hl
    rl c
    rl b
    ld h,b
    ld l,c
    ret
#include "product.inc"
; Signed HL * BC / DE. Truncate toward zero. An overflowing result
; leaves the symbolic branch condition in place.
lgScale:
    push de
    ld a,h
    xor b
    push af
    call absolute
    ld d,b
    ld e,c
    ex de,hl
    call absolute
    call lgProduct
    pop af
    pop de
    push af
    push hl
    ld h,b
    ld l,c
    or a
    sbc hl,de
    jp nc,tNo
    add hl,de
    pop bc
    ld a,16
    call lgQuotient
    bit 7,h
    jp nz,tNo
    pop af
    ret p
    jp negative
