rpMove:
    ld bc,rpSize
    ldir
    ret
rpClear:
    ld b,rpCount
    xor a
rpClearNext:
    ld (hl),a
    inc hl
    ld (hl),a
    inc hl
    ld (hl),1
    inc hl
    ld (hl),a
    inc hl
    djnz rpClearNext
    ret
rpDegree:
    ld de,rpSize-3
    add hl,de
    ld b,rpCount
rpDeg:
    ld a,(hl)
    dec hl
    or (hl)
    jr nz,rpNonzero
    dec hl
    dec hl
    dec hl
    djnz rpDeg
rpNonzero:
    ld a,b
    dec a
    ret
rpAddr:
    add a,a
    add a,a
    ld e,a
    ld d,0
    add hl,de
    ret
rpFetch:
    call rpAddr
rpPair:
    ld c,(hl)
    inc hl
    ld b,(hl)
    inc hl
    ld e,(hl)
    inc hl
    ld d,(hl)
    ld h,b
    ld l,c
    ret
; Write HL/DE at BC. No signed coefficient is left unreduced.
rpPut:
    ld a,l
    ld (bc),a
    inc bc
    ld a,h
    ld (bc),a
    inc bc
    ld a,e
    ld (bc),a
    inc bc
    ld a,d
    ld (bc),a
    ret
rpIndex:
    ld (rpLeft),hl
    ld (rpRight),de
    ld (rpOut),bc
    ret
rpToOut:
    push hl
    push de
    ld hl,(rpOut)
    call rpAddr
    ld b,h
    ld c,l
    pop de
    pop hl
    jp rpPut
rpRecip:
    ld a,h
    or l
    jp z,badDiv
    ex de,hl
    bit 7,d
    ret z
    jp fNormalize
