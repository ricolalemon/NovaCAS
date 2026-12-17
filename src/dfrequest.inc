; The old form ::F:L:H and explicit INT(F:L:H) or INT(F:X:L:H)
; use the same interval path. The command bridge admitted only a
; validated top-level tree without nested commands or colons.
; Return Z if the conserved limits must be applied, NZ otherwise.
dfRequested:
    ld a,(input)
    cp ':'
    ret z
    cp 'I'
    ret nz
    ld a,(input+2)
    cp 'T'
    ret nz
    ld a,(length)
    ld c,a
    ld b,0
    ld hl,input
    ld a,':'
    cpir
    ret nz
    ld a,c
    or a
    jr z,dfOne
    ld a,':'
    cpir
    ret
dfOne:
    inc a
    ret
