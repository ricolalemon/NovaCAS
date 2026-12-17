; Base-10000 leaves avoid limiting numerical inputs to a signed word.
; Reuse the ordinary DAG operators instead of embedding rounded values.
npValue = base+57
npDigits = base+58
npPlaces = base+59
npChunk = base+60
npInitial = base+62
npLiteral:
    xor a
    ld (npValue),a
    ld (npDigits),a
    ld hl,0
    ld (npChunk),hl
    dec a
    ld (npPlaces),a
    call peek
    cp '.'
    jr z,npDot
    call isDigit
    jp nc,syntaxError
    jr npRead
npLoop:
    call peek
    cp '.'
    jr nz,npMoreDigits
    ld a,(npPlaces)
    inc a
    jp nz,syntaxError
npDot:
    xor a
    ld (npPlaces),a
    call advance
    call isDigit
    jp nc,syntaxError
    jr npRead
npMoreDigits:
    call isDigit
    jr nc,npFinish
npRead:
    ld e,a
    ld d,0
    ld hl,(npChunk)
    add hl,hl
    ld b,h
    ld c,l
    add hl,hl
    add hl,hl
    add hl,bc
    add hl,de
    ld (npChunk),hl
    ld a,(npPlaces)
    inc a
    jr z,npIntegral
    ld (npPlaces),a
npIntegral:
    call advance
    ld hl,npDigits
    inc (hl)
    ld a,(hl)
    cp 4
    call z,npFlush
    jr npLoop
npFinish:
    call npFlush
    ld a,(npPlaces)
    inc a
    jr z,npWhole
    dec a
    ld c,a
    ld b,0
    call tConst
    push af
    ld bc,10
    call tConst
    pop de
    ld c,d
    ld b,a
    ld a,'^'
    call tMake
    ld c,a
    ld a,(npValue)
    ld b,a
    ld a,'/'
    jp tMake
npWhole:
    ld a,(npValue)
    ret
npFlush:
    ld a,(npDigits)
    or a
    ret z
    ld a,(npValue)
    or a
    jr z,npFirst
    push af
    ld a,(npDigits)
    dec a
    add a,a
    ld e,a
    ld d,0
    ld hl,npPowers10
    add hl,de
    ld c,(hl)
    inc hl
    ld b,(hl)
    call tConst
    ld c,a
    pop de
    ld b,d
    ld a,'*'
    call tMake
npFirst:
    push af
    ld bc,(npChunk)
    call tConst
    ld c,a
    pop de
    ld b,d
    ld a,'+'
    call tMake
    ld (npValue),a
    xor a
    ld (npDigits),a
    ld hl,0
    ld (npChunk),hl
    ret
npPowers10: .dw 10,100,1000,10000
