; Shared function reader. Open parentheses belong to the key token.
xpToken:
    ld hl,xTokens
xpTry:
    ld b,(hl)
    inc hl
    inc b
    dec b
    jr z,xpClassic
    ld de,(readptr)
    push hl
xpLetter:
    ld a,(hl)
    or a
    jr z,xpYes
    ld a,(de)
    cp (hl)
    jr nz,xpNo
    inc hl
    inc de
    jr xpLetter
xpNo:
    pop hl
    call xSkip
    jr xpTry
xpYes:
    ld a,b
    cp 'i'
    jr nz,xpConfirmed
    ; Do not consume the I prefix of either INV( or IM(.
    ld a,(de)
    cp 'N'
    jr z,xpNo
    cp 'M'
    jr z,xpNo
xpConfirmed:
    pop hl
    ld a,b
    ld (xpExtended),a
    cp 'i'
    jr z,xpPi
    cp 'n'
    jr z,xpPi
    dec de
    ld (readptr),de
    jp tGroup
xpPi:
    ld (readptr),de
    ld bc,0
    jp tIntern
xpClassic:
    call peek
    cp 'A'
    jp z,tParam
    cp 'Y'
    jp z,tParam
    call matchFunction
    jp nc,syntaxError
    ld (readptr),hl
    ld a,b
    cp 4
    jp nz,tGroup
    call tGroup
    push af
    call tGet
    ld a,b
    call tGet
    cp $81
    jr z,xpLogAbs
    pop af
    ret
xpLogAbs:
    pop af
    ld a,8
    ld c,0
    jp tMake
