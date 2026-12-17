; Exact Krylov decomposition over the rationals. C = Q^-1 A Q.
; Each chain gives a companion block. A block is accepted only if
; an explicit invariant complement has also been constructed.
#include "shared.inc"
#include "matrix.inc"
#include "rpstate.inc"
#include "evstate.inc"
#include "cxstate.inc"
.org fullSlot
    ld (oldsp),sp
    ld sp,stacktop
    ld hl,endout
    ld (outptr),hl
    ld a,(jSize)
    ld (evDim),a
    ld hl,evC
    call rpClear
    ld hl,evQ
    call rpClear
    ld de,zRaw
    xor a
evRowIn:
    ld (evI),a
    push de
    ld c,a
    call evQAt
    ld (hl),1
    ld c,0
    ld a,(evI)
    call evCAt
    pop de
    ex de,hl
    ld a,(evDim)
    add a,a
    add a,a
    ld c,a
    ld b,0
    ldir
    ex de,hl
    ld a,(evI)
    call evNext
    jr c,evRowIn
    xor a
evBlock:
    ld (evFirst),a
    ld (evSeed),a
    ld hl,evC
    ld de,result
    ld bc,128
    ldir
evTrial:
    ld hl,evC
    ld de,result
    ex de,hl
    ld bc,128
    ldir
    ld hl,evAttempt
    call protect
    jr nc,evAccept
    ld a,(evSeed)
    inc a
    ld (evSeed),a
    ld hl,evDim
    sub (hl)
    jr c,evTrial
    cp 24
    jr c,evTrial
    call clearRows
    ld hl,evNone
    call puts
    call newline
    ld a,evViewBank
    ld (special),a
    jp doneEngine
evNone: .db "SPECTRUM RANGE LIMIT",0
evAccept:
    ld a,(evFirst)
    ld hl,evEnds
    ld e,a
    ld d,0
    add hl,de
    ld a,(evLast)
    ld (hl),a
    call evNext
    jr c,evBlock
    jp evFactors

evAttempt:
    ld a,(evFirst)
    ld (evP),a
    ld (evLast),a
    ld a,(evSeed)
    ld hl,evDim
    cp (hl)
    jr nc,evCombined
    ld (evR),a
    call evSwap
    jp evChain
evCombined:
    ; If the coordinate axes miss a cyclic vector, try points
    ; (1,t,...,t^(r-1)) for t=1,-1,...,6,-6 in the active subspace.
    sub (hl)
    cp 12
    jr nc,evMoment
    ; Low-height candidates reduce the intermediate rational sizes
    ; before the general moment curve, notably for rank-deficient A.
    ld (evMode),a
    xor a
    ld (evTemp),a
    ld (evTemp+1),a
    jr evMakeW
evMoment:
    sub 12
    ld c,a
    srl a
    inc a
    ld l,a
    ld h,0
    bit 0,c
    call nz,negative
    ld (evTemp),hl
evMakeW:
    ld hl,evW
    ld b,4
evClearW:
    ld (hl),0
    inc hl
    ld (hl),0
    inc hl
    ld (hl),1
    inc hl
    ld (hl),0
    inc hl
    djnz evClearW
    ld hl,1
    ld a,(evFirst)
evSeedValue:
    ld (evI),a
    push hl
    call evWAt
    pop de
    ld (hl),e
    inc hl
    ld (hl),d
    ld a,(evI)
    call evNext
    jr nc,evApplySeed
    push af
    ld hl,(evTemp)
    ld a,h
    or l
    jr z,evSmallSeed
    call mul16
    jr evHaveW
evSmallSeed:
    pop af
    push af
    ld hl,evFirst
    sub (hl)
    dec a
    ld e,a
    ld a,(evMode)
    ld d,a
    add a,a
    add a,d
    add a,e
    ld e,a
    ld d,0
    ld hl,evPatterns
    add hl,de
    ld a,(hl)
    ld l,a
    add a,a
    sbc a,a
    ld h,a
evHaveW:
    pop af
    jr evSeedValue
