; Unsigned product BC:HL = HL * DE, operands at most 32767.
lgProduct:
    ld b,h
    ld c,l
    ld hl,0
    ld a,16
lgShift:
    add hl,hl
    rl c
    rl b
    jr nc,lgNext
    add hl,de
    jr nc,lgNext
    inc bc
lgNext:
    dec a
    jr nz,lgShift
    ret
