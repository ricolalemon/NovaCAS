factorRoot:
    call reduce
    call bracket
    call symbolX
    ld a,h
    or l
    jr z,closeFactor
    bit 7,h
    jr nz,factorNeg
    call minus
    jr factorNumber
factorNeg:
    call plusSign
    call negative
factorNumber:
    call frac
closeFactor:
    jp endBracket
leftover:
    ld hl,poly+psize
    ld de,poly
    ld bc,16
    ldir
    ld hl,(aa)
    ld (poly+16),hl
    call bracket
    call original
    jp endBracket
