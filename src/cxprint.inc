; A leading approximation sign applies to the whole list. Omit
; zero real parts and coefficients of 1 on the imaginary unit.
cxShow:
    ld de,6
    add hl,de
    ld a,(hl)
    push af
    ld de,8
    add hl,de
    ld b,(hl)
    ld de,-14
    add hl,de
    ld a,b
    or a
    jr nz,cxpComplex
    pop af
    jp fyLoad
cxpComplex:
    pop af
    push af
    push hl
    or a
    call nz,fyLoad
    pop hl
    ld de,8
    add hl,de
    call fpLoad
    ld a,(fpAS)
    or a
    jr z,cxpPositive
    pop af
    call minus
    call fpAbs
    jr cxpMag
cxpPositive:
    pop af
    or a
    call nz,plusSign
cxpMag:
    ld hl,fpConst1
    call fpLoadB
    call fpAbsCmp
    jr z,cxpUnit
    call fyShow
    ld a,'*'
    call put
cxpUnit:
    ld a,'&'
    jp put
