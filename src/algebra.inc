; Keep both operands for polynomial GCD and integration.
cancel:
    ld a,(special)
    cp 16
    jp z,syntaxError
    call peek
    or a
    jp nz,notPoly
    push ix
    pop hl
    ld de,poly+psize
    sbc hl,de
    jp nz,notPoly
    ld a,9
    ld (special),a
    pop hl
    ret
differentiate:
    ld ix,poly
    ld b,1
deriveNext:
    ld l,(ix+2)
    ld h,(ix+3)
    ld e,b
    ld d,0
    call mul16
    ld (ix+0),l
    ld (ix+1),h
    inc ix
    inc ix
    inc b
    ld a,b
    cp 8
    jr nz,deriveNext
    ld (ix+0),0
    ld (ix+1),0
    ld ix,poly
    jp normalize
; No more rational roots. For aX^n+b, a>0, b<>0, return every
; complex root in polar form. K comprises all integers modulo n.
binomial:
    ld a,(deg)
    dec a
    add a,a
    ld b,a
    ld hl,poly+psize+2
    xor a
binCheck:
    or (hl)
    inc hl
    djnz binCheck
    jp nz,approximate
    call rootComma
    ld hl,(poly+psize)
    ld de,(aa)
    ld a,(deg)
    ld c,a
    ld b,0
polar:
    push bc
    bit 7,h
    push af
    call absolute
    or a
    sbc hl,de
    add hl,de
    jr z,unitRadius
    call bracket
    call frac
    ld hl,rootPower
    call puts
    ld h,b
    ld l,c
    call number
    call endBracket
    ld a,'*'
    call put
unitRadius:
    ld hl,fExp
    call puts
    pop af
    ld hl,oddPhase
    jr z,emitPhase
    ld hl,evenPhase
emitPhase:
    call puts
    ld hl,phaseEnd
    call puts
    pop hl
    call number
    jp endBracket
oddPhase: .db "(2K+1)",0
evenPhase: .db "2K",0
phaseEnd: .db "*PI*&/",0
rootPower: .db ")^(1/",0

; Try integer quadratic factors of a monic quartic.
checkQuartic:
    ld (op),a
    ld ix,poly
    call degree
    cp 4
    ret nz
    ld hl,(poly+8)
    dec hl
    ld a,h
    or l
    ret nz
    ld hl,(poly)
    ld a,h
    or l
    ret z
    pop hl
    ld a,(op)
    ld (special),a
    jp runMath
