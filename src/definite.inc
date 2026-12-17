; Persistent fields for ::F:L:H. The expression, limits and primitive
; live in the same immutable DAG. No interpolation through LCD text.
dfRaw = base+25
dfLo = base+28
dfHi = base+29
dfLoN = base+30
dfLoD = base+32
dfHiN = base+34
dfHiD = base+36
dfLoTag = base+38
dfHiTag = base+39
dfResult = base+69
dfPolicy = base+70
dfAtLo = base+72
dfAtHi = base+73
dfChecked = base+74
dfParseBank = 27
dfDomainBank = 28
dfEndpointBank = 29
dfShowBank = 30
dfSpecialBank = 31
dfImproperBank = 32
dfNext:
    ld (nextBank),a
    jp doneEngine
dfError:
    push hl
    call clearRows
    pop hl
    call puts
    call newline
dfDone:
    ld a,16
    ld (special),a
    jp doneEngine
dfUnsupported:
    ld hl,dfNoRule
    jr dfError
dfUncertain:
    ld hl,dfCheck
    jr dfError
dfDiverges:
    ld hl,dfBad
    jr dfError
dfNoRule: .db "INT=NO CLOSED FORM",0
dfCheck: .db "INT=CHECK INTERVAL",0
dfBad: .db "INT=DIVERGES",0
dfIntegrate:
    ld a,4
    ld (uState),a
    ld a,23
    jr dfNext
