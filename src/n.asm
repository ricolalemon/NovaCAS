; Exact elimination for pairs of quadratic curves. Use X^3 as a
; temporary slot for Y. Total degree is checked before multiplication.
#include "shared.inc"
.org mathSlot
nFirst = lcd+260
nSecond = nFirst+18
nList = lcd+308
nA = lcd+320
nB = nA+18
nC = nB+18
nD = nC+18
nE = nD+18
nF = nE+18
nP = nF+18
nQ = nP+18
nR = nQ+18
nV = nR+18
nW = nV+18
nBoth = nW+18
nBranch = nBoth+1
    ld (oldsp),sp
    ld sp,stacktop
    ld hl,lcd
    ld de,result
    ld bc,288
    ldir
    ld hl,endout
    ld (outptr),hl
    ld hl,nSolve
    call protect
    jp nc,doneEngine
    push hl
    call clearRows
    pop hl
    call puts
    call newline
    jp doneEngine
nBad:
    ld hl,nMsg
    jp problem
nMsg: .db "USE TWO CONICS IN X,Y",0
nFamily:
    ld hl,nInfinite
    jp problem
nInfinite: .db "DEGENERATE SYSTEM",0
nRead:
    call tPtr
    ld de,result-lcd
    add hl,de
    ld a,(hl)
    inc hl
    ld b,(hl)
    inc hl
    ld c,(hl)
    or a
    ret
nNode:
    call tSafe
    call nRead
    jp z,nLeaf
    cp 'X'
    jp z,nLeaf
    cp 'Y'
    jp z,nLeaf
    cp '^'
    jr z,nSquare
    cp 9
    jp c,nBad
    cp 'A'
    jp nc,nBad
    push af
    push bc
    ld a,b
    call nNode
    call pushPoly
    pop bc
    ld a,c
    call nNode
    pop af
    cp '*'
    jr z,nProduct
    cp '/'
    jr z,nDivide
    cp '-'
    call z,negPoly
    jp addPoly
nDivide:
    call degree
    or a
    jp nz,nBad
    call invertConstant
    jp multiply
nSquare:
    push bc
    ld a,c
    call nRead
    jp nz,nBad
    inc b
    dec b
    jp nz,nBad
    ld a,c
    cp 2
    jp nz,nBad
    pop bc
    ld a,b
    call nNode
    push ix
    call pushPoly
    pop hl
    push ix
    pop de
    call nCopy
nProduct:
    call nWeight
    push af
    call popPoly
    call nWeight
    pop de
    add a,d
    cp 3
    jp nc,nBad
    call pushPoly
    jp multiply
nWeight:
    ld a,(ix+4)
    or (ix+5)
    or (ix+8)
    or (ix+9)
    or (ix+12)
    or (ix+13)
    jr nz,nWeight2
    ld a,(ix+2)
    or (ix+3)
    or (ix+6)
    or (ix+7)
    ret z
    ld a,1
    ret
nWeight2:
    ld a,2
    ret
nLeaf:
    or a
    push af
    push bc
    call initPoly
    pop bc
    pop af
    jr nz,nVar
    ld (ix+0),c
    ld (ix+1),b
    ret
nVar:
    cp 'X'
    jr nz,nY
    ld (ix+2),1
    ret
nY:
    ld (ix+6),1
    ret
nTake:
    ld ix,poly
    call nNode
    ld hl,1
    ld (poly+16),hl
    ld hl,poly
    ret
nCopy:
    ld bc,18
    ldir
    ret
nLoad:
    ld ix,poly
    ld de,poly
    jr nCopy
nSave:
    ld hl,poly
    jr nCopy
nNext:
    ld ix,poly+18
    ld de,poly+18
    jr nCopy
nTimes:
    call nNext
    jp multiply
nAdd:
    call nNext
    jp addPoly
nSub:
    call nNext
    call negPoly
    jp addPoly
; Split into aY^2+b(X)Y+c(X)
nSplit:
    push hl
    push ix
    call initPoly
    ld de,18
    add ix,de
    call initPoly
    ld de,18
    add ix,de
    call initPoly
    pop ix
    pop hl
    push ix
    pop de
    push hl
    push de
    ld bc,36
    ex de,hl
    add hl,bc
    ex de,hl
    ld bc,6
    ldir
    pop de
    push de
    push hl
    ex de,hl
    ld bc,18
    add hl,bc
    ex de,hl
    ld bc,4
    ldir
    pop hl
    pop de
    pop hl
    ld bc,12
    add hl,bc
    ldi
    ldi
    ret
nSolve:
    ld a,(nList)
    call nTake
    ld de,nFirst
    call nCopy
    ld a,(nList+1)
    call nTake
    ld de,nSecond
    call nCopy
    call clearRows
    xor a
    ld (nBoth),a
    ld (nBranch),a
    ; Put the equation with a Y^2 coefficient first, or the
    ; easiest linear coefficient if both are linear in Y.
    ld hl,(nFirst+12)
    ld a,h
    or l
    jr nz,nKeep
    ld hl,(nSecond+12)
    ld a,h
    or l
    jr nz,nSwap
    ld hl,(nFirst+8)
    ld a,h
    or l
    jr nz,nPreferOther
    ld hl,(nFirst+6)
    ld a,h
    or l
    jr nz,nKeep
    jr nSwap
