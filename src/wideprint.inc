lrNumber:
    ld de,10
    call lrDivide
    push de
    ld a,b
    or c
    or h
    or l
    call nz,lrNumber
    pop de
    ld a,e
    add a,'0'
    jp put
; Unsigned BC:HL / DE -> BC:HL with remainder DE, 0<DE<32768.
lrDivide:
    ld (lrDivisor),de
    ld de,0
    ld a,32
lrBit:
    add hl,hl
    rl c
    rl b
    ex de,hl
    adc hl,hl
    push de
    ld de,(lrDivisor)
    sbc hl,de
    jr nc,lrSet
    add hl,de
    pop de
    ex de,hl
    jr lrNext
lrSet:
    pop de
    ex de,hl
    inc l
lrNext:
    dec a
    jr nz,lrBit
    ret
