fmScale:
    ; Multiply by 2^k. The signed 16-bit argument in DE is checked.
    ld a,(fpAE)
    or a
    ret z
    ld l,a
    ld h,0
    add hl,de
    ld a,h
    or a
    jp nz,tooBig
    ld a,l
    or a
    jp z,tooBig
    ld (fpAE),a
    ret
fmSqrt:
    ld a,(fpAS)
    or a
    jp nz,badDiv
    ld a,(fpAE)
    or a
    ret z
    ld c,a
    and 1
    add a,128
    ld (fpAE),a
    ld a,c
    sub 128
    sra a
    ld (fmQ),a
    add a,a
    sbc a,a
    ld (fmQ+1),a
    ld de,fmX
    call fpStore
    call fpOne
    ld a,6
    ld (fmN),a
fmNewton:
    call fpPush
    ld hl,fmX
    call fpLoadB
    call fpSwap
    call fpDiv
    call fpPop
    call fpAdd
    call fpHalf
    ld hl,fmN
    dec (hl)
    jr nz,fmNewton
    ld de,(fmQ)
    jp fmScale

