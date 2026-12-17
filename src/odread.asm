; Reparse a linear ODE without assuming a polynomial right-hand side.
; :r:g denotes y'=r*y+g. :a:b:c[:g[:y0[:y'0]]] is the general form.
#include "shared.inc"
#include "odstate.inc"
.org mathSlot
    jp odRead
    jp xpToken
    jp syntaxError
#define INVERTER 1
wRhs = base+65
xpExtended = base+68
odFields = base+69
odRead:
    ld (oldsp),sp
    ld sp,stacktop
    call clearRows
    ld hl,0
    ld (firsterr),hl
    ld (attempt),hl
    ld hl,odParse
    call protect
    jr c,odError
    ld a,odAlgebraBank
    ld (nextBank),a
    jp doneEngine
odError:
    ; Keep diagnostics on the ODE result page, never a generic scan.
    ld a,16
    ld (special),a
    call puts
    call newline
    jp doneEngine
odParse:
    call tInit
    ld a,$80
    ld (varFlags),a
    ld a,4
    ld (wRhs),a
    xor a
    ld (xpExtended),a
    ld (odStyle),a
    ld (odIV),a
    ld b,a
    ld hl,input
odCount:
    ld a,(hl)
    inc hl
    cp ':'
    jr nz,odOther
    inc b
odOther:
    or a
    jr nz,odCount
    ld a,b
    ld (odFields),a
    cp 2
    jr nz,odThree
    call odNumber
    call negative
    ld (odC),hl
    ld (odC+2),de
    ld hl,0
    ld (odA),hl
    inc hl
    ld (odA+2),hl
    ld (odB),hl
    ld (odB+2),hl
    jr odForce
odThree:
    call odNumber
    ld (odA),hl
    ld (odA+2),de
    call odNumber
    ld (odB),hl
    ld (odB+2),de
    call odNumber
    ld (odC),hl
    ld (odC+2),de
    ld hl,(odA)
    ld de,(odB)
    ld a,h
    or l
    or d
    or e
    jp z,syntaxError
    ld a,(odFields)
    cp 3
    jr nz,odForce
    ld hl,0
    xor a
    ld (tRoot),a
    jp odValidate
odForce:
    call odColon
    xor a
    call tExpr
    ld (tRoot),a
    call peek
    or a
    jr z,odValidate
    inc hl
    ld a,(hl)
    cp ':'
    jr z,odPoints
    ld a,1
    ld (odIV),a
    call odNumber
    ld (odU),hl
    ld (odU+2),de
    ld hl,(odA)
    ld a,h
    or l
    jr z,odValidate
    call odNumber
    ld (odV),hl
    ld (odV+2),de
    jr odValidate
; :a:b:c:f::s:u[:v] means Y(s)=u and, for order two, Y'(s)=v.
; :a:b:c:f::s:u:t:v specifies Y(s)=u and Y(t)=v instead.
odPoints:
    ld (readptr),hl
    call odNumber
    ld (odStart),hl
    ld (odStart+2),de
    call odNumber
    ld (odU),hl
    ld (odU+2),de
    ld a,1
    ld (odStyle),a
    ld hl,(odA)
    ld a,h
    or l
    jr z,odValidate
    call odNumber
    ld (odV),hl
    ld (odV+2),de
    ld a,2
    ld (odStyle),a
    call peek
    or a
    jr z,odValidate
    call odNumber
    ld bc,(odV)
    ld (odEnd),bc
    ld bc,(odV+2)
    ld (odEnd+2),bc
    ld (odV),hl
    ld (odV+2),de
    ld a,3
    ld (odStyle),a
odValidate:
    call peek
    or a
    jp nz,syntaxError
    ld a,(varFlags)
    cp $80
    jp nz,syntaxError
    ret
odNumber:
    call odColon
    xor a
    call tExpr
    call wEval
    jp c,syntaxError
    ret
odColon:
    call peek
    cp ':'
    jp nz,syntaxError
    jp advance
#include "eval.inc"
#include "xnames.inc"
#include "xtoken.inc"
