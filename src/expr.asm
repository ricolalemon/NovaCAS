; A shared, relocatable-at-build-time rendering + calculus layer.
; It replaces editorial UI code only while the engine is running.
#include "shared.inc"
.org auxSlot
; Output infix with precedence, also parenthesizing the base of a power.
tOutput:
    ld d,0
tWrite:
    push af
    ld a,(lines)
    cp 21
    jp nc,tLimit
    pop af
    call tSafe
    push de
    call tGet
    pop de
    jr nz,tNotNum
    ld h,b
    ld l,c
    jp number
tNotNum:
    cp '^'
    jr z,tBinary
    cp 'A'
    jp nc,tPrintExt
    cp 9
    jr nc,tBinary
    push bc
    cp 8
    jr nz,tSimpleFun
    ld hl,lnAbs
    call puts
    pop af
    call tOutput
    call endBracket
    jp endBracket
tSimpleFun:
    call tToken
    call puts
    pop af
    call tOutput
    jp endBracket
tBinary:
    ld e,c
    call tPrec
    push af
    ld a,c
    cp d
    push af
    call c,bracket
    pop af
    pop hl                 ; H=operator
    push af
    ld a,h
    cp '^'
    jr nz,tWriteL
    inc c
tWriteL:
    ld d,c
    push de
    push hl
    ld a,b
    or a
    jr nz,tLeft
    ld a,h
    cp '-'
    jr z,tSkipL
    xor a
tLeft:
    call tWrite
tSkipL:
    pop af
    call put
    pop de
    cp '^'
    jr z,tPowerR
    inc d
    jr tRightOut
tPowerR:
    dec d
tRightOut:
    ld a,e
    call tWrite
    pop af
    ret nc
    jp endBracket

#include "rules.inc"
