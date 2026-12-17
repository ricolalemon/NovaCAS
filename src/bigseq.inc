; Execute a finite sum/product in the long rational engine, retaining
; exact cancellation at every arithmetic node. IX points to a pair
; (signed numerator, positive denominator). The input DAG survives
; in the first 288 bytes of the LCD. No ordinary parser state is used.
#include "opstate.inc"
bsFuel = base+36
bsMain:
    ld hl,endout
    ld (outptr),hl
    ld hl,0
    ld (bFrac),hl
    ld (bMode),hl
    ld hl,6400
    ld (bsFuel),hl
    ld a,(special)
    cp 97
    ld hl,bfCompute
    jr z,bsBegin
    cp 96
    ld hl,bsDerivative
    jr z,bsBegin
    cp 78
    ld hl,gbMain
    jr z,bsBegin
    cp 75
    ld hl,bsPoly
    jr z,bsBegin
    ld hl,bsFold
bsBegin:
    call protect
    jp nc,doneEngine
    push hl
    call clearRows
    pop hl
    call puts
    call newline
    jp doneEngine
; Exact point derivative equals n! times the local Taylor coefficient.
bsDerivative:
    ld ix,bScratch
    ld hl,(base+28)
    call bsLiteral
    call bPush
    ld hl,(base+30)
    call bsLiteralDen
    call bPop
bsDFactor:
    ld a,(base+32)
    cp 2
    jp c,bsPrint
    dec a
    ld (base+32),a
    inc a
    push af
    call gbPush
    pop af
    ld h,0
    ld l,a
    call bsLiteral
    call brTimes
    jr bsDFactor
bsFold:
    ld ix,bScratch
    ld a,(opID)
    ld l,a
    ld h,0
    call bsLiteral
    ld hl,(sqIndex)
    dec hl
    ld de,(sqStop)
    or a
    sbc hl,de
    jr z,bsPrint
bsLoop:
    call bPush
    call bPush
    ld a,(opF)
    call bsValue
    ld a,(opID)
    or a
    jr nz,bsProduct
    call brAdd
    jr bsAdvance
bsProduct:
    call brTimes
bsAdvance:
    ld hl,(sqIndex)
    ld de,(sqStop)
    or a
    sbc hl,de
    jr z,bsReverse
    ld hl,(sqIndex)
    inc hl
    ld (sqIndex),hl
    jr bsLoop
bsReverse:
    ld a,(sqReverse)
    or a
    jr z,bsPrint
    ld a,(opID)
    or a
    jr nz,bsRecip
    call bNegate
    jr bsPrint
bsRecip:
    call brInvert
bsPrint:
    ld hl,bScratch+bSize
    call brUnit
    jr z,bsWhole
    ld a,1
    ld (bFrac),a
bsWhole:
    call clearRows
    ld a,'Y'
    call tag
    call bShow
    call newline
    ld a,(lines)
    cp 25
    ret c
    ld hl,130
    jp bLong

bsValue:
    ld hl,-(lcd+150)
    add hl,sp
    jp nc,tooDeep
    ld hl,(bsFuel)
    dec hl
    ld (bsFuel),hl
    bit 7,h
    jp nz,bsExhausted
    ld l,a
    ld h,0
    ld d,h
    ld e,l
    add hl,hl
    add hl,de
    ld de,lcd
    add hl,de
    ld a,(hl)
    inc hl
    ld b,(hl)
    inc hl
    ld c,(hl)
    or a
    jr nz,bsOp
    ld h,b
    ld l,c
    jp bsLiteral
bsOp:
    cp 'X'
    ld hl,(sqIndex)
    jp z,bsLiteral
    cp '+'
    jr z,bsBinary
    cp '-'
    jr z,bsBinary
    cp '*'
    jr z,bsBinary
    cp '/'
    jr z,bsBinary
    cp '^'
    jp nz,bsExhausted
bsBinary:
    push af
    push bc
    ld a,b
    call bsValue
    call bPush
    call bPush
    pop bc
    ld a,c
    call bsValue
    pop af
    cp '+'
    jp z,brAdd
    cp '-'
    jr z,bsMinus
    cp '^'
    jr z,bsPower
    cp '/'
    call z,brInvert
    jp brTimes
bsMinus:
    call bNegate
    jp brAdd
bsPower:
    ; Only integral exponents are accepted by this path.
    call bPush
    push ix
    pop hl
    call brUnit
    jp nz,bsExhausted
    call bPop
    call bLength
    ld a,h
    or a
    jp nz,bOverflow
    ld a,l
    cp 4
    jp nc,bOverflow
    ld b,l
    push ix
    pop de
    add hl,de
    inc hl
    inc hl
    ex de,hl
    ld hl,0
    ld a,b
    or a
    jr z,bsRaise
bsExpDigit:
    push bc
    push de
    ld de,100
    call mul16
    pop de
    push de
    ld a,(de)
    ld e,a
    ld d,0
    call add16
    pop de
    dec de
    pop bc
    djnz bsExpDigit
bsRaise:
    ld a,(ix+0)
    push af
    push hl
    call bPop
    call bPop
    pop hl
    pop af
    or a
    push hl
    call nz,brInvert
    pop hl
    push hl
    call bRaise
    call bPush
    pop hl
    call bRaise
    jp bPop
bsLiteral:
    push hl
    call bPush
    call bOne
    call bPop
    jr bsClearNum
bsLiteralDen:
    push hl
bsClearNum:
    call bZero
    pop hl
    bit 7,h
    jr z,bsAbs
    ld (ix+0),1
    call absolute
bsAbs:
    ld a,h
    or l
    ret z
    push ix
    pop de
    inc de
    inc de
    inc de
bsDigit:
    push de
    ld de,100
    call divide
    pop de
    ld a,c
    ld (de),a
    inc de
    inc (ix+1)
    ld a,h
    or l
    jr nz,bsDigit
    ret
bsExhausted:
    ld hl,bsLimit
    jp problem
bsLimit: .db "NEED CLOSED FORM",0

; Evaluate an antidifference with the same long rational arithmetic.
bsPoly:
    ld ix,bScratch
    ld hl,(sqStop)
    call bsAtPoint
    call bPush
    call bPush
    ld hl,(sqIndex)
    dec hl
    call bsAtPoint
    call bNegate
    call brAdd
    jp bsReverse
bsAtPoint:
    push hl
    ld hl,0
    call bsLiteral
    pop hl
    ld a,(opF)
    or a
    ret z
    ld de,lcd
bsAtTerm:
    push af
    push de
    push hl
    call bPush
    call bPush
    pop hl
    push hl
    call bsLiteral
    pop bc
    pop de
    push de
    push bc
    ld a,(de)
    ld l,a
    ld h,0
    call bRaise
    call bPush
    call bPush
    pop bc
    pop de
    push de
    push bc
    ld hl,3
    add hl,de
    ld e,(hl)
    inc hl
    ld d,(hl)
    inc hl
    push hl
    ex de,hl
    call bsLiteral
    call bPush
    pop hl
    ld e,(hl)
    inc hl
    ld d,(hl)
    ex de,hl
    call bsLiteral
    call bPop
    call brTimes
    call brAdd
    pop hl
    pop de
    pop af
    push hl
    ld hl,7
    add hl,de
    ex de,hl
    pop hl
    sub 7
    jr nz,bsAtTerm
    ret

#include "geomargs.inc"
#include "geomwide.inc"

#include "bfjet.inc"