evPatterns:
    .db 1,0,0,-1,0,0,0,1,0,0,-1,0,0,0,1,0,0,-1
    .db 1,1,0,1,-1,0,-1,1,0,1,0,1,0,1,-1,-1,-1,1
evApplySeed:
    call evReplace

evChain:
    ld a,(evLast)
    call evNext
    ret nc
    ld (evP),a
evPivot:
    ld (evR),a
    ld hl,evLast
    ld c,(hl)
    call evCAt
    call rpPair
    ld a,h
    or l
    jr nz,evLink
    ld a,(evR)
    call evNext
    jr c,evPivot
    jp evSplit
evLink:
    call evSwap
    xor a
evReadW:
    ld (evI),a
    ld hl,evLast
    ld c,(hl)
    call evCAt
    push hl
    ld a,(evI)
    call evWAt
    ex de,hl
    pop hl
    ld bc,4
    ldir
    ld a,(evI)
    call evNext
    jr c,evReadW
    call evReplace
    ld hl,evLast
    inc (hl)
    jp evChain

; Permute coordinates of C on both sides, and columns of Q on the right.
evSwap:
    ld a,(evP)
    ld hl,evR
    cp (hl)
    ret z
    ld c,0
    call evCAt
    push hl
    ld a,(evR)
    call evCAt
    pop de
    ld b,16
    call evExchange
    xor a
evColSwap:
    ld (evI),a
    ld hl,evP
    ld c,(hl)
    call evCAt
    push hl
    ld a,(evI)
    ld hl,evR
    ld c,(hl)
    call evCAt
    pop de
    ld b,4
    call evExchange
    ld a,(evI)
    inc a
    cp 8
    jr c,evColSwap
    ret
evExchange:
    ld c,(hl)
    ld a,(de)
    ld (hl),a
    ld a,c
    ld (de),a
    inc hl
    inc de
    djnz evExchange
    ret

; P is identity except column p = w, w[p] != 0. Right multiplication
; changes just one column. Left multiplication by its inverse is one
; row scaling followed by elimination, preserving exact rational pairs.
evReplace:
    xor a
evRight:
    ld (evI),a
    call evZeroSum
    xor a
evDot:
    ld (evJ),a
    call evWAt
    call rpPair
    call fKeep
    call evIJ
    call evAccumulate
    ld a,(evJ)
    call evNext
    jr c,evDot
    ld a,(evI)
    ld hl,evNew
    call rpAddr
    call evStoreSum
    ld a,(evI)
    inc a
    cp 8
    jr c,evRight
    xor a
evSetRight:
    ld (evI),a
    ld hl,evP
    ld c,(hl)
    call evCAt
    push hl
    ld a,(evI)
    ld hl,evNew
    call rpAddr
    pop de
    ld bc,4
    ldir
    ld a,(evI)
    inc a
    cp 8
    jr c,evSetRight
    ld a,(evP)
    call evWAt
    call rpPair
    bit 7,h
    jr z,evPositive
    call negative
    ex de,hl
    call negative
    ex de,hl
evPositive:
    ex de,hl
    call evSetCoeff
    xor a
evDivide:
    ld (evJ),a
    call evLoadCoeff
    call evPJ
    push hl
    call rpPair
    call fTimes
    pop bc
    call rpPut
    ld a,(evJ)
    call evNext
    jr c,evDivide
    xor a
evElimRow:
    ld (evI),a
    ld hl,evP
    cp (hl)
    jr z,evSkipRow
    call evWAt
    call rpPair
    ld a,h
    or l
    jr z,evSkipRow
    call negative
    call evSetCoeff
    xor a
evElimCell:
    ld (evJ),a
    call evLoadCoeff
    call evPJ
    call rpPair
    call fTimes
    call fKeep
    call evIJ
    push hl
    call rpPair
    call fPlus
    pop bc
    call rpPut
    ld a,(evJ)
    call evNext
    jr c,evElimCell
evSkipRow:
    ld a,(evI)
    call evNext
    jr c,evElimRow
    ret

