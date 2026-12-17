; Rational Gauss-Jordan elimination. Row stride is 8 four-byte
; fractions. For a square input the right half starts as identity.
#include "shared.inc"
.org mathSlot
    ld a,(special)
    cp 39
    jp z,pxStart
#include "matrix.inc"
zMat = lcd
zRank = lcd+200
zPivot = zRank+1
zDest = zRank+2
zWidth = zRank+3
zInput = zRank+4
zDet = zRank+5
zTr = zRank+9
zValue = zRank+13
zCoeff = zRank+17
zCol = zRank+21
zSource = zRank+22
zTarget = zRank+24
zInverse = zRank+26
    ld (oldsp),sp
    ld sp,stacktop
    ld hl,zSolve
    call protect
    jp nc,doneEngine
    call puts
    call newline
    jp doneEngine
zAt:
    ; Row A, column C.
    add a,a
    add a,a
    add a,a
    add a,c
    add a,a
    add a,a
    ld l,a
    ld h,0
    ld de,zMat
    add hl,de
    push hl
    pop ix
    ret
zGet:
    ld l,(ix+0)
    ld h,(ix+1)
    ld e,(ix+2)
    ld d,(ix+3)
    ret
zPut:
    ld (ix+0),l
    ld (ix+1),h
    ld (ix+2),e
    ld (ix+3),d
    ret
zSolve:
    xor a
    ld (zRank),a
    ld (zPivot),a
    ld (zDest),a
    ld ix,zMat
    ld b,32
zClear:
    ld hl,0
    ld de,1
    call zPut
    ld de,4
    add ix,de
    djnz zClear
    ld ix,zTr
    ld de,1
    call zPut
    ld ix,zDet
    inc hl
    call zPut
    ld a,(jSize)
    ld b,a
    ld a,(jSolve)
    or a
    ld a,b
    jr nz,zAug
    ld (zInput),a
    add a,a
    jr zWidthOK
zAug:
    inc a
    ld (zInput),a
zWidthOK:
    ld (zWidth),a
    ld hl,zRaw
    ld de,zMat
zCopy:
    push de
    ld a,(zInput)
    add a,a
    add a,a
    ld c,a
    ld b,0
    ldir
    pop de
    push hl
    push de
    ld a,(jSolve)
    or a
    jr nz,zCopyNext
    ld a,(zDest)
    ld c,a
    call zAt
    call zGet
    call fKeep
    ld ix,zTr
    call zGet
    call fPlus
    call zPut
    ld a,(zDest)
    ld hl,jSize
    add a,(hl)
    ld c,a
    ld a,(zDest)
    call zAt
    ld (ix+0),1
zCopyNext:
    pop hl
    ld de,32
    add hl,de
    ex de,hl
    pop hl
    ld a,(zDest)
    inc a
    ld (zDest),a
    ld c,a
    ld a,(jSize)
    cp c
    jr nz,zCopy
zFind:
    ld a,(zRank)
zSearch:
    ld hl,jSize
    cp (hl)
    jp nc,zSkip
    ld (zDest),a
    call zDestAt
    ld a,(ix+0)
    or (ix+1)
    ld a,(zDest)
    jr nz,zPivotFound
    inc a
    jr zSearch
zPivotFound:
    ld hl,zRank
    cp (hl)
    jr z,zNoSwap
    ld c,0
    call zAt
    push hl
    ld a,(zRank)
    call zAt
    pop de
    ld b,32
zExchange:
    ld a,(de)
    ld c,(hl)
    ld (hl),a
    ld a,c
    ld (de),a
    inc hl
    inc de
    djnz zExchange
    ld hl,(zDet)
    call negative
    ld (zDet),hl
zNoSwap:
    ld a,(zRank)
    ld c,a
    ld a,(zPivot)
    ld b,a
    ld a,c
    ld c,b
    call zAt
    call zGet
    call fKeep
    ld ix,zDet
    call zGet
    call fTimes
    call zPut
    call fRecall
    ex de,hl
    call fNormalize
    call fKeep
    ld a,(zPivot)
    ld (zCol),a
zScale:
    ld c,a
    ld a,(zRank)
    call zAt
    call zGet
    call fTimes
    call zPut
    call zNextCol
    jr c,zScale
    xor a
