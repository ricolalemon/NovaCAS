; Only reserve a name when the complete token, including '(', matches.
#include "opstate.inc"
#include "opnames.inc"
opCheck:
    call nvTest
    ld hl,opNames
opTry:
    ld a,(hl)
    or a
    ret z
    ld b,a
    inc hl
    ld de,input
opLetter:
    ld a,(hl)
    or a
    jr z,opFound
    ld a,(de)
    inc de
    cp (hl)
    inc hl
    jr z,opLetter
opSkip:
    ld a,(hl)
    inc hl
    or a
    jr nz,opSkip
    jr opTry
opFound:
    ld (readptr),de
    ld a,e
    sub input & 255
    ld (opStart),a
    ld a,b
    dec a
    ld (opID),a
    ld a,opBank
    ld (nextBank),a
    jp doneEngine

; Match tokens even inside an older operation, e.g. DIFF(F(X):2).
; A literal F of ERF or DIFF and H of SINH must stay with the word.
nvTest:
    ld de,input
nvTestNext:
    ld a,(de)
    or a
    ret z
    cp 'A'
    jr c,nvSkipOne
    cp 'Z'
    jr z,nvRoute
    cp 'B'
    jr z,nvExtra
    cp 'U'
    jr z,nvExtra
    cp 'T'
    jr z,nvExtra
    cp 'N'
    jr nz,nvNoN
nvExtra:
    ; Recognize standalone parameters, but leave ABS, SUM, SUB,
    ; INV, TAY, ATAN, SINH, FRESNELC and other names intact.
    ld hl,input
    or a
    sbc hl,de
    jr z,nvRight
    dec de
    ld a,(de)
    inc de
    cp 'A'
    jr c,nvRight
    cp 'X'
    jr c,nvNoN
nvRight:
    inc de
    ld a,(de)
    dec de
    cp 'A'
    jr c,nvRoute
    cp 'X'
    jr nc,nvRoute
nvNoN:
    ld hl,nvCommands
nvNameNext:
    ld a,(hl)
    or a
    jr z,nvSkipOne
    push de
nvTryLetter:
    ld a,(hl)
    or a
    jr z,nvMatched
    ld a,(de)
    inc de
    cp (hl)
    inc hl
    jr z,nvTryLetter
nvNoMatch:
    ld a,(hl)
    inc hl
    or a
    jr nz,nvNoMatch
    pop de
    jr nvNameNext
nvSkipOne:
    inc de
    jr nvTestNext
nvMatched:
    pop de
    ld hl,input
    or a
    sbc hl,de
    jr z,nvRoute
    dec de
    ld a,(de)
    inc de
    ld c,a
    ld a,(de)
    cp 'F'
    jr nz,nvMaybeH
    ld a,c
    cp 'R'
    jr z,nvSkipOne
    cp 'F'
    jr z,nvSkipOne
    jr nvRoute
nvMaybeH:
    cp 'H'
    jr nz,nvRoute
    ld a,c
    cp 'S'
    jr z,nvSkipOne
    cp 'N'
    jr z,nvSkipOne
nvRoute:
    ld a,115
    ld (nextBank),a
    jp doneEngine
nvCommands:
    .db "SIMP(",0,"INT(",0,"DER(",0,"AT(",0,"DOM(",0
    .db "WITH(",0,"TEXP(",0,"TCOL(",0,"DEF(",0,"SHOW(",0,"DEL(",0
    .db "SCAN(",0,"DET(",0,"FACT(",0,"LIM(",0,"SER(",0
    .db "EXPAND(",0,"FACTOR(",0,"SOLVE(",0,"F(",0,"G(",0,"H(",0
    .db "WM(",0,"GAMMA(",0,"PSI(",0,"KUM(",0,"EIN(",0,0
