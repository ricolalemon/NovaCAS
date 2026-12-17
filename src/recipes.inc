pSlots = lcd+288
pA = pSlots
pB = pSlots+1
pD = pSlots+3
pE = pSlots+4
pF = pSlots+5
pG = pSlots+6
pH = pSlots+7
pOp = pSlots+26
wRhs = pSlots+27
pAffine:
    ld a,(pA)
    call pSlope
    ld (pD),a
    ld a,(pB)
    call pSlope
    ld (pE),a
    ld hl,pRate
    call pRun
    ld (pF),a
    ld hl,pLinear
    call pRun
    ld (pG),a
    xor a
    ld (wRhs),a
    ld hl,pOffset
    call pRun
    ld (pH),a
    or a
    jr nz,pKeepZ
    ld a,(pA)
    ld (pG),a
pKeepZ:
    ld a,4
    ld (wRhs),a
    ret
pSlope:
    call tDiff
    call pNumber
    or a
    jp z,tNo
    ret
pRate: .db "DE/~",0
pLinear: .db "FB*",0
pOffset: .db "AG-~",0
pNumber:
    push af
    call wEval
    jp c,tNo
    pop af
    jp wFold
#include "eval.inc"

#include "postfix.inc"