zEliminate:
    ld (zDest),a
    ld hl,zRank
    cp (hl)
    jr z,zNextRow
    call zDestAt
    call zGet
    ld a,h
    or l
    jr z,zNextRow
    ld (zCoeff),hl
    ld (zCoeff+2),de
    ld a,(zPivot)
    ld (zCol),a
zSubtract:
    ld c,a
    ld a,(zRank)
    call zAt
    call zGet
    call fKeep
    ld ix,zCoeff
    call zGet
    call fTimes
    call negative
    call fKeep
    ld a,(zCol)
    ld c,a
    ld a,(zDest)
    call zAt
    call zGet
    call fPlus
    call zPut
    call zNextCol
    jr c,zSubtract
zNextRow:
    ld a,(zDest)
    inc a
    ld hl,jSize
    cp (hl)
    jr c,zEliminate
    ld hl,zRank
    inc (hl)
zSkip:
    ld a,(zPivot)
    inc a
    ld (zPivot),a
    ld hl,jSize
    cp (hl)
    jp c,zFind
    xor a
    ld (zInverse),a
    ld a,(zRank)
    cp (hl)
    jr nz,zDeficient
    ld a,1
    ld (zInverse),a
    jr zPrint
zDeficient:
    ld hl,0
    ld (zDet),hl
zPrint:
    ld a,(jSolve)
    or a
    jr nz,zPrintRank
    ld a,(jSize)
    cp 4
    jr nz,zPrintRank
    ld hl,zDetTag
    call puts
    ld ix,zDet
    call zPrintQ
    call newline
    ld hl,zTraceTag
    call puts
    ld ix,zTr
    call zPrintQ
    call newline
zPrintRank:
    ld hl,zRankTag
    call puts
    ld a,(zRank)
    add a,'0'
    call put
    call newline
    ld a,(jSolve)
    or a
    jr z,zOutput
    ld a,(zInverse)
    or a
    jp nz,zSolutions
    ld a,(zRank)
zCheckRow:
    push af
    ld hl,jSize
    ld c,(hl)
    call zAt
    pop bc
    ld a,(ix+0)
    or (ix+1)
    ld hl,zInconsistent
    jr nz,zClassification
    ld a,b
    inc a
    ld hl,jSize
    cp (hl)
    jr c,zCheckRow
    ld hl,zFree
zClassification:
    call puts
    call newline
zOutput:
    ld a,(zInverse)
    ld hl,jSolve
    or (hl)
    jr nz,zStartRows
    ld a,(jSize)
    ld (zWidth),a
zStartRows:
    xor a
zShowRow:
    ld (zDest),a
    ld a,(zInverse)
    or a
    ld a,'R'
    jr z,zRowTag
    ld a,'I'
zRowTag:
    call put
    ld a,(zDest)
    add a,'1'
    call tag
    ld a,(zInverse)
    or a
    jr z,zRowStart
    ld a,(jSize)
zRowStart:
    ld (zCol),a
zShowCol:
    ld c,a
    ld a,(zDest)
    call zAt
    call zPrintQ
    call zNextCol
    jr nc,zEndRow
    push af
    ld a,','
    call put
    pop af
    jr zShowCol
zEndRow:
    call newline
    ld a,(zDest)
    inc a
    ld hl,jSize
    cp (hl)
    jr c,zShowRow
    ret
zSolutions:
    xor a
zSolNext:
    ld (zDest),a
    ld e,a
    ld d,0
    ld hl,zVars
    add hl,de
    ld a,(hl)
    call tag
    ld hl,jSize
    ld c,(hl)
    ld a,(zDest)
    call zAt
    call zPrintQ
    call newline
    ld a,(zDest)
    inc a
    ld hl,jSize
    cp (hl)
    jr c,zSolNext
    ret
zPrintQ:
    call zGet
    jp frac
zNextCol:
    ld a,(zCol)
    inc a
    ld (zCol),a
    ld hl,zWidth
    cp (hl)
    ret
zDestAt:
    ld a,(zPivot)
    ld c,a
    ld a,(zDest)
    jp zAt
zDetTag: .db "DET=",0
zTraceTag: .db "TR=",0
zRankTag: .db "RANK=",0
zVars: .db "XYAB"
zFree: .db "INFINITE SOLUTIONS",0
zInconsistent: .db "NO SOLUTION",0
#include "fractions.inc"

#include "probecalc.inc"
