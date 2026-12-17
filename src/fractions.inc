; Signed 16-bit numerators, positive denominators. HL/DE holds the
; current fraction. Save an operand before adding or multiplying.
#ifdef NEW_INTEGRAL
fLeft = lcd+334
fBelow = lcd+336
#else
fLeft = base+55
fBelow = base+57
#endif
fKeep:
    ld (fLeft),hl
    ld (fBelow),de
    ret
fRecall:
    ld hl,(fLeft)
    ld de,(fBelow)
    ret
fMinus:
    call negative
fPlus:
    ; Form the least common denominator before scaling either term.
    push hl
    ld hl,(fBelow)
    call reduce
    pop bc
    push de
    push bc
    push hl
    ex de,hl
    ld de,(fLeft)
    call mul16
    pop de
    ex (sp),hl
    call mul16
    pop de
    call add16
    push hl
    pop bc
    pop hl
    push bc
    ld de,(fBelow)
    call mul16
    ex de,hl
    pop hl
    jr fNormalize
fTimes:
    ; Cancel cross factors before multiplying.
    push de
    ld de,(fBelow)
    call reduce
    push de
    push hl
    ld hl,(fLeft)
    pop bc
    pop de
    ex (sp),hl
    ex de,hl
    ex (sp),hl
    call reduce
    push de
    ld d,b
    ld e,c
    call mul16
    pop de
    ex (sp),hl
    call mul16
    ex de,hl
    pop hl
fNormalize:
    ld a,d
    or e
    jp z,badDiv
    bit 7,d
    jp z,reduce
    call negative
    ex de,hl
    call negative
    ex de,hl
    jp reduce
