; Write one signed rational monomial. A factor of one is implicit
; only if a variable follows. Denominators follow all variables.
svWrite:
    ld hl,svCount
    inc (hl)
    ld hl,0
    ld de,spTmp
    ld b,3
svOrder:
    ld a,(de)
    inc de
    add a,l
    ld l,a
    jr nc,svLess
    inc h
svLess:
    djnz svOrder
    ld b,h
    ld c,l
    ld de,(svDegree)
    or a
    sbc hl,de
    jr c,svSign
    ld (svDegree),bc
svSign:
    ld hl,(spNum)
    bit 7,h
    jr z,svPositive
    call minus
    call negative
    jr svMagnitude
svPositive:
    ld a,(svSeen)
    or a
    call nz,plusSign
svMagnitude:
    ld a,1
    ld (svSeen),a
    ld a,b
    or c
    jr z,svLiteral
    ld a,h
    or a
    jr nz,svLiteral
    ld a,l
    dec a
    jr z,svSymbol
svLiteral:
    call number
svSymbol:
    ld a,(spTmp)
    ld b,'X'
    call svAppend
    ld a,(spTmp+1)
    ld b,'Y'
    call svAppend
    ld a,(spTmp+2)
    ld b,'A'
    call svAppend
    ld de,(spDen)
    jp denom
svAppend:
    or a
    ret z
    ld l,a
    ld h,0
    ld a,b
    call put
    ld a,l
    dec a
    ret z
    ld a,'^'
    call put
    jp number
