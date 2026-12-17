; Extended grammar. Validate recalled text in scratch memory so that
; an unsupported result can never overwrite the user's current input.
#include "shared.inc"
#include "eqstate.inc"
.org mathSlot
    jp xpMain
    jp xpToken
    jp tNo
    jp npLiteral
#include "xnames.inc"
xpExtended = base+68
xpRecall = base+69
xpSize = base+67
xpText = lcd+310
xpMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld a,(special)
    ld (xpRecall),a
    cp 43
    jr nz,xpNotRecall
    ld a,(menuOrig)
    cp 115
    jp z,xpCommit
    ld a,43
xpNotRecall:
    cp 41
    call z,opCheck
    ld a,(xpRecall)
    ; A direct WINDOW request may precede any output. On parse
    ; failure the diagnostic unwinder must never clear from address 0.
    cp 59
    jr nz,xpNotMatrix
    call xpMatrix
    jr xpScratch
xpNotMatrix:
    cp 43
    jr nz,xpHaveRows
xpScratch:
    ld hl,endout
    ld (outptr),hl
xpHaveRows:
    ld hl,0
    ld (attempt),hl
    ld (firsterr),hl
    ld hl,xpParse
    call protect
    ld a,(xpRecall)
    jr c,xpBad
    cp 86
    jr nz,xpRegular
    ld a,87
    jr xpNext
xpRegular:
    cp 43
    jp z,xpCommit
    cp 46
    jr z,xpConstant
    cp 59
    ld a,60
    jr z,xpNext
    ld a,(xpExtended)
    or a
    ld a,(special)
    jr z,xpNext
    ld a,(varFlags)
    or a
    ld a,42
    jr nz,xpNext
    ld a,(tCount)
xpLook:
    dec a
    cp 5
    jr c,xpConstant
    push af
    call tGet
    jr z,xpContinue
    ld a,b
    cp 4
    jr z,xpVariable
    ld a,c
    cp 4
    jr z,xpVariable
xpContinue:
    pop af
    jr xpLook
xpVariable:
    pop af
    ld a,eiBank
    jr xpNext
xpConstant:
    ld a,47
xpNext:
    ld (nextBank),a
    jp doneEngine
xpBad:
    cp 41
    jr nz,xpNotOrdinary
    ; Permit implicit products such as AB, TA and XYU when the
    ; previous grammar cannot parse the expression.
    ld de,input
xpExtra:
    ld a,(de)
    inc de
    or a
    jp z,parseError
    cp 'B'
    jp z,nvRoute
    cp 'Z'
    jp z,nvRoute
    cp 'U'
    jr z,xpMaybeExtra
    cp 'T'
    jr z,xpMaybeExtra
    cp 'N'
    jr nz,xpExtra
xpMaybeExtra:
    ld a,(de)
    cp 'A'
    jp z,nvRoute
    cp 'X'
    jp nc,nvRoute
    jr xpExtra
xpNotOrdinary:
    cp 43
    jp nz,parseError
    ld a,5
    ld (menuPage),a
    xor a
    ld (menuPress),a
    ld a,40
    jr xpNext
xpCommit:
    ; Save only after a complete successful reparse. Failure must keep
    ; both the displayed expression and the previous recall unchanged.
    ld hl,(cursor)
    ld (entryCache),hl
    ld hl,input
    ld de,entryCache+2
    ld bc,70
    ldir
    ld hl,xpText
    ld de,input
    ld a,(xpSize)
    ld (length),a
    ld (cursor),a
    ld c,a
    ld b,0
    inc bc
    ldir
    xor a
    ld (editing),a
    ld (fresh),a
    ld (menuPage),a
    jp doneEngine
xpParse:
    call tInit
    ld a,(xpRecall)
    cp 43
    jr nz,xpNormal
    ld hl,xpText
    ld (readptr),hl
xpNormal:
    ld a,(xpRecall)
    cp 43
    ld a,$80
    jr nz,xpFlags
    ld a,(menuOrig)
    cp 69
    ld a,$80
    jr nz,xpFlags
    ld a,$c0
xpFlags:
    ld (varFlags),a
    xor a
    ld (xpExtended),a
    ld (base+66),a
    call tSingle
    ld hl,varFlags
    res 7,(hl)
    ret
#include "xtoken.inc"
#include "numliteral.inc"

#include "opcheck.inc"

; A square row-major list on WINDOW requests the exact spectrum.
xpMatrix:
    ld a,(length)
    or a
    ret z
    ld b,a
    ld hl,input
    ld c,1
xpMxCount:
    ld a,(hl)
    inc hl
    cp ':'
    jr nz,xpMxMore
    inc c
xpMxMore:
    djnz xpMxCount
    ld a,c
    cp 4
    jr z,xpMxGo
    cp 9
    jr z,xpMxGo
    cp 16
    ret nz
xpMxGo:
    ld a,98
    jp xpNext
