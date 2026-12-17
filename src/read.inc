; Literal reader and constant root cards, available to all overlays.
peek:
    ld hl,(readptr)
    ld a,(hl)
    ret
advance:
    ld hl,(readptr)
    inc hl
    ld (readptr),hl
    ld a,(hl)
    ret
isDigit:
    sub '0'
    cp 10
    ret
readNumber:
    call peek
    call isDigit
    jp nc,syntaxError
    ld hl,0
readMore:
    push af
    ld de,10
    call mul16
    pop af
    ld e,a
    ld d,0
    call add16
    push hl
    call advance
    call isDigit
    pop hl
    jr c,readMore
    ret

allRoots:
    ld hl,strAll
    jp puts
noRoots:
    ld hl,strNone
    jp puts
strAll: .db "ALL X",0
strNone: .db "NONE",0
