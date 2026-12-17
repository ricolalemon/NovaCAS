; 8544/23225 < 1/e < 9545/25946. The cross difference is 1,
; and 23225+25946>32767, so comparison is exact for every possible
; denominator. A negative argument must have magnitude <=8544/23225.
kCheckW:
    bit 7,h
    ret z
    call negative
    push de
    ld de,23225
    call lgProduct
    pop de
    push bc
    push hl
    ld hl,8544
    call lgProduct
    pop de
    or a
    sbc hl,de
    ld h,b
    ld l,c
    pop de
    sbc hl,de
    ret nc
    jp badDiv
#include "product.inc"
