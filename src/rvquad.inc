rvQuadratics:
    ld (rvI),a
    ld hl,rvNumer
    call rpClear
    call rpClear
    ld hl,rvDenom+8
    inc (hl)
rvQNext:
    push ix
    pop hl
    ld de,rvDenom
    ld bc,8
    ldir
    inc hl
    ld de,rvNumer
    ld bc,8
    ldir
    ld hl,rvNumer
    call rpDegree
    jp m,rvQAdvance
    ld hl,rvNumer
    call rpFetch
    bit 7,h
    jr z,rvQPlus
    call minus
    ld hl,(rvNumer)
    call negative
    ld (rvNumer),hl
    ld hl,(rvNumer+4)
    call negative
    ld (rvNumer+4),hl
    jr rvQPrint
rvQPlus:
    call rvPlus
rvQPrint:
    ld hl,(rvNumer+4)
    ld a,h
    or l
    jr z,rvQConstant
    call bracket
    ld hl,rvNumer
    call rpWrite
    call endBracket
    jr rvQDivisor
rvQConstant:
    ld hl,rvNumer
    call rpWrite
rvQDivisor:
    call slash
    call bracket
    ld hl,rvDenom
    call rpWrite
    call endBracket
    ld a,(ix+8)
    dec a
    jr z,rvQMark
    ld a,'^'
    call put
    ld l,(ix+8)
    ld h,0
    call number
rvQMark:
    call rvMark
rvQAdvance:
    ld de,17
    add ix,de
    ld hl,rvI
    dec (hl)
    jp nz,rvQNext
    jp rvFinish
