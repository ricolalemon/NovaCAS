; A single previous entry, including its cursor. Never create a VAT
; variable. The only mutable area in the executing image is cleared
; before every idle wait as well as on exit. During GetKey the data
; live in pixels already sent to the physical LCD. The fast redraw
; invalidates these rows and the adjacent idle routine unconditionally.
entryPark = lcd+132
beforeWait:
    ld hl,entryCache
    ld de,entryPark
    ld bc,72
    ldir
    call clearEntry
    jp waitKey
clearEntry:
    ld hl,entryCache
erase72:
    ld bc,71
    jp fillZero
unpark:
    ld hl,entryPark
    ld de,entryCache
    ld bc,72
    ldir
    ret
keepEntry:
    ld a,(fresh)
    or a
    ret nz
    ld a,(length)
    or a
    ret z
    push hl
    push de
    push bc
    ld hl,(cursor)
    ld (entryCache),hl
    ld hl,input
    ld de,entryCache+2
    ld bc,70
    ldir
    pop bc
    pop de
    pop hl
    ret
; The physical 2nd ENTER yields kLastEnt. If some other TI function
; used the display buffer, never copy an invalid record to the input.
lastEntry:
    ld hl,(entryCache)
    ld a,h
    or a
    jr z,beforeWait
    cp 70
    jr nc,beforeWait
    cp l
    jr c,beforeWait
    ld b,a
    ld hl,entryCache+2
lastCheck:
    ld a,(hl)
    cp '!'
    jr c,beforeWait
    cp '_'
    jr nc,beforeWait
    inc hl
    djnz lastCheck
    ld a,(hl)
    or a
    jr nz,beforeWait
    ld hl,(cursor)
    ld de,(entryCache)
    ld (cursor),de
    ld (entryCache),hl
    ld hl,input
    ld de,entryCache+2
    ld b,70
lastSwap:
    ld a,(de)
    ld c,(hl)
    ld (hl),a
    ld a,c
    ld (de),a
    inc de
    inc hl
    djnz lastSwap
    xor a
    ld (editGuide),a
    ld (editCache),a
    jp backEdit
; Appending only at end-of-input protects the meaning of an edit in
; the middle. A stray closer, unfinished operator or overflow vetoes
; the entire append. Keep the original cursor + text for 2nd ENTER.
finishGroups:
    ld bc,(cursor)
    ld a,b
    or a
    ret z
    cp c
    ret nz
    ld hl,input
    ld c,0
countOpen:
    ld a,(hl)
    inc hl
    cp '('
    jr nz,countRight
    inc c
countRight:
    cp ')'
    jr nz,countRest
    dec c
    ret m
countRest:
    djnz countOpen
    inc c
    dec c
    ret z
    cp ')'
    jr z,appendRight
    cp '!'
    jr z,appendRight
    cp '0'
    ret c
    cp ':'
    ret z
    cp '^'
    ret z
appendRight:
    ld a,(length)
    add a,c
    cp maxlen+1
    ret nc
    push af
    call keepEntry
    pop af
    ld (length),a
    ld (cursor),a
    ld b,c
putRight:
    ld (hl),')'
    inc hl
    djnz putRight
    ld (hl),b
    ret
lastHelp: .db "2ND ENTER LAST <> MOVE",0
