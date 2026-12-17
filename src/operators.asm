; Parse the command once. The same shared tree feeds exact or symbolic
; sequence algorithms and subsequent calculations.
#include "shared.inc"
#include "eqstate.inc"
#include "opstate.inc"
#include "hdstate.inc"
#include "rpstate.inc"
#define INVERTER 1
xpExtended = base+68
wRhs = base+44
.org mathSlot
    jp opMain
    jp xpToken
    jp syntaxError
opMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld a,(special)
    cp eiBank
    jp z,eiStart
    call clearRows
    ld hl,0
    ld (firsterr),hl
    ld (attempt),hl
    ld hl,opParse
    call protect
    jp c,parseError
    ld (nextBank),a
    jp doneEngine
opParse:
    call tInit
    ld a,(opStart)
    ld e,a
    ld d,0
    ld hl,input
    add hl,de
    ld (readptr),hl
    ld a,$80
    ld (varFlags),a
    xor a
    ld (opCount),a
    ld (opFlags),a
    ld (xpExtended),a
    ld (sqReverse),a
    ld a,4
    ld (wRhs),a
opRead:
    ld a,(opCount)
    cp 4
    jp nc,syntaxError
    cp 2
    jr nz,opArg
    ld a,(opID)
    cp 2
    jr nc,opArg
    call peek
    ld de,opInf
    ld b,3
opInfTest:
    ld a,(de)
    cp (hl)
    jr nz,opArg
    inc hl
    inc de
    djnz opInfTest
    ld (readptr),hl
    ld a,opInfinity
    jr opStore
opArg:
    xor a
    call tExpr
opStore:
    ld b,a
    ld a,(opCount)
    or a
    jr nz,opLater
    ld a,(varFlags)
    and 3
    ld (opFlags),a
    xor a
opLater:
    ld e,a
    inc a
    ld (opCount),a
    ld d,0
    ld hl,opArgs
    add hl,de
    ld (hl),b
    call peek
    cp ')'
    jr z,opEnd
    cp ':'
    jp nz,syntaxError
    call advance
    jr opRead
opEnd:
    call advance
    or a
    jp nz,syntaxError
    ld a,(opF)
    ld (tRoot),a
    ld a,(tCount)
    ld (tMark),a
    ld hl,varFlags
    res 7,(hl)
    ld a,(opID)
    cp 18
    jp z,opIntTransfer
    cp opEq
    jr nc,opCompare
    cp opGB
    jr c,opCompare
    ld a,(opCount)
    jr z,opBasis
    cp 2
    jp c,syntaxError
opBasis:
    ld a,opBasisBank
    ret
opCompare:
    cp opRoots
    jr c,opStandard
    ld a,(opCount)
    jr z,opOne
    cp 3
    jr nz,opPair
    ld a,(input)
    cp 'S'
    jp nz,syntaxError
    ld a,(opH)
    cp 4
    jp nz,syntaxError
    ld a,2
    ld (opCount),a
opPair:
    cp 2
    jr nz,opOne
    ; Preserve both original domains even for F:F. Intern directly
    ; instead of simplifying this difference to an unconditional 0.
    ld a,(opF)
    ld b,a
    ld a,(opL)
    ld c,a
    ld a,'-'
    call tIntern
    ld (opF),a
    jr opRR
opOne:
    dec a
    jp nz,syntaxError
opRR:
    ; EQ later reuses this exact left - right tree when the operands
    ; are outside Q(X). Do not simplify away shared domain exclusions.
    ld a,(opF)
    ld (tRoot),a
    ld a,(tCount)
    ld (tMark),a
    ld a,rpParseBank
    ret
opStandard:
    cp hdDiffID
    jp nc,hdParse
    cp rpCmdPart
    jr c,opSequence
    ld a,(opCount)
    jr nz,opTwoFields
    dec a
    jr opSize
opTwoFields:
    sub 2
opSize:
    jp nz,syntaxError
    ld a,rpParseBank
    ret
opSequence:
    ld a,(opCount)
    cp 3
    jp nz,syntaxError
    ld a,(opF)
    ld (sqRaw),a
    ld a,(opFlags)
    ld (sqVars),a
    ld a,(opL)
    ld (sqLo),a
    call opPoint
    ld (sqIndex),hl
    ld (sqLKind),a
    ld a,(opH)
    ld (sqHi),a
    call opPoint
    ld (sqStop),hl
    ld (sqHKind),a
    ld hl,sqLKind
    or (hl)
    ld hl,sqVars
    or (hl)
    ld hl,sqType
    ld (hl),0
    jr nz,opSymbolic
    ; 0 = parameters, 1 = modest finite integer span, 2 = large.
    ld (hl),2
    ld hl,(sqStop)
    ld de,(sqIndex)
    or a
    sbc hl,de
    jp pe,opSymbolic
    call absolute
    ld de,512
    or a
    sbc hl,de
    jr nc,opSymbolic
    ld a,1
    ld (sqType),a
    ld hl,(sqStop)
    ld de,(sqIndex)
    or a
    sbc hl,de
    jp p,opForward
    inc hl
    ld a,h
    or l
    jr z,opDirect
    ld hl,(sqStop)
    inc hl
    ld (sqIndex),hl
    dec de
    ld (sqStop),de
    ld a,1
    ld (sqReverse),a
opForward:
    ld a,(opID)
    or a
    jr nz,opDirect
    ld hl,(sqStop)
    ld de,(sqIndex)
    or a
    sbc hl,de
    ld de,32
    or a
    sbc hl,de
    jr nc,opSymbolic
opDirect:
    ld a,sqBigBank
    ret
opSymbolic:
    ld a,(opID)
    or a
    ld a,sqSparseBank
    ret z
    ld a,sqOtherBank
    ret
opPoint:
    cp opInfinity
    jr nz,opFinite
    ld a,5
    ret
opFinite:
    push af
    call wEval
    jr c,opLetterPoint
    pop bc
    dec de
    ld a,d
    or e
    jp nz,syntaxError
    ret
opLetterPoint:
    pop af
    call tGet
    cp 'X'
    ld b,1
    jr z,opVar
    inc b
    cp 'Y'
    jr z,opVar
    inc b
    cp 'A'
    jr z,opVar
    inc b
opVar:
    ld a,b
    ret
opInf: .db "INF"
; The original univariate tree is already parsed. Entry 87 avoids
; recursive command routing and re-parsing against the retained INT(.
opIntTransfer:
    ld a,(opCount)
    dec a
    jr z,opIntOK
    dec a
    jp nz,syntaxError
    ld a,(opL)
    cp 4
    jp nz,syntaxError
opIntOK:
    ld a,(varFlags)
    or a
    jp nz,syntaxError
    ld a,(xpExtended)
    or a
    ld a,87
    ret z
    ld a,eiBank
    ret
#include "hdparse.inc"
#include "xnames.inc"
#include "xtoken.inc"
#include "eval.inc"
#include "equation.inc"
