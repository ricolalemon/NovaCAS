#include "shared.inc"
#include "change.inc"
.org mathSlot
    jp lMain
    jp tNo
    jp lExtra
#include "definite.inc"
lMain:
    ld (oldsp),sp
    ld sp,stacktop
    call clearRows
    ld a,'F'
    call tag
    ld hl,lPrimitive
    call card
    ld hl,lBounds
    call puts
    ld hl,lLimits
    call card
    ld hl,lInt
    call puts
    ld hl,lValue
    call protect
    jr c,lLong
    call newline
    jp dfDone
lLong:
    ; The actual endpoint value takes precedence over a long primitive.
    call clearRows
    ld hl,lBounds
    call puts
    ld hl,lLimits
    call card
    ld hl,lInt
    call puts
    ld a,(dfResult)
    cp 255
    jr z,lDifference
    call cbCompact
    jp dfDone
lDifference:
    ld hl,lValue
    call card
    jp dfDone
lBounds: .db "FROM,TO=",0
lInt: .db "INT=",0
lPrimitive:
    ld a,(uSum)
    jp tOutput
lLimits:
    ld a,(dfLo)
    call tOutput
    ld a,','
    call put
    ld a,(dfHi)
    jp tOutput
lValue:
    ld a,(dfResult)
    cp 255
    jp z,lrDifference
    jp tOutput

#include "extrafmt.inc"
lExtra:
    cp 'z'
    jp z,pExtra
    ld hl,dfChecked
    bit 1,(hl)
    jp z,pExtra
    jp xcExtra
#include "xnames.inc"
#include "xprint.inc"

#include "longrat.inc"

#include "shortform.inc"
