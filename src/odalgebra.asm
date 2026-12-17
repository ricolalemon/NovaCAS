; Exact finite exponential-polynomial algebra. Term layout
; degree, real exponent, frequency, real and imaginary coefficient.
; The last four are signed fractions. Products use convolution and
; collect equal powers/frequencies, never point fitting.
#include "shared.inc"
#include "odstate.inc"
.org fullSlot
oeArena = sFence-2040
oeTop = lcd+320
oeLeft = lcd+322
oeMid = lcd+324
oeEnd = lcd+326
oeI = lcd+328
oeJ = lcd+330
oeStart = lcd+332
oeBudget = lcd+334
oeNew = lcd+336
oeFreq = oeNew+1
oeCoef = oeNew+9
oeTrig = oeNew+17
oeMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld a,(special)
    cp oiExpandBank
    jr z,oeIntegral
    xor a
    ld (oiCaller),a
    call clearRows
    jr oePrepare
oeIntegral:
    ld hl,oeDerivative
    ld de,odA
    ld bc,12
    ldir
    xor a
    ld (odIV),a
oePrepare:
    ld hl,oeExpand
    call protect
    jr nc,oeNext
    ld a,(oiCaller)
    or a
    ld a,oiRestoreBank
    jr nz,oeRequest
    ; Keep diagnostics on the ODE result page, never a generic scan.
    ld a,16
    ld (special),a
    call puts
    call newline
    jp doneEngine
oeNext:
    ld a,odSolveBank
oeRequest:
    ld (nextBank),a
    jp doneEngine
oeDerivative: .dw 0,1,1,1,0,1
oeExpand:
    ld hl,oeArena
    ld (oeTop),hl
    ld hl,1200
    ld (oeBudget),hl
    ld a,(tRoot)
    call oeNode
    ; For a real source, negative frequencies are exactly the
    ; conjugates of the positive ones. Carry only one of the pair.
    xor a
    ld (odN),a
    ld hl,oeArena
    ; Transfer into the unwritten LCD rows. Never touch Y, X, D or I=.
    ld de,(outptr)
oeFilter:
    ld bc,(oeTop)
    or a
    sbc hl,bc
    ret z
    add hl,bc
    push hl
    ld bc,6
    add hl,bc
    bit 7,(hl)
    pop hl
    ld bc,odTerm
    jr nz,oeDiscard
    ld a,(odN)
    cp odCap
    jp nc,oeLimit
    inc a
    ld (odN),a
    push hl
    ld hl,-(endout-odTerm+1)
    add hl,de
    pop hl
    jp c,oeLimit
    ldir
    jr oeFilter
oeDiscard:
    add hl,bc
    jr oeFilter
oeNode:
    ld hl,-(lcd+492)
    add hl,sp
    jp nc,tooDeep
    ld hl,(oeTop)
    push hl
    call tGet
    jr z,oeNumeric
    cp 'X'
    jr z,oeVariable
    push af
    push bc
    ld a,b
    call oeNode
    pop bc
    pop af
    cp '^'
    jr z,oePower
    cp '+'
    jr z,oeChildren
    cp '-'
    jr z,oeChildren
    cp '*'
    jr z,oeChildren
    cp '/'
    jr z,oeChildren
    pop hl
    cp 7
    jp z,oeInvert
    jp oeFunction
oeChildren:
    push af
    ld hl,(oeTop)
    push hl
    ld a,c
    call oeNode
    pop de
    pop af
    pop hl
    jp oeJoin
oeNumeric:
    pop hl
    ld a,b
    or c
    ret z
    push bc
    call oeUnit
    pop bc
    ld (oeCoef),bc
    jp oeEmit
oeVariable:
    pop hl
    call oeUnit
    ld a,1
    ld (oeNew),a
    jp oeEmit
oePower:
    ld a,c
    call tGet
    jp nz,syntaxError
    ld a,b
    or a
    jp nz,syntaxError
    ld a,c
    cp odDegree+1
    jp nc,oeLimit
    pop hl
    or a
    jr nz,oePowerLoop
    ; Never hide a zero base under a zero power.
    call oeInvert
    call oeUnit
    ld hl,(oeLeft)
    ld (oeTop),hl
    jp oeEmit
