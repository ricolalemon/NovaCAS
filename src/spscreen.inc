; Before exact division, test that the candidate vanishes as required
; at two points on its hyperplane over F_31. Each guessed pivot is
; positive and <= 8. No accepted result relies on this screen.
stPt = spWork+710
stTable = stPt+8
stPivot = stPt+3
stTotal = stPt+4
stCount = stPt+5
stPoint1: .db 11,3,7
stPoint2: .db 5,13,19
stInv: .db 0,1,16,21,8,25,26,9,4
stScreen:
    ld de,stPt
    ld bc,3
    ldir
    ld b,0
    ld hl,stRow
stScan:
    ld a,(hl)
    or a
    jr nz,stPivotHere
    inc hl
    inc b
    ld a,b
    cp 3
    jr c,stScan
    or a
    ret
stPivotHere:
    ld e,a
    ld d,0
    ld hl,stInv
    add hl,de
    ld a,(hl)
    ld (stPivot),a
    ld c,b
    ld b,0
    ld hl,stPt
    add hl,bc
    ld (hl),0
    push hl
    ld a,(stRow+3)
    call stSigned
    ld hl,stPt
    ld de,stRow
    ld b,3
stSolve:
    push bc
    push de
    push hl
    push af
    ld a,(de)
    call stSigned
    ld c,(hl)
    call stMul
    ld e,a
    pop af
    add a,e
    call stMod
    pop hl
    pop de
    pop bc
    inc hl
    inc de
    djnz stSolve
    ld hl,stPivot
    ld c,(hl)
    call stMul
    or a
    jr z,stRoot
    neg
    add a,31
stRoot:
    pop hl
    ld (hl),a
    ld hl,stTable
    ld de,stPt
    ld b,3
stPowers:
    push bc
    push de
    ld a,(de)
    ld c,a
    ld a,1
    ld b,31
stPower:
    ld (hl),a
    inc hl
    call stMul
    djnz stPower
    pop de
    pop bc
    inc de
    djnz stPowers
    xor a
    ld (stTotal),a
    ld ix,spWork
stEach:
    ld a,(ix+5)
    dec a
    or (ix+6)
    jr z,stInteger
    xor a
    ret
stInteger:
    ld l,(ix+3)
    ld h,(ix+4)
    ld a,h
    push af
    call absolute
    ld de,31
    call divide
    pop af
    or a
    ld a,c
    jp p,stCoeff
    or a
    jr z,stCoeff
    neg
    add a,31
stCoeff:
    ld c,a
    ld a,(ix+0)
    ld hl,stTable
    call stTermPower
    ld c,a
    ld a,(ix+1)
    ld hl,stTable+31
    call stTermPower
    ld c,a
    ld a,(ix+2)
    ld hl,stTable+62
    call stTermPower
    ld hl,stTotal
    add a,(hl)
    call stMod
    ld (hl),a
    ld de,7
    add ix,de
    push ix
    pop hl
    ld de,(stEnd)
    or a
    sbc hl,de
    jr nz,stEach
    ld a,(stTotal)
    or a
    ret
stTermPower:
    cp 31
    jr c,stSmallExponent
    sub 30
    jr stTermPower
stSmallExponent:
    ld e,a
    ld d,0
    add hl,de
    ld a,(hl)
stMul:
    ld d,a
    ld e,c
    xor a
stBits:
    srl e
    jr nc,stShift
    add a,d
    call stMod
stShift:
    inc e
    dec e
    ret z
    push af
    ld a,d
    add a,a
    call stMod
    ld d,a
    pop af
    jr stBits
stMod:
    cp 31
    ret c
    sub 31
    ret
stSigned:
    or a
    ret p
    add a,31
    ret
