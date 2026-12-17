; A is a nonzero rational base. A signed word in HL is its exponent.
; HL/DE receives the result. Power squaring is guarded by fTimes.
gsPower:
    push hl
    call wEval
    jp c,tNo
    ld a,h
    or l
    jp z,badDiv
    pop bc
    bit 7,b
    jr z,gsSetPower
    push hl
    ld h,b
    ld l,c
    call negative
    ld b,h
    ld c,l
    pop hl
    ex de,hl
    push bc
    call fNormalize
    pop bc
gsSetPower:
    ld (gsPowerCount),bc
    ld (gsPowerU),hl
    ld (gsPowerV),de
    ld hl,1
    ld de,1
gsBit:
    ld bc,(gsPowerCount)
    ld a,b
    or c
    ret z
    srl b
    rr c
    ld (gsPowerCount),bc
    jr nc,gsSquare
    call fKeep
    ld hl,(gsPowerU)
    ld de,(gsPowerV)
    call fTimes
gsSquare:
    ld bc,(gsPowerCount)
    ld a,b
    or c
    ret z
    push hl
    push de
    ld hl,(gsPowerU)
    ld de,(gsPowerV)
    call fKeep
    call fTimes
    ld (gsPowerU),hl
    ld (gsPowerV),de
    pop de
    pop hl
    jr gsBit
