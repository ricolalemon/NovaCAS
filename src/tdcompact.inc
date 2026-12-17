; A long derivative can consume all space needed by integration. The
; start of the last card is preserved by its own error boundary.
tdCompact:
    ld a,8
    ld (special),a
    ld hl,(catchpc)
    ld de,result+2
    or a
    sbc hl,de
    jr c,tdDone
    add hl,de
    ld de,endout-1
    or a
    sbc hl,de
    jr nc,tdDone
    add hl,de
    dec hl
    ld a,(hl)
    cp '='
    jr nz,tdDone
    dec hl
    ld a,(hl)
    cp 'D'
    jr nz,tdDone
    ld de,(hint)
    ld a,e
    cp 2
    jr nz,tdDone
    ld a,(lines)
    sub d
    cp 5
    jr c,tdDone
    inc hl
    inc hl
    push hl
    push de
    ld a,(tMark)
    ld (tCount),a
    ld a,(tRoot)
    ld hl,tDiff
    call protect
    pop de
    pop hl
    jr c,tdDone
    push af
    ld (col),de
    ld (outptr),hl
    push hl
    ex de,hl
    ld hl,endout-1
    or a
    sbc hl,de
    ld b,h
    ld c,l
    pop hl
    ld (hl),' '
    inc de
    ldir
    pop af
    call cbCompact
tdDone:
    ld a,92
    ld (nextBank),a
    jp doneEngine
#include "shortform.inc"