oePowerLoop:
    cp 2
    ret c
    srl a
    jr c,oePowOdd
    push hl
    call oePowerLoop
    pop hl
    jr oeSquare
oePowOdd:
    push hl
    push af
    call oeDuplicate
    pop af
    push hl
    call oePowerLoop
    pop hl
    push hl
    call oeSquare
    pop de
    pop hl
    jr oeJoinPower
oeSquare:
    push hl
    call oeDuplicate
    ex de,hl
    pop hl
oeJoinPower:
    ld a,'*'
    jr oeJoin
; Duplicate the current suffix, reserving the whole span first.
oeDuplicate:
    ld de,(oeTop)
    ex de,hl
    or a
    sbc hl,de
    ld b,h
    ld c,l
    ld hl,(oeTop)
    push hl
    add hl,bc
    ld (oeTop),hl
    ld de,-(sFence+1)
    add hl,de
    jp c,oeLimit
    pop de
    ld h,d
    ld l,e
    ld a,b
    or c
    ret z
    or a
    sbc hl,bc
    push de
    ldir
    pop hl
    ret
oeJoin:
    ld (oeLeft),hl
    ld (oeMid),de
    cp '/'
    jr nz,oeJoinTwo
    push hl
    ex de,hl
    call oeInvert
    pop hl
    ld (oeLeft),hl
    ld a,'*'
oeJoinTwo:
    ld hl,(oeTop)
    ld (oeEnd),hl
    ld (oeStart),hl
    cp '*'
    jp z,oeMultiply
    push af
    ld hl,(oeLeft)
    ld de,(oeMid)
    xor a
    call oeAddList
    pop af
    ld hl,(oeMid)
    ld de,(oeEnd)
    call oeAddList
    jp oeMove
oeAddList:
    push af
    or a
    sbc hl,de
    add hl,de
    jr z,oeListDone
    push de
    ld de,oeNew
    ld bc,odTerm
    ldir
    pop de
    pop af
    push hl
    push de
    push af
    cp '-'
    ld hl,oeCoef
    call z,odNegate
    call oeAppend
    pop af
    pop de
    pop hl
    jr oeAddList
oeListDone:
    pop af
    ret
oeMultiply:
    ld hl,(oeLeft)
oeOuter:
    ld de,(oeMid)
    or a
    sbc hl,de
    jp z,oeMove
    add hl,de
    ld (oeI),hl
    ex de,hl
oeInner:
    ld de,(oeEnd)
    or a
    sbc hl,de
    jr z,oeAdvance
    add hl,de
    ld (oeJ),hl
    ld hl,(oeBudget)
    dec hl
    ld (oeBudget),hl
    ld a,h
    or l
    jp z,oeLimit
    ld hl,(oeI)
    ld a,(hl)
    ld hl,(oeJ)
    add a,(hl)
    cp odDegree+1
    jp nc,oeLimit
    ld (oeNew),a
    ld hl,(oeI)
    inc hl
    call odLoadL
    ld hl,(oeJ)
    inc hl
    call odLoadR
    call odSum
    ld de,oeFreq
    call odSave
    ld hl,(oeI)
    ld de,9
    add hl,de
    call odLoadL
    ld hl,(oeJ)
    ld de,9
    add hl,de
    call odLoadR
    call odProduct
    ld de,oeCoef
    call odSave
    call oeAppend
    ld hl,(oeJ)
    ld de,odTerm
    add hl,de
    jr oeInner
oeAdvance:
    ld hl,(oeI)
    ld de,odTerm
    add hl,de
    jp oeOuter
oeMove:
    ld hl,(oeTop)
    ld de,(oeEnd)
    or a
    sbc hl,de
    ld b,h
    ld c,l
    ld a,b
    or c
    ex de,hl
    ld de,(oeLeft)
    jr z,oeSet
    ldir
oeSet:
    ld (oeTop),de
    ret
oeAppend:
    ld hl,oeCoef
    call odZero
    ret z
    ld hl,(oeStart)
