; Depress a monic quartic by X=Y-h, h=a3/4. Repeated synthetic
; division at -h gives all translated coefficients exactly.
; Only a genuinely even residual enters the radical formulas.
riHas4 = rrWork+638
riY = rrWork+804
riBiquadratic:
    ld hl,rpD+12
    call rpPair
    call fKeep
    ld hl,-1
    ld de,4
    call fTimes
    ld bc,rfRoot
    call rpPut
    ld hl,rpD
    ld ix,riBlock
    ld b,5
    call riTranslate
    ld hl,(riBlock+4)
    ld de,(riBlock+12)
    ld a,h
    or l
    or d
    or e
    jp nz,syntaxError
    ld hl,riBlock
    ld de,(riPtr)
    ld bc,4
    ldir
    ld hl,riBlock+8
    ld bc,4
    ldir
    push de
    pop ix
    ld hl,rpN
    ld b,4
    call riTranslate
    ld hl,rfRoot
    call rpPair
    call negative
    push ix
    pop bc
    call rpPut
    ld hl,riBlock
    call rpPair
    call fKeep
    ld hl,-4
    ld de,1
    call fTimes
    call riHold
    ld hl,riBlock+8
    ld de,riBlock+8
    call riMul
    call riAddHeld
    ld a,h
    or l
    jp z,syntaxError
    push hl
    ld bc,4
    add ix,bc
    push ix
    pop bc
    call rpPut
    pop hl
    bit 7,h
    jr nz,riPositive4
    ld a,(riVia)
    cp riDefinite
    jr nz,riPositive4
    ; Two positive quadratic constants certify the whole real axis.
    ld hl,(riBlock)
    ld de,(riBlock+8)
    ld a,h
    or d
    jp m,syntaxError
riPositive4:
    ld a,1
    ld (riHas4),a
    ld hl,rpD
    call rpClear
    ld hl,rpD
    inc (hl)
    ret
riTranslate:
    ld (riY),hl
riTranslateNext:
    push bc
    ld hl,(riY)
    call rfSynthetic
    push ix
    pop bc
    call rpPut
    ld bc,4
    add ix,bc
    ld hl,rpA
    ld de,(riY)
    call rpMove
    pop bc
    djnz riTranslateNext
    ret