; C=[B E;0 F] with companion B. Seek U with B U + E = U F.
; Set the last row of U to zero. The subdiagonal ones in B give
; U[i-1,:] = U[i,:] F - E[i,:]. Check the top row independently.
evSplit:
    ld hl,evU
    call rpClear
    ld a,(evLast)
evBackRow:
    ld (evI),a
    ld a,(evLast)
    inc a
evBackCol:
    ld (evJ),a
    call evIJ
    call rpPair
    call negative
    call evSaveSum
    ld a,(evLast)
    inc a
evBackDot:
    ld (evM),a
    ld c,a
    ld a,(evI)
    call evUAt
    call rpPair
    call fKeep
    ld a,(evM)
    call evAtJ
    call evAccumulate
    ld a,(evM)
    call evNext
    jr c,evBackDot
    ld a,(evI)
    ld hl,evFirst
    cp (hl)
    jr z,evVerify
    dec a
    ld hl,evJ
    ld c,(hl)
    call evUAt
    call evStoreSum
    jr evAnother
evVerify:
    ld hl,(evSum)
    ld a,h
    or l
    jp nz,syntaxError
evAnother:
    ld a,(evJ)
    call evNext
    jr c,evBackCol
    ld a,(evI)
    ld hl,evFirst
    cp (hl)
    jr z,evComplement
    dec a
    jr evBackRow
evComplement:
    xor a
evAdjustRow:
    ld (evI),a
    ld a,(evLast)
    inc a
evAdjustCol:
    ld (evJ),a
    ld a,(evLast)
    ld hl,evI
    cp (hl)
    jr c,evKeepF
    call evIJ
    ld (hl),0
    inc hl
    ld (hl),0
    inc hl
    ld (hl),1
    inc hl
    ld (hl),0
evKeepF:
    call evQIJ
    call rpPair
    call evSaveSum
    ld a,(evFirst)
evAdjustDot:
    ld (evM),a
    ld c,a
    ld a,(evI)
    call evQAt
    call rpPair
    call fKeep
    ld hl,evJ
    ld c,(hl)
    ld a,(evM)
    call evUAt
    call evAccumulate
    ld a,(evM)
    ld hl,evLast
    cp (hl)
    jr z,evDoneDot
    inc a
    jr evAdjustDot
evDoneDot:
    call evQIJ
    call evStoreSum
    ld a,(evJ)
    call evNext
    jr c,evAdjustCol
    ld a,(evI)
    call evNext
    jr c,evAdjustRow
    ret
evAccumulate:
    call rpPair
    call fTimes
    call fKeep
    ld hl,(evSum)
    ld de,(evSum+2)
    call fPlus
evSaveSum:
    ld (evSum),hl
    ld (evSum+2),de
    ret
evStoreSum:
    ld b,h
    ld c,l
    ld hl,(evSum)
    ld de,(evSum+2)
    jp rpPut
evZeroSum:
    ld hl,0
    ld de,1
    jr evSaveSum
evSetCoeff:
    ld (evCoeff),hl
    ld (evCoeff+2),de
    ret
evLoadCoeff:
    ld hl,(evCoeff)
    ld de,(evCoeff+2)
    jp fKeep
evWAt:
    ld hl,evW
    jp rpAddr
evNext:
    inc a
    ld hl,evDim
    cp (hl)
    ret
evPJ:
    ld a,(evP)
    jr evAtJ
evQIJ:
    ld a,(evI)
    add a,4
    jr evAtJ
evIJ:
    ld a,(evI)
evAtJ:
    ld hl,evJ
    ld c,(hl)
    jr evCAt
evUAt:
    add a,4
evQAt:
    add a,4
evCAt:
    add a,a
    add a,a
    add a,c
    ld hl,evC
    jp rpAddr
#include "fractions.inc"
#include "rpbase.inc"

#define NORMALIZE_GCD 1
#include "rpops.inc"
#include "cxfactors.inc"
#include "evfactor.inc"
