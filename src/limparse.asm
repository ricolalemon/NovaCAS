; STAT with an explicit point. Read F:point as two DAGs, without
; changing the expression or the ordinary matrix/system grammar.
#include "shared.inc"
#include "limstate.inc"
.org mathSlot
    jp lpMain
    jp lpToken
    jp lpExtra
xpExtended = base+68
lpMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld a,(special)
    cp liResume
    jp z,lpResume
    cp liFinish
    jp z,lpFinish
    call clearRows
    ld hl,0
    ld (firsterr),hl
    ld (attempt),hl
    ld hl,lpParse
    call protect
    jr c,lpFail
    ld a,liRewrite
    ld (nextBank),a
    jp doneEngine
lpFail:
    push hl
    ld hl,lpAt
    call puts
    ld a,'?'
    call put
    call newline
    ld hl,lpLim
    call puts
    pop hl
    call puts
    call newline
    jp lpDone
lpParse:
    call tInit
    call lpExplicit
    jr nz,lpUsual
    ld hl,input+4
    ld (readptr),hl
lpUsual:
    ld a,$80
    ld (varFlags),a
    xor a
    ld (liInput),a
    ld (xpExtended),a
    call tExpr
    ld (liFun),a
    call peek
    cp ':'
    jp nz,syntaxError
    call advance
    ld a,1
    ld (liInput),a
    xor a
    call tExpr
    ld (liAt),a
    call lpExplicit
    jr nz,lpClosed
    call peek
    cp ')'
    jp nz,syntaxError
    call advance
lpClosed:
    call peek
    or a
    jp nz,syntaxError
    ld a,(varFlags)
    cp $80
    jp nz,syntaxError
    ld a,(tCount)
    ld (liSize),a
    ld a,(liAt)
    call moGet
    jp c,syntaxError
    ld (liKind),a
    ld (liNum),hl
    ld (liDen),de
    call lpExplicit
    ret z
    ld hl,(point)
    ld a,h
    or l
    ret z
    ld a,(liKind)
    cp 2
    jr z,lpFlip
    ld de,1
    call fKeep
    ld hl,(liNum)
    ld de,(liDen)
    call fPlus
    ld (liNum),hl
    ld (liDen),de
    ld a,h
    or l
    jr nz,lpAdjusted
    ld (liKind),a
lpAdjusted:
    ld a,(liKind)
    call mkMono
    jr lpSaveAt
lpFlip:
    bit 0,l
    ret z
    ld hl,(liNum)
    call negative
    ld (liNum),hl
    ld a,h
    push af
    ld a,'z'
    ld bc,0
    call tIntern
    pop bc
    bit 7,b
    call nz,mkNegate
lpSaveAt:
    ld (liAt),a
    ld a,(tCount)
    ld (liSize),a
    ret
lpToken:
    ld hl,liInput
    bit 0,(hl)
    jp z,xpToken
    cp 'I'
    jp nz,xpToken
    ld hl,(readptr)
    inc hl
    ld a,(hl)
    cp 'N'
    jp nz,syntaxError
    inc hl
    ld a,(hl)
    cp 'F'
    jp nz,syntaxError
    inc hl
    ld (readptr),hl
    ld a,'z'
    ld bc,0
    jp tIntern
lpExplicit:
    ld a,(input)
    cp 'L'
    ret nz
    ld a,(input+1)
    cp 'I'
    ret nz
    ld a,(input+2)
    cp 'M'
    ret
lpExtra:
    cp 'z'
    jp nz,xcExtra
    ld hl,fInfinity
    jp puts
lpResume:
    ; The continuity pass keeps AT and the result in dfLo/dfResult.
    ld a,(base+28)
    ld (liAt),a
    xor a
    ld (liKind),a
    ld a,(base+69)
    ld (liLeft+1),a
    ld (liRight+1),a
    inc a
    ld a,liUnknown
    jr z,lpNoValue
    ld a,liSym
lpNoValue:
    ld (liLeft),a
    ld (liRight),a
    jr lpPrint
lpFinish:
    ld hl,result
    ld de,lcd
    ld bc,288
    ldir
    ld a,(liSize)
    ld (tCount),a
    ld (tMark),a
lpPrint:
    call clearRows
    ld hl,lpAt
    call puts
    ld hl,lpPoint
    call card
    ld hl,lpLim
    call puts
    ld a,(liKind)
    cp 2
    jr z,lpInf
    ld hl,lpBoth
    call card
    ld hl,lpLeft
    call puts
    ld hl,lpLValue
    call card
    ld hl,lpRight
    call puts
lpInf:
    ld hl,lpRValue
    call card
lpDone:
    ld a,liPrepare
    ld (special),a
    jp doneEngine
lpPoint:
    ld a,(liAt)
    jp tOutput
lpBoth:
    ld a,(liLeft)
    ld hl,liRight
    cp (hl)
    jr nz,lpDifferent
    or a
    jr z,lpEqual
    cp liSym
    jr z,lpLValue
    jr nc,lpEqual
    jr lpLValue
lpEqual:
    ld de,liLeft+1
    inc hl
    ld b,4
lpEach:
    ld a,(de)
    cp (hl)
    jr nz,lpUnequal
    inc de
    inc hl
    djnz lpEach
lpLValue:
    ld ix,liLeft
    jr lpValue
lpRValue:
    ld ix,liRight
lpValue:
    ld a,(ix)
    or a
    jr z,lpRatio
    cp liPiScale
    jp nc,lpPi
    cp liExponential
    jr z,lpExp
    cp liSym
    ld a,(ix+1)
    jp z,tOutput
    ld a,(ix)
    dec a
    add a,a
    ld l,a
    ld h,0
    ld de,lpOutcomes
    add hl,de
    ld e,(hl)
    inc hl
    ld d,(hl)
    ex de,hl
    jp puts
lpExp:
    ld hl,fExp
    call puts
    call lpRatio
    jp endBracket
lpRatio:
    ld l,(ix+1)
    ld h,(ix+2)
    ld e,(ix+3)
    ld d,(ix+4)
    jp frac
lpDifferent:
    cp liUnknown
    ld hl,lpUnknown
    jp z,puts
    ld a,(liRight)
    cp liUnknown
    jp z,puts
    cp liOutside
    ld hl,lpLeftOnly
    jp z,puts
    ld a,(liLeft)
    cp liOutside
    ld hl,lpRightOnly
    jp z,puts
lpUnequal:
    ld hl,lpDne
    jp puts
lpOutcomes: .dw lpPositive,lpNegative,lpNone,lpOsc,lpUnknown
lpAt: .db "AT=",0
lpLim: .db "LIM=",0
lpLeft: .db "LEFT=",0
lpRight: .db "RIGHT=",0
lpDne: .db "DNE",0
lpUnknown: .db "UNSOLVED",0
lpNone: .db "NO DOMAIN",0
lpOsc: .db "OSCILLATES",0
lpPositive: .db "+INF",0
lpNegative: .db "-INF",0
lpLeftOnly: .db "LEFT ONLY",0
lpRightOnly: .db "RIGHT ONLY",0
#include "mono.inc"
#include "fractions.inc"
#include "xnames.inc"
#include "xtoken.inc"
#include "xprint.inc"

lpPi:
    ld l,(ix+1)
    ld h,(ix+2)
    ld e,(ix+3)
    ld d,(ix+4)
    cp liInversePi
    jr z,lpReciprocalPi
    call mkPiFraction
    jp tOutput
lpReciprocalPi:
    call mkRational
    push af
    call mkPi
    pop bc
    call mkOver
    jp tOutput
#include "construct.inc"