nPreferOther:
    ld hl,(nSecond+8)
    ld a,h
    or l
    jr nz,nKeep
    ld hl,(nSecond+6)
    ld a,h
    or l
    jr z,nKeep
nSwap:
    ld hl,nSecond
    ld de,nFirst
    jr nOrdered
nKeep:
    ld hl,nFirst
    ld de,nSecond
nOrdered:
    push de
    ld ix,nA
    call nSplit
    pop hl
    ld ix,nD
    call nSplit
    ld hl,(nA)
    ld a,h
    or l
    jp z,nLinear
    ; Q = ae-db, P = dc-af. Eliminate Y with
    ; R = aP^2 + bPQ + cQ^2, retaining Q=0 separately.
    ld hl,nA
    call nLoad
    ld hl,nE
    call nTimes
    ld de,nQ
    call nSave
    ld hl,nD
    call nLoad
    ld hl,nB
    call nTimes
    call negPoly
    ld hl,nQ
    call nAdd
    ld de,nQ
    call nSave
    ld hl,nA
    call nLoad
    ld hl,nF
    call nTimes
    ld de,nP
    call nSave
    ld hl,nD
    call nLoad
    ld hl,nC
    call nTimes
    ld hl,nP
    call nSub
    ld de,nP
    call nSave
    ld ix,nQ
    call degree
    cp 255
    jr nz,nGeneric
    ld a,1
    ld (nBoth),a
    ld hl,nP
    call nLoad
    jp nEliminated
nGeneric:
    ld (nBranch),a
    ld hl,nP
    call nLoad
    ld hl,nA
    call nTimes
    ld de,nV
    call nSave
    ld hl,nQ
    call nLoad
    ld hl,nB
    call nTimes
    ld hl,nV
    call nAdd
    ld hl,nP
    call nTimes
    ld de,nV
    call nSave
    ld hl,nQ
    call nLoad
    ld hl,nQ
    call nTimes
    ld hl,nC
    call nTimes
    ld hl,nV
    call nAdd
    jr nEliminated
nLinear:
    ; bY+c=0, eY+f=0. A constant pivot is preferred.
    ld ix,nB
    call degree
    cp 255
    jp z,nBad
    or a
    jr z,nConst
    ; If b vanishes, e must then be nonzero. Guard using the
    ; determinant of the two affine coefficients.
    ld hl,(nB+2)
    ld de,(nE)
    call mul16
    push hl
    ld hl,(nB)
    ld de,(nE+2)
    call mul16
    pop de
    or a
    sbc hl,de
    jp z,nBad
    ld a,2
    ld (nBranch),a
nConst:
    ld hl,nB
    ld de,nQ
    call nCopy
    ld hl,nC
    call nLoad
    call negPoly
    ld de,nP
    call nSave
    ld hl,nE
    call nTimes
    ld de,nV
    call nSave
    ld hl,nB
    call nLoad
    ld hl,nF
    call nTimes
    ld hl,nV
    call nAdd
nEliminated:
    call degree
    cp 255
    jp z,nFamily
    or a
    jr nz,nNotEmpty
    ld hl,nNone
    call puts
    jp newline
nNotEmpty:
    ld de,nR
    call nSave
    ld hl,nElim
    call puts
    call original
    call newline
    ld a,'X'
    call tag
    call roots
    call newline
    ld a,(nBoth)
    or a
    jp nz,nQuadY
    ld a,(nBranch)
    or a
    jr nz,nSplitCase
    ld hl,nP
    call nLoad
    ld hl,nQ
    call nNext
    call invertConstant
    call multiply
    ld a,'Y'
    call tag
    call original
    jp newline
nSplitCase:
    ld hl,nIf
    call puts
    ld hl,nQ
    call nPrint
    ld hl,nNonzero
    call puts
    call newline
    ld hl,nP
    ld de,nQ
    call nRatio
    ld hl,nElse
    call puts
    call newline
    ld a,(nBranch)
    cp 2
    jr nz,nQuadY
    ld ix,nF
    call negPoly
    ld hl,nF
    ld de,nE
nRatio:
    push de
    push hl
    ld a,'Y'
    call tag
    pop hl
    call nParen
    call slash
    pop hl
    call nParen
    jp newline
nPrint:
    call nLoad
    jp original
nParen:
    call bracket
    call nPrint
    jp endBracket
nQuadY:
    ld hl,nB
    call nLoad
    ld hl,nB
    call nTimes
    ld de,nV
    call nSave
    ld hl,nA
    call nLoad
    ld hl,nC
    call nTimes
    ld ix,poly+18
    call initPoly
    ld (ix+0),4
    call multiply
    call negPoly
    ld hl,nV
    call nAdd
    ld de,nV
    call nSave
    ld hl,nYOpen
    call puts
    ld ix,nB
    call negPoly
    ld hl,nB
    call nPrint
    ld hl,nRad
    call puts
    ld hl,nV
    call nPrint
    ld hl,nRadEnd
    call puts
    ld hl,(nA)
    ld d,h
    ld e,l
    call add16
    call signedNum
    jp newline
nElim: .db "F(X)=",0
nNone: .db "NO SOLUTION",0
nIf: .db "IF ",0
nNonzero: .db "!=0",0
nElse: .db "ELSE",0
nYOpen: .db "Y=(",0
nRad: .db "#$(",0
nRadEnd: .db "))/",0
