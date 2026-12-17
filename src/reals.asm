; Full-size real evaluator. No ROM arithmetic, computer or stored
; function values are involved. Every result is computed on the Z80.
#include "shared.inc"
#include "realstate.inc"
#include "numstate.inc"
.org fullSlot
    jp nrMain
#include "fp.inc"
#include "fpreal.inc"
#include "fpext.inc"
#include "numexpr.inc"
nrMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld hl,endout
    ld (outptr),hl
    ld hl,0
    ld (attempt),hl
    ld ix,fpStack
    ld hl,nrCompute
    call protect
    jr c,nrFailure
    ld a,(nrTask)
    or a
    jr nz,nrFinish
    ld a,(nrKink)
    or a
    jr nz,nrFinish
    ld a,(nrDerivative)
    cp 255
    jr z,nrFinish
    ld hl,nrTangent
    call protect
    jr nrFinish
nrFailure:
    ld de,errDiv
    or a
    sbc hl,de
    add hl,de
    ld a,nrUndefined
    jr z,nrFailSet
    ld de,errRange
    or a
    sbc hl,de
    ld a,nrTooLarge
    jr z,nrFailSet
    ld a,nrNoForm
nrFailSet:
    ld (nrStatus),a
nrFinish:
    ld a,nrViewBank
    ld (nextBank),a
    jp doneEngine
nrCompute:
    ld a,1
    ld (nrBound),a
    ld a,(nrAt)
    call nrPosition
    ld de,nrX
    call fpStore
    ld a,(nrTask)
    or a
    jr z,nrSingle
    ld a,(nrHi)
    call nrPosition
    ld de,nrR
    call fpStore
    xor a
    ld (nrBound),a
    ld a,(nrTask)
    cp 1
    jp z,nrSolve
    jp iqMain
nrSingle:
    ld a,1
    ld (nrHaveX),a
    xor a
    ld (nrBound),a
    ld (nrKink),a
    call nrFunction
    ld de,nrY
    jp fpStore
nrPosition:
    call nrValue
    ld hl,(point)
    ld a,h
    or l
    ret z
    call fpPush
    ld hl,(point)
    call fpInt
    call fpPop
    jp fpAdd
nrFunction:
    ld a,(nrFun)
    jp nrValue
nrTangent:
    ld a,(nrDerivative)
    call nrValue
    ld de,nrD
    call fpStore
    ld a,1
    ld (nrSlope),a
    ld hl,nrX
    call fpLoadB
    call fpMul
    ld hl,nrY
    call fpLoadB
    call fpSwap
    call fpSub
    ld de,nrC
    call fpStore
    ld a,1
    ld (nrLine),a
    ret
#include "numsolve.inc"
#include "numquad.inc"
