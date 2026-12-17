spNode:
#ifdef GB_MODE
    ld hl,-(lcd+510)
#else
    ld hl,-(lcd+450)
#endif
    add hl,sp
    jp nc,tooDeep
    push af
    call spGet
    pop de
    jp z,spLiteral
    cp 'X'
    jr z,spVariable
    cp 'Y'
    jr z,spVariable
    cp 'A'
    jr z,spVariable
    cp '^'
    jp z,spPow
    cp '+'
    jr z,spBinary
    cp '-'
    jr z,spBinary
    cp '*'
    jr z,spBinary
    cp '/'
    jp nz,syntaxError
spBinary:
    ld e,a
    push de
    push ix
    push bc
    ld a,b
    call spNode
    pop bc
    push ix
    push bc
    ld a,c
    call spNode
    pop bc
    pop hl
    ld (spR),hl
    pop hl
    ld (spL),hl
    ld (spDest),hl
    ld (spE),ix
    pop de
    ld a,e
    cp '*'
    jp z,spProduct
    cp '/'
    jp z,spOver
    jp spSum
spVariable:
    push af
    call spOne
    pop af
    cp 'X'
    jr nz,spY
    ld (ix-7),1
    ret
spY:
    cp 'Y'
    jr nz,spA
    ld (ix-6),1
    ret
spA:
    ld (ix-5),1
    ret
spLiteral:
    ld a,b
    or c
    ret z
    push bc
    call spOne
    pop bc
    ld (ix-4),c
    ld (ix-3),b
    ret
spOne:
    call spRoom
    ld (ix),0
    ld (ix+1),0
    ld (ix+2),0
    ld (ix+3),1
    ld (ix+4),0
    ld (ix+5),1
    ld (ix+6),0
    ld de,7
    add ix,de
    ret
spGet:
    ld l,a
    ld h,0
    ld d,h
    ld e,l
    add hl,hl
    add hl,de
    ld de,lcd
    add hl,de
    ld a,(hl)
    inc hl
    ld b,(hl)
    inc hl
    ld c,(hl)
    or a
    ret
spPow:
    push ix
    push bc
    ld a,b
    call spNode
    pop bc
    ld a,c
    call spGet
    jp nz,syntaxError
    inc b
    dec b
    jp nz,tooBig
    bit 7,c
    jp nz,tooBig
    pop hl
    push hl
    push ix
    pop de
    or a
    sbc hl,de
    pop hl
    jr nz,spPowerNonzero
    inc c
    dec c
    ret nz
    jp badDiv
spPowerNonzero:
    inc c
    dec c
    jr nz,spPowerPositive
    push hl
    pop ix
    jp spOne
spPowerPositive:
    dec c
    ret z
    ld a,c
    ld (spPower),a
    ld (spL),hl
    ld (spR),ix
    ; Duplicate the original operand for the accumulator. It remains
    ; available for each product, even after coefficient cancellation.
    ex de,hl
    or a
    sbc hl,de
    ld b,h
    ld c,l
    add hl,de
    add hl,bc
    push hl
    ld de,spCeil+1
    or a
    sbc hl,de
    jp nc,spSpace
    ld hl,(spL)
    ld de,(spR)
    ldir
    pop ix
spPowerMore:
    ld (spE),ix
    ld hl,(spR)
    ld (spDest),hl
    call spProduct
    ld hl,spPower
    dec (hl)
    jr nz,spPowerMore
    ld hl,(spR)
    ld (spOut),hl
    ld hl,(spL)
    ld (spDest),hl
    jp spCommit