oeLook:
    ld de,(oeTop)
    or a
    sbc hl,de
    jr z,oeEmit
    add hl,de
    push hl
    ld de,oeNew
    ld b,9
oeSame:
    ld a,(de)
    cp (hl)
    jr nz,oeDifferent
    inc de
    inc hl
    djnz oeSame
    call odLoadL
    ld hl,oeCoef
    call odLoadR
    call odSum
    pop de
    ld hl,odZ
    call odZero
    jr z,oeErase
    ld hl,9
    add hl,de
    ex de,hl
    jp odSave
oeErase:
    ld hl,(oeTop)
    ld bc,-odTerm
    add hl,bc
    ld (oeTop),hl
    ld bc,odTerm
    ldir
    ret
oeDifferent:
    pop hl
    ld de,odTerm
    add hl,de
    jr oeLook
oeEmit:
    ld hl,(oeTop)
    ld de,-(sFence-odTerm+1)
    add hl,de
    jr c,oeLimit
    ld de,(oeTop)
    ld hl,oeNew
    ld bc,odTerm
    ldir
    ld (oeTop),de
    ret
oeUnit:
    xor a
    ld (oeNew),a
    ld hl,odBlank
    ld de,oeFreq
    ld bc,16
    ldir
    ret
oeLimit:
    ld hl,oeLimitText
    jp problem
oeLimitText: .db "ODE LIMIT",0

; A divisor must be a single non-vanishing real c exp(a X).
oeInvert:
    ld (oeLeft),hl
    call oeSingle
    ld a,(oeNew)
    or a
    jp nz,syntaxError
    ld hl,(oeCoef)
    ld de,(oeCoef+2)
    ex de,hl
    call fNormalize
    ld (oeCoef),hl
    ld (oeCoef+2),de
    ld hl,oeFreq
    call odOpposite
    jp oeEmit
oeSingle:
    ld de,(oeTop)
    or a
    sbc hl,de
    jp z,badDiv
    ld bc,odTerm
    add hl,bc
    ld a,h
    or l
    jp nz,syntaxError
    ld hl,-odTerm
    add hl,de
    ld (oeTop),hl
    ld de,oeNew
    ld bc,odTerm
    ldir
    ld hl,(oeFreq+4)
    ld de,(oeCoef+4)
    ld a,h
    or l
    or d
    or e
    jp nz,syntaxError
    ret
oeFunction:
    ld (oeTrig),a
    cp 1
    jr z,oeArg
    cp 2
    jr z,oeArg
    cp 5
    jr z,oeArg
    cp $82
    jr z,oeArg
    cp $83
    jp nz,syntaxError
oeArg:
    ld de,(oeTop)
    or a
    sbc hl,de
    add hl,de
    jr nz,oeLinear
    ld a,(oeTrig)
    cp 1
    ret z
    cp $82
    ret z
    call oeUnit
    jp oeEmit
oeLinear:
    call oeSingle
    ld a,(oeNew)
    dec a
    jp nz,syntaxError
    ld hl,(oeFreq)
    ld a,h
    or l
    jp nz,syntaxError
    ld hl,oeCoef
    ld de,odTmp
    call odFour
    call oeUnit
    ld a,(oeTrig)
    cp 5
    ld hl,odTmp
    ld de,oeFreq
    jr nc,oeSetArg
    ld de,oeFreq+4
oeSetArg:
    call odFour
    ld a,(oeTrig)
    cp 5
    jp z,oeEmit
    cp 1
    jr nz,oeReal
    ld hl,odBlank
    ld de,oeCoef
    call odEight
    ld hl,-1
    ld (oeCoef+4),hl
    ld hl,2
    ld (oeCoef+6),hl
    jr oeSecond
oeReal:
    ld hl,2
    ld (oeCoef+2),hl
oeSecond:
    call oeEmit
    ld hl,oeFreq
    call odNegate
    ld a,(oeTrig)
    cp $82
    jr z,oeOdd
    cp 1
    jp nz,oeEmit
oeOdd:
    ld hl,oeCoef
    call odNegate
    jp oeEmit
#include "odcx.inc"
