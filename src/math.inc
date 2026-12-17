; Signed integer core. No wrapping, no floating point. We reserve -32768.
; Checked operators take HL and DE, return HL, preserve BC and IX.
add16:
    ld a,h
    xor d
    add hl,de
    bit 7,a
    jr nz,notMin
    ld a,h
    xor d
    jp m,tooBig
notMin:
    ld a,h
    cp $80
    ret nz
    ld a,l
    or a
    jp z,tooBig
    ret

negative:
    xor a
    sub l
    ld l,a
    sbc a,a
    sub h
    ld h,a
    ret
absolute:
    bit 7,h
    ret z
    jr negative

mul16:
    ld a,h
    xor d
    push af
    call absolute
    ex de,hl
    call absolute
    ; DE multiplicand, HL multiplier. Shift-add until the multiplier is 0.
    push bc
    ld b,h
    ld c,l
    ld hl,0
mulLoop:
    ld a,b
    or c
    jr z,mulDone
    srl b
    rr c
    jr nc,mulSkip
    add hl,de
    bit 7,h
    jp nz,tooBig
mulSkip:
    ld a,b
    or c
    jr z,mulDone
    sla e
    rl d
    bit 7,d
    jr z,mulLoop
    jp tooBig
mulDone:
    pop bc
    pop af
    ret p
    jr negative

; Unsigned HL / DE, quotient HL, remainder BC. DE is 1..32767.
divide:
    call checkStop
    ld a,d
    or e
    jp z,badDiv
    ; BC is the dividend/quotient. Build the remainder in HL to
    ; eliminate stack traffic. No prefix of a 16-bit input overflows.
    ld a,d
    or a
    jr nz,divShort
    ld a,h
    cp e
    jr c,divShort
    ld b,h
    ld c,l
    ld hl,0
    ld a,16
    jr divLoop
divShort:
    ld b,l
    ld c,0
    ld l,h
    ld h,c
    ld a,8
divLoop:
    sla c
    rl b
    adc hl,hl
    sbc hl,de
    jr nc,divHit
    add hl,de
    jr divNext
divHit:
    inc c
divNext:
    dec a
    jr nz,divLoop
    push bc
    ld b,h
    ld c,l
    pop hl
    ret
; Signed numerator, positive denominator, discard remainder. Preserves BC.
quot:
    push bc
    ld a,h
    or a
    push af
    call absolute
    call divide
    pop af
    pop bc
    ret p
    jp negative
; Unsigned GCD, handles either input zero.
gcd:
    ld a,d
    or e
    ret z
    call divide
    ld h,d
    ld l,e
    ld d,b
    ld e,c
    jr gcd
; Reduce a signed numerator and positive denominator in HL/DE.
reduce:
    push bc
    push hl
    push de
    call absolute
    call gcd
    ex de,hl
    pop hl
    call quot
    ex (sp),hl
    call quot
    pop de
    pop bc
    ret
