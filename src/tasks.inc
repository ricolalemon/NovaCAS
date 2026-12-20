; Arrow keys on ZOOM select two indexed example sheets. Navigation
; preserves the current expression and any previous result. Committing
; a number loads a real editable example and its operation-specific key.
helpKey:
    ld a,c
    cp 5
    jp nc,refresh
    and 1
    ld a,11
    jr z,showTasks
    dec a
showTasks:
    jp showPage
selectTask:
    ld b,d                       ; D=0 from actionAddress
    ld c,e
    ld de,result
    ldir                         ; two hints, a footer, then a terminated sample
reloadTask:
    call resetInput       ; also invalidates editCache
    ld hl,result+68
    call copyExample
    ld a,255
    ld (editGuide),a
    jp refresh
barTask = result+48

; If the cursor is already inside a formula, insert the short token
; from RAM, leaving the live guide in place. Carry = local record.
chooseAction:
    ld a,(helpOpen)
    sub 7
    cp 2
    ret nc
    ld a,(fresh)
    ld b,a
    ld a,(editing)
    or b
    ret nz
    ld a,(cursor)
    or a
    ret z
    ld de,8
    add hl,de
    scf
    ret
