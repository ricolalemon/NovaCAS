; When the divisor is at most 655, one radix-100 dividend digit
; fits in a word: (655-1)*100 + 99 = 65499. Store each quotient
; digit directly instead of subtracting the same divisor up to 99
; times. Do not trim: bUnsignedDiv's caller owns normalization.
brSmall:
    call bLength
    ld (bCount),hl
    push ix
    pop bc
    add hl,bc
    inc hl
    inc hl
    ld bc,0
brQuotient:
    push hl
    ld a,(hl)
    ld h,b
    ld l,c
    add hl,hl
    add hl,hl
    add hl,bc
    ld b,h
    ld c,l
    add hl,hl
    add hl,hl
    add hl,bc
    add hl,hl
    add hl,hl
    ld b,0
    ld c,a
    add hl,bc
    call divide
    ld a,l
    pop hl
    ld (hl),a
    dec hl
    push hl
    ld hl,(bCount)
    dec hl
    ld (bCount),hl
    ld a,h
    or l
    pop hl
    jr nz,brQuotient
    xor a
    ld (bTmp),a
    ld (bTmp+1),a
    ld (bTmp+2),a
    ld a,b
    or c
    ret z
    ld h,b
    ld l,c
    ld de,100
    call divide
    ld a,c
    ld (bTmp+3),a
    ld a,l
    ld (bTmp+4),a
    or a
    ld a,1
    jr z,brRemainder
    inc a
brRemainder:
    ld (bTmp+1),a
    or a
    ret
