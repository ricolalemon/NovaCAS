; Rows of 24 printable glyphs. Keep unused cells as spaces for the LCD.
clearRows:
    ld hl,result
    ld (outptr),hl
    ld de,result+1
    ld (hl),' '
    ld bc,endout-result-1
    ldir
    xor a
    ld (col),a
    ld (lines),a
    ld (scroll),a
    ld (editGuide),a
    ret
put:
    push hl
    push af
    ld a,(col)
    cp 24
    call z,newline
    ld a,(lines)
    cp 25
    jr nc,putSkip
    ld hl,col
    inc (hl)
    ld hl,(outptr)
    pop af
    ld (hl),a
    inc hl
    ld (outptr),hl
    pop hl
    ret
putSkip:
    pop af
    pop hl
    ret
newline:
    push hl
    push de
    ld a,(lines)
    cp 25
    jr nc,rowEnd
    inc a
    ld (lines),a
    ld a,(col)
    ld e,a
    ld a,24
    sub e
    ld e,a
    ld d,0
    ld hl,(outptr)
    add hl,de
    ld (outptr),hl
    xor a
    ld (col),a
rowEnd:
    pop de
    pop hl
    ret
puts:
    ld a,(hl)
    or a
    ret z
    call put
    inc hl
    jr puts
minus:
    ld a,'-'
    jr put
slash:
    ld a,'/'
    jr put
bracket:
    ld a,'('
    jr put
endBracket:
    ld a,')'
    jr put
symbolX:
    ld a,(special)
    cp 11
    ld a,'T'
    jr z,put
    ld a,'X'
    jr put
plusSign:
    ld a,'+'
    jr put
equals:
    ld a,'='
    jr put
tag:
    call put
    jr equals
signedNum:
    bit 7,h
    jr z,number
    call minus
    call negative
number:
    push de
    push bc
    ld de,10
    call divide
    push bc
    ld a,h
    or l
    call nz,number
    pop bc
    ld a,c
    add a,'0'
    call put
    pop bc
    pop de
    ret
frac:
    call reduce
    call signedNum
denom:
    ld a,d
    or a
    jr nz,showDen
    ld a,e
    dec a
    ret z
showDen:
    call slash
    ex de,hl
    jr number
; Suppress magnitude 1 before a variable.
magnitude:
    ld a,h
    or a
    jr nz,number
    ld a,l
    dec a
    ret z
    jr number
formatPoly:
    ; A=0 original, 1 derivative, 2 antiderivative.
    ld (modeP),a
    xor a
    ld (nonzero),a
    ld a,7
fmtNext:
    ld (power),a
    add a,a
    ld l,a
    ld h,0
    ld de,poly
    add hl,de
    ld e,(hl)
    inc hl
    ld d,(hl)
    ex de,hl
    ld a,h
    or l
    jr z,fmtSkip
    ld de,(poly+16)
    call reduce
    ld a,(modeP)
    or a
    jr z,fmtPlain
    dec a
    jr nz,fmtInt
    ld a,(power)
    or a
    jr z,fmtSkip
    ld c,a
    ld b,0
    push hl
    ld h,b
    ld l,c
    call reduce
    ex (sp),hl
    ex de,hl
    ex (sp),hl
    ld c,l
    ex de,hl
    pop de
    ld a,(power)
    dec a
    jr fmtTerm
fmtInt:
    push de
    ld a,(power)
    inc a
    ld e,a
    ld d,0
    call reduce
    ex (sp),hl
    ld c,e
    set 7,c
    ex de,hl
    pop hl
    ld a,(power)
    inc a
    jr fmtTerm
fmtPlain:
    ld c,1
    ld a,(power)
fmtTerm:
    call scaledTerm
fmtSkip:
    ld a,(power)
    dec a
    jp p,fmtNext
    ld a,(modeP)
    cp 2
    jr nz,fmtZero
    ld a,(nonzero)
    or a
    call nz,plusSign
    ld a,'C'
    jp put
fmtZero:
    ld a,(nonzero)
    or a
    ret nz
    ld a,'0'
    jp put
; HL/DE times X^A, omit zero terms.
term:
    ld c,1
scaledTerm:
    ld b,a
    ld a,h
    or l
    ret z
    bit 7,h
    jr z,termPos
    call minus
    call negative
    jr termAbs
termPos:
    ld a,(nonzero)
    or a
    call nz,plusSign
termAbs:
    ld a,1
    ld (nonzero),a
    ld a,b
    or a
    jp z,frac
    bit 7,c
    jr nz,termMag
    dec c
    jr z,termMag
    inc c
    call scaledNumber
    jr termX
termMag:
    call magnitude
termX:
    call symbolX
    ld a,b
    dec a
    jr z,termNoPow
    ld a,'^'
    call put
    ld a,b
    add a,'0'
    call put
termNoPow:
    bit 7,c
    jp z,denom
    res 7,c
    dec c
    jp z,denom
    inc c
    call slash
    ex de,hl
; Print HL*C without overflowing a signed word (C in 1..8).
; Split off the ones digit before multiplying, then propagate the carry.
scaledNumber:
    push bc
    push de
    ld b,0
    push bc
    ld de,10
    call divide
    pop de
    push de
    push bc
    call mul16
    pop bc
    pop de
    push hl
    ld h,b
    ld l,c
    call mul16
    ld de,10
    call divide
    pop de
    add hl,de
    ld a,h
    or l
    call nz,number
    ld a,c
    add a,'0'
    call put
    pop de
    pop bc
    ret
