; Homogeneous F(t). Left child uses (1+t)^n F(t/(1+t)), right
; child uses F(t+1). Expand by triangular in-place Pascal additions.
; Reversing the iteration order and subtracting restores the parent.
sgNegateOdd:
    ld hl,sgS
    call sgOdd
    ld hl,sgP
    call sgOdd
    ld a,(sgRationalFn)
    or a
    ret z
    ld hl,sgD
    call sgOdd
    ld hl,sgE
sgOdd:
    ld de,sgWidth
    add hl,de
    ld a,(sgDegree)
    inc a
    srl a
    ld c,a
sgOddSlot:
    ld b,sgWidth
    xor a
sgNegByte:
    ld a,0
    sbc a,(hl)
    ld (hl),a
    inc hl
    djnz sgNegByte
    jp pe,tooBig
    add hl,de
    dec c
    jr nz,sgOddSlot
    ret
sgMirror:
    ld hl,sgS
    call sgReverse
    ld hl,sgP
    call sgReverse
    ld a,(sgRationalFn)
    or a
    ret z
    ld hl,sgD
    call sgReverse
    ld hl,sgE
sgReverse:
    call sgEnds
    ld a,(sgDegree)
    inc a
    srl a
    ld c,a
sgSwapSlot:
    push bc
    ld b,sgWidth
sgSwap:
    ld a,(de)
    ld c,(hl)
    ld (hl),a
    ld a,c
    ld (de),a
    inc de
    inc hl
    djnz sgSwap
    ex de,hl
    ld bc,-(sgWidth*2)
    add hl,bc
    ex de,hl
    pop bc
    dec c
    jr nz,sgSwapSlot
    ret
sgEnds:
    push hl
    ld a,(sgDegree)
    add a,a
    add a,a
    ld e,a
    add a,a
    add a,e
    ld e,a
    ld d,0
    add hl,de
    ex de,hl
    pop hl
    ret
sgChange:
    ld (sgAction),a
    ld hl,sgWidth
    bit 1,a
    jr z,sgForward
    ld hl,-sgWidth
sgForward:
    ld (sgDelta),hl
    ld hl,sgS
    call sgTransform
    ld hl,sgP
    call sgTransform
    ld a,(sgRationalFn)
    or a
    ret z
    ld hl,sgD
    call sgTransform
    ld hl,sgE
sgTransform:
    call sgEnds
    ld a,(sgAction)
    bit 1,a
    jr z,sgFromLow
    ex de,hl
sgFromLow:
    ld (sgFirst),hl
    rrca
    jr c,sgUndo
    ld a,(sgDegree)
sgAddRow:
    push af
    ld b,a
    ld hl,(sgFirst)
sgAddSlot:
    push hl
    ld de,(sgDelta)
    add hl,de
    pop de
    push hl
    ex de,hl
    call sgAdd
    pop hl
    djnz sgAddSlot
    pop af
    dec a
    jr nz,sgAddRow
    ret
sgUndo:
    ld a,1
sgSubRow:
    push af
    ld b,a
    ld hl,(sgFirst)
    ld de,(sgDelta)
    add hl,de
    ld (sgFirst),hl
sgSubSlot:
    push hl
    ld de,(sgDelta)
    or a
    sbc hl,de
    pop de
    push hl
    call sgSubtract
    pop hl
    djnz sgSubSlot
    pop af
    ld hl,sgDegree
    cp (hl)
    inc a
    jr c,sgSubRow
    ret

; HL source, DE destination. The sign overflow flag of the high
; byte is also the exact signed overflow flag for the full word.
sgAdd:
    push bc
    ld b,sgWidth
    or a
sgAddByte:
    ld a,(de)
    adc a,(hl)
    ld (de),a
    inc hl
    inc de
    djnz sgAddByte
    pop bc
    jp pe,tooBig
    ret
sgSubtract:
    push bc
    ld b,sgWidth
    or a
sgSubtractByte:
    ld a,(de)
    sbc a,(hl)
    ld (de),a
    inc hl
    inc de
    djnz sgSubtractByte
    pop bc
    jp pe,tooBig
    ret
