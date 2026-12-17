; Shared univariate rational reader for GCD, LCM, division,
; partial fractions and discrete antiderivatives.
#include "shared.inc"
#include "eqstate.inc"
#include "opstate.inc"
#include "cxstate.inc"
#include "rpstate.inc"
rrWork = qFence-3072
.org fullSlot
    jp rrMain
rrMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld hl,endout
    ld (outptr),hl
    ld hl,0
    ld (attempt),hl
    ld (firsterr),hl
    ld hl,rrCompute
    call protect
    jp nc,doneEngine
    ld de,errSyntax
    or a
    sbc hl,de
    add hl,de
    jr nz,rrDiagnostic
    ld a,(opID)
    cp opEq
    jr z,rrEquation
    ld hl,rrUnsupported
rrDiagnostic:
    push hl
    call clearRows
    pop hl
    call puts
    call newline
    jp doneEngine
rrUnsupported: .db "UNSOLVED",0
; Only on a nonrational node. Range, division, cancellation and
; isolation errors are final. rrRead uses LCD+300 onward and Q[X]
; buffers, leaving all 96 parsed nodes and the arguments intact.
; The classic solver also supplies the derivative and antiderivative
; of the residual. Extended functions take their own rendering path.
rrEquation:
    call clearRows
    xor a
    ld (eiStatus),a
    ld a,(base+68)              ; xpExtended
    or a
    ld a,eiBank
    jr nz,rrSend
    ld a,(varFlags)
    or a
    ld a,10
    jr nz,rrSend
    ld a,87                     ; parsed tree, skip a second Q(X) try
rrSend:
    ld (nextBank),a
    jp doneEngine
rrCompute:
    ld ix,rrWork
    ld a,(opF)
    call rrRead
    ld a,(opID)
    cp opRoots
    jp z,rrRoots
    jr nc,rrSign
    cp rpCmdGcd
    jr nc,rrEuclidean
    ld a,rpApartBank
    jr rrPairOutput
rrSign:
    ld a,opSignChart
rrPairOutput:
    push ix
    pop hl
    ld de,rpN
    ld bc,128
    ldir
    ld (nextBank),a
    ret
rrEuclidean:
    call rrFlatten
    push ix
    pop hl
    ld de,rpN
    call rpMove
    ld a,(opL)
    call rrRead
    call rrFlatten
    push ix
    pop hl
    ld de,rpD
    call rpMove
    ld hl,rpN
    ld de,rpD
    ld a,(opID)
    cp rpCmdDiv
    jp z,rrDiv
    call rpDegree
    inc a
    cp 2
    jr nc,rrPolynomial
    ld hl,rpD
    call rpDegree
    inc a
    cp 2
    jp c,rrConstants
rrPolynomial:
    ld hl,rpN
    ld de,rpD
    call rpGCD
    ld a,(opID)
    cp rpCmdGcd
    ld hl,rpG
    jr z,rrDone
    ld hl,rpG
    call rpDegree
    ld hl,rpG
    jp m,rrDone
    ld hl,rpN
    ld de,rpG
    call rpDivide
    ld hl,rpQ
    ld de,rpD
    ld bc,rpG
    call rpMultiply
    ld hl,rpG
    call rpMonic
    ld hl,rpG
rrDone:
    ld de,rrWork
    call rpMove
    call clearRows
    ld a,'Y'
    call tag
    ld hl,rrWork
    call rpWrite
    jp newline
rrDiv:
    call rpDivide
    ld hl,rpQ
    ld de,rrWork
    ld bc,128
    ldir
    call clearRows
    ld a,'Q'
    call tag
    ld hl,rrWork
    call rpWrite
    call newline
    ld a,'R'
    call tag
    ld hl,rrWork+64
    call rpWrite
    jp newline
#define SIGN_CONTEXT 1
#include "rpread.inc"
#include "rpbase.inc"
#define NORMALIZE_GCD 1
#include "rpops.inc"
#include "rpwrite.inc"
#include "fractions.inc"

; For two constants use their nonnegative arithmetic gcd or lcm.
; For a polynomial indeterminate, return a monic generator over Q.
rrConstants:
    ld hl,(rpN)
    ld de,(rpD)
    call rrAbsPair
    ld a,(opID)
    cp rpCmdGcd
    jr nz,rrLCM
    call gcd
    push hl
    ld hl,(rpN+2)
    ld de,(rpD+2)
    call rrLcmPair
    jr rrRatio
rrLCM:
    call rrLcmPair
    push hl
    ld hl,(rpN+2)
    ld de,(rpD+2)
    call gcd
rrRatio:
    ex de,hl
    pop hl
    ld bc,rpN
    call rpPut
    ld hl,rpN
    jp rrDone
rrAbsPair:
    call absolute
    ex de,hl
    jp absolute
rrLcmPair:
    ld a,h
    or l
    ret z
    ld a,d
    or e
    jr nz,rrBoth
    ex de,hl
    ret
rrBoth:
    push de
    push hl
    call gcd
    ex de,hl
    pop hl
    call divide
    pop de
    jp mul16

rrRoots:
    call rrFlatten
    push ix
    pop hl
    ld de,rpN
    call rpMove
    ld hl,rpN
    call rpDegree
    ld (cxExpected),a
    jp m,rrAll
    or a
    jr z,rrNone
    ld hl,rpN
    call rpMonic
    call cxPrepare
    ld a,1
    ld (cxTask),a
    call cxDecompose
    ld a,cxNumerical
    ld (nextBank),a
    ret
rrAll:
    ld hl,rrEvery
    jr rrConstPrint
rrNone:
    ld hl,rrEmpty
rrConstPrint:
    push hl
    call clearRows
    pop hl
    call puts
    jp newline
rrEvery: .db "Z=ALL COMPLEX",0
rrEmpty: .db "Z=NONE",0
#include "cxfactors.inc"
