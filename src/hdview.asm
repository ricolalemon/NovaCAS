#include "shared.inc"
#include "hdstate.inc"
hvStore = sFence-132
hvTerms = hvStore
hvAny = base+46
hvFact = base+47
hvCore = base+52
hvNum = base+28
hvDen = base+30
.org mathSlot
    jp hvMain
    jp tNo
    jp xcExtra
#include "xnames.inc"
#include "xprint.inc"
hvMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld a,16
    ld (special),a
    ld hl,hdTerms
    ld de,hvTerms
    ld bc,132
    ldir
    call clearRows
    ld a,(hdMode)
    cp 4
    jp z,hvTaylor
    cp 2
    jp z,hvTaylor
    ld a,'Y'
    call tag
    ld hl,hvShow
    call protect
    jr c,hvShort
    ld a,(lines)
    cp 8
    jr c,hvFinish
    call clearRows
    ld a,'Y'
    call tag
hvShort:
    ld a,(hdAnswer)
    call cbCompact
    jp doneEngine
hvFinish:
    call newline
    jp doneEngine
hvShow:
    ld a,(hdAnswer)
    jp tOutput
#include "shortform.inc"

; Print a local polynomial in T, never a decimal approximation. Cancel
; factorial factors one at a time before multiplying denominators. If
; that exceeds the rational word size, keep n! as exact notation.
hvTaylor:
    xor a
    ld (hdIndex),a
    ld (hvAny),a
    ld hl,hvHeading
    call protect
    jp c,hvFail
hvNext:
    ld a,(hdIndex)
    ld hl,hdOrder
    cp (hl)
    jr c,hvMore
    jr z,hvMore
    ld a,(hvAny)
    or a
    jr nz,hvO
    ld a,'0'
    call put
hvO:
    ld hl,hvTail
    call puts
    ld a,(hdIndex)
    call hvPower
    call endBracket
    jp hvFinish
hvMore:
    ld hl,hdMode
    bit 2,(hl)
    jr z,hvTree
    add a,a
    add a,a
    ld e,a
    ld d,0
    ld hl,hvStore
    add hl,de
    ld c,(hl)
    inc hl
    ld b,(hl)
    inc hl
    ld e,(hl)
    inc hl
    ld d,(hl)
    ld h,b
    ld l,c
    xor a
    ld (hvFact),a
    inc a
    jr hvGotScale
hvTree:
    ld e,a
    ld d,0
    ld hl,hvTerms
    add hl,de
    ld a,(hl)
    or a
    jr z,hvAdvance
    ld (hvCore),a
    xor a
    ld (hvFact),a
    ld hl,hvScale
    call protect
    jr nc,hvGotScale
    ld hl,hvUnscaled
    call protect
    jr c,hvRaw
    push af
    ld a,(hdIndex)
    ld (hvFact),a
    pop af
    jr hvGotScale
hvRaw:
    ld hl,1
    ld de,1
    ld a,(hdIndex)
    ld (hvFact),a
    ld a,(hvCore)
hvGotScale:
    ld (hvCore),a
    ld (hvNum),hl
    ld (hvDen),de
    ld hl,hvWrite
    call protect
    jp c,hvFail
hvAdvance:
    ld hl,hdIndex
    inc (hl)
    jp hvNext
hvFail:
    push hl
    call clearRows
    pop hl
    call puts
    jp hvFinish
hvHeading:
    ld hl,hvShift
    call puts
    ld a,(kAt)
    or a
    jr z,hvAtZero
    call minus
    ld a,(kAt)
    ld d,2
    call tWrite
hvAtZero:
    call newline
    ld a,'P'
    jp tag
hvShift: .db "T=X",0
hvTail: .db "+O(",0
hvScale:
    call hvUnscaled
    push af
    ld a,(hdIndex)
    cp 2
    jr c,hvScaled
    ld b,a
hvCancel:
    push bc
    push de
    ld e,b
    ld d,0
    call reduce
    pop bc
    push hl
    ld h,b
    ld l,c
    call mul16
    ex de,hl
    pop hl
    pop bc
    dec b
    ld a,b
    cp 2
    jr nc,hvCancel
hvScaled:
    pop af
    ret
hvUnscaled:
    ld a,(hvCore)
    jp qSplitCore
hvWrite:
    ld a,(lines)
    cp 20
    jp nc,tLimit
    ld hl,(hvNum)
    ld a,h
    or l
    ret z
    bit 7,h
    jr z,hvPositive
    call minus
    call negative
    jr hvMagnitude
hvPositive:
    ld a,(hvAny)
    or a
    call nz,plusSign
hvMagnitude:
    ld a,(hdIndex)
    or a
    jr nz,hvTerm
    ld a,(hvCore)
    cp 1
    jr nz,hvTerm
    call number
    jr hvFraction
hvTerm:
    ld a,h
    or a
    jr nz,hvCoefficient
    ld a,l
    dec a
    jr z,hvSymbol
hvCoefficient:
    call number
    ld a,'*'
    call put
hvSymbol:
    ld a,(hvCore)
    cp 1
    jr z,hvVariable
    ld d,2
    call tWrite
    ld a,(hdIndex)
    or a
    jr z,hvFraction
    ld a,'*'
    call put
hvVariable:
    ld a,(hdIndex)
    call hvPower
hvFraction:
    ld de,(hvDen)
    call denom
    ld a,(hvFact)
    cp 2
    jr c,hvSet
    push af
    call slash
    pop af
    call hvNumber
    ld a,'!'
    call put
hvSet:
    ld a,1
    ld (hvAny),a
    ret
hvPower:
    push af
    ld a,'T'
    call put
    pop af
    cp 1
    ret z
    ld b,a
    ld a,'^'
    call put
    ld a,b
hvNumber:
    ld l,a
    ld h,0
    jp number
#include "construct.inc"
#include "fractions.inc"
#include "factorq.inc"
