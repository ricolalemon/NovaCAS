    ; Largest square divisor via trial division by k^2.
    ld (rad),hl
    ld hl,1
    ld (outside),hl
    inc hl
    ld (divisor),hl
privateSquareLoop:
    ld hl,(divisor)
    ld a,l
    cp 182
    jr nc,privateSquareDone
    ld d,h
    ld e,l
    call mul16
    ex de,hl
    ld hl,(rad)
    call divide
    ld a,h
    or l
    jr z,privateSquareDone
    ld a,b
    or c
    jr nz,privateSquareNext
    ld (rad),hl
    ld hl,(outside)
    ld de,(divisor)
    call mul16
    ld (outside),hl
    jr privateSquareLoop
privateSquareNext:
    ld hl,divisor
    inc (hl)
    jr privateSquareLoop
privateSquareDone:
    ret
