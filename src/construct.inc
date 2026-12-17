; Exact node constructors. Signs are outside products and fractions.
mkInteger:
    ld b,h
    ld c,l
    jp tConst
mkTimes:
    ld c,a
    ld a,'*'
    jp tMake
mkOver:
    ld c,a
    ld a,'/'
    jp tMake
mkNegate:
    or a
    ret z
    push af
    call tGet
    cp '-'
    jr nz,mkPlainMinus
    inc b
    dec b
    jr nz,mkPlainMinus
    pop hl
    ld a,c
    ret
mkPlainMinus:
    pop bc
    ld c,b
    ld b,0
    ld a,'-'
    jp tMake
mkPi:
    ld a,'n'
    ld bc,0
    jp tIntern
mkPiFraction:
    ld a,1
    jr mkMono
mkRational:
    xor a
mkMono:
    push af
    ld a,h
    or l
    jr nz,mkNonzero
    pop hl
    xor a
    ret
mkNonzero:
    pop af
    push de
    ld b,h
    ld c,a
    push bc
    call absolute
    call mkInteger
    pop bc
    push bc
    dec c
    jr nz,mkDen
    push af
    call mkPi
    pop bc
    call mkTimes
mkDen:
    pop bc
    pop hl
    push bc
    push af
    call mkInteger
    pop bc
    call mkOver
    pop bc
    bit 7,b
    ret z
    jr mkNegate
mkRoot:
    ld b,a
    ld c,0
    ld a,6
    jp tMake
