; Print the complete complex zero multiset of a nonconstant polynomial.
#include "shared.inc"
#include "cxstate.inc"
#include "realstate.inc"
.org mathSlot
    ld (oldsp),sp
    ld sp,stacktop
    ld hl,result
    ld de,lcd
    ld bc,240
    ldir
    call clearRows
    ld hl,czRun
    call protect
    jp nc,doneEngine
    call clearRows
czFail:
    ld hl,czMsg
    call puts
    call newline
    jp doneEngine
czMsg: .db "UNSOLVED",0
czRun:
    ld a,(cxValid)
    or a
    jr z,czFail
    ld a,(cxCount)
    ld hl,cxExpected
    cp (hl)
    jr nz,czFail
    ld a,'Z'
    call tag
    ld a,'%'
    call put
    ld hl,lcd
czLoop:
    push hl
    call cxShow
    pop hl
    ld de,16
    add hl,de
    ld a,(lines)
    cp 24
    jp nc,tooDeep
    ld a,(cxCount)
    dec a
    ld (cxCount),a
    jp z,newline
    ld a,','
    call put
    jr czLoop
#include "fp.inc"
#include "fpprint.inc"
#include "cxprint.inc"
