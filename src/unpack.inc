; HL = CRC-checked input, right aligned in a slot. Bit 7 of the
; accumulator starts as a sentinel. A reload maintains that sentinel.
; Distances below 2048 refer backwards, including overlapping ranges.
; Larger offsets select bytes in the checked dictionary at IX+dictStart.
unpack:
    ; One protected selector bit rebases the literal and seed addresses
    ; for both the normal overlay path and private VM page loads.
    scf
    call unpackBits
    jr nc,unpackNext
    ld bc,32
    add ix,bc
unpackNext:
    add a,a
    call z,unpackBits
    jr c,unpackCopy
    add a,a
    call z,unpackBits
    jr nc,unpackRaw
    ; Five more bits index a fixed 32-byte literal table in the
    ; CRC-checked RAM directory. Only executable banks use this.
    ; Unroll the common path. C contains exactly the five low bits.
    ld bc,$0500
    add a,a
    call z,unpackBits
    rl c
    add a,a
    call z,unpackBits
    rl c
    add a,a
    call z,unpackBits
    rl c
    add a,a
    call z,unpackBits
    rl c
    add a,a
    call z,unpackBits
    rl c
    push hl
    push ix
    pop hl
    add hl,bc
    ldi
    pop hl
    jr unpackNext
unpackRaw:
    ldi
    jr unpackNext
unpackCopy:
    call unpackGamma
    inc c
    bit 5,c               ; reserved class 31
    ret nz
    dec c
    dec c
    ld b,c
    ld c,(hl)
    inc hl
    srl b
    rr c
    push bc
    ld bc,1
    call nc,unpackMore
    inc bc
    ex (sp),hl
    push de
    bit 3,h
    jr z,unpackLocal
    inc bc                ; dictionary matches begin at length 3
    push ix
    pop de
    add hl,de
    ld de,dictStart-$0800
    add hl,de
    jr unpackBytes
unpackLocal:
    ex de,hl
    or a
    sbc hl,de
unpackBytes:
    pop de
    ldir
    pop hl
    jr unpackNext
unpackGamma:
    ld c,1
unpackPair:
    add a,a
    call z,unpackBits
    ret c
unpackMore:
    add a,a
    call z,unpackBits
    rl c
    bit 4,c               ; at most four interlaced pairs
    jr z,unpackPair
    ret
unpackBits:
    ld a,(hl)
    inc hl
    rla
    ret
