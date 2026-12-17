gbZ = lcd+120
gbI = lcd+110
gbJ = lcd+111
gbK = lcd+112
gbValue = lcd+113
; A polynomial of degree d has vanishing (d+1)-st forward
; difference. For |r|<1, sum r^j p(L+j), j>=0, is exactly
; (1-r)^-1 sum_{i=0}^d (r/(1-r))^i delta^i p(L).
; Work entirely in long, reduced rational pairs. Coefficients
; in ascending order and Pascal weights were checked by the parser.
gbMain:
    ld ix,bScratch
    ld hl,(gbStep)
    call gbPower
    call gbPush
    ld hl,bScratch
    call gbCopy
    call bNegate
    call gbPush
    ld hl,1
    call bsLiteral
    call brAdd
    call brInvert
    ; The second pair now holds 1/(1-r).
    call gbPush
    ld hl,bScratch+(bSize*2)
    call gbCopy
    call gbPush
    ld hl,(gbExpo)
    call gbPower
    call brTimes
    ld ix,bScratch+(bSize*2)
    call brTimes
    ld hl,bScratch
    ld de,gbZ
    ld bc,bSize*2
    ldir
    ld hl,bScratch+(bSize*4)
    call gbCopy
    call gbPush
    ld hl,0
    call bsLiteral
    ld a,(gbDegree)
gbDifference:
    ld (gbI),a
    call gbPush
    ld hl,gbZ
    call gbCopy
    call brTimes
    call gbPush
    ld hl,0
    call bsLiteral
    xor a
gbTerm:
    ld (gbJ),a
    ld e,a
    ld d,0
    ld hl,(sqIndex)
    call add16
    ld (gbValue),hl
    call gbPush
    ld a,(gbDegree)
    ld (gbK),a
    call gbCoefficient
gbHorner:
    ld a,(gbK)
    or a
    jr z,gbWeight
    dec a
    ld (gbK),a
    call gbPush
    ld hl,(gbValue)
    call bsLiteral
    call brTimes
    call gbPush
    call gbCoefficient
    call brAdd
    jr gbHorner
gbWeight:
    call gbPush
    ld a,(gbI)
    add a,a
    add a,a
    add a,a
    ld b,a
    ld a,(gbJ)
    add a,b
    ld e,a
    ld d,0
    ld hl,gbChoose
    add hl,de
    ld l,(hl)
    ld h,0
    call bsLiteral
    call brTimes
    ld a,(gbI)
    ld hl,gbJ
    xor (hl)
    bit 0,a
    call nz,bNegate
    call brAdd
    ld a,(gbI)
    ld hl,gbJ
    cp (hl)
    jr z,gbCollected
    ld a,(hl)
    inc a
    jp gbTerm
gbCollected:
    call brAdd
    ld a,(gbI)
    dec a
    jp p,gbDifference
    call brTimes
    jp bsPrint
gbPush:
    call bPush
    jp bPush
gbCopy:
    push ix
    pop de
    ld bc,bSize*2
    ldir
    ret
gbPower:
    push hl
    ld hl,gbBase
    call gbLiteral
    pop hl
    bit 7,h
    jr z,gbAbs
    call negative
    push hl
    call brInvert
    pop hl
gbAbs:
    push hl
    call bRaise
    call bPush
    pop hl
    call bRaise
    jp bPop
gbCoefficient:
    ld a,(gbK)
    add a,a
    add a,a
    ld e,a
    ld d,0
    ld hl,gbCoeffs
    add hl,de
gbLiteral:
    ld e,(hl)
    inc hl
    ld d,(hl)
    inc hl
    push hl
    ex de,hl
    call bsLiteral
    call bPush
    pop hl
    ld e,(hl)
    inc hl
    ld d,(hl)
    ex de,hl
    call bsLiteral
    jp bPop
