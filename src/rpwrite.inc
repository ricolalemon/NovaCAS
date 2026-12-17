; Print the polynomial at HL with signed rational coefficients.
rpWrite:
    ld (rpBase),hl
    call rpDegree
    jp m,rpWriteZero
    ld b,a
    xor a
    ld (rpSign),a
    ld a,b
rpPrintMore:
    ld (rpI),a
    ld hl,(rpBase)
    call rpFetch
    ld a,h
    or l
    jr z,rpPrintNext
    bit 7,h
    jr z,rpPrintPos
    call minus
    call negative
    jr rpPrintAbs
rpPrintPos:
    ld a,(rpSign)
    or a
    call nz,plusSign
rpPrintAbs:
    ld a,1
    ld (rpSign),a
    ld a,(rpI)
    or a
    jr nz,rpPrintX
    call number
    jr rpPrintDen
rpPrintX:
    call magnitude
    call symbolX
    ld a,(rpI)
    dec a
    jr z,rpPrintDen
    ld a,'^'
    call put
    ld a,(rpI)
    ld l,a
    ld h,0
    call number
rpPrintDen:
    call denom
rpPrintNext:
    ld a,(rpI)
    dec a
    jp p,rpPrintMore
    ret
rpWriteZero:
    ld a,'0'
    jp put
