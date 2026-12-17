; Parse colon-separated expressions into one shared symbolic tree.
; Two or three residuals mean a linear system in (X,Y) or (X,Y,A).
; Four or nine entries mean a row-major 2x2 or 3x3 symbolic matrix.
#include "shared.inc"
.org mathSlot
#include "matrix.inc"
#include "evstate.inc"
    ld (oldsp),sp
    ld sp,stacktop
    call clearRows
    ld hl,0
    ld (firsterr),hl
    ld (attempt),hl
    ld a,(special)
    ld (evFlag),a
    cp evParseBank
    call nz,opCheck
    ld hl,jCompute
    call protect
    jr nc,jFinish
    ld a,(evFlag)
    cp evParseBank
    jr z,jOldError
    ld a,(jNum)
    cp 9
    jp z,nvRoute
jOldError:
    call puts
    call newline
jFinish:
    ld a,15
    ld (special),a
    jp doneEngine
jCompute:
    call tInit
    xor a
    ld (jNum),a
jNext:
    xor a
    call tExpr
    ld c,a
    ld hl,jNum
    ld a,(hl)
    inc (hl)
    ld hl,jList
    call jAddr
    ld (hl),c
    call peek
    or a
    jr z,jEndList
    cp ':'
    jp nz,syntaxError
    ld a,(jNum)
    cp 20
    jp nc,jUsage
    call advance
    jr jNext
jEndList:
    ld a,(tCount)
    ld (tMark),a
    ld a,(evFlag)
    cp evParseBank
    jr nz,jSimpleList
    ld a,(jNum)
    ld b,2
    cp 4
    jr z,jSpectral
    inc b
    cp 9
    jr z,jSpectral
    inc b
    cp 16
    jp nz,jUsage
jSpectral:
    ld a,b
    ld (jSize),a
    xor a
    jp jStartBig
jSimpleList:
    ld a,(jNum)
    cp 4
    jp z,jTwo
    cp 9
    jp z,jThree
    cp 2
    jr z,jSystem
    cp 3
    jr z,jSystem
    cp 16
    jp z,jBigSquare
    cp 6
    ld b,2
    jp z,jAug
    cp 12
    ld b,3
    jp z,jAug
    cp 20
    ld b,4
    jp z,jAug
jUsage:
    ld hl,jUsageMsg
    jp problem
jUsageMsg: .db "USE EQ OR 2-4 ROWS",0
jSystem:
    ld (jSize),a
    ld (jSolve),a
    ld de,jMatrix
    xor a
jRowNext:
    ld (jRow),a
    ld hl,jList
    call jAddr
    ld a,(hl)
    ld (jTmp),a
    xor a
jSelectCoef:
    ld (jCol),a
    ld hl,jVars
    call jAddr
    ld a,(hl)
    ld (jWhich),a
    push de
    ld a,(jTmp)
    call jLinear
    call jSelect
    pop de
    ld (de),a
    inc de
    ld hl,jCol
    ld a,(jSize)
    inc (hl)
    cp (hl)
    ld a,(hl)
    jr nz,jSelectCoef
    push de
    xor a
    ld (jWhich),a
    ld a,(jTmp)
    call jLinear
    call jNeg
    ld c,a
    ld hl,jRhs
    ld a,(jRow)
    call jAddr
    ld (hl),c
    pop de
    inc a
    ld hl,jSize
    cp (hl)
    jr nz,jRowNext
    jr jComputeCof
jTwo:
    ld a,2
    jr jSetSize
jThree:
    ld a,3
jSetSize:
    ld (jSize),a
    xor a
    ld (jSolve),a
    ld (jRow),a
jCells:
    ld a,(jRow)
    ld hl,jList
    call jAddr
    ld a,(hl)
    call jFold
    ld c,a
    ld a,(jRow)
    ld hl,jMatrix
    call jAddr
    ld (hl),c
    inc a
    ld (jRow),a
    ld hl,jNum
    cp (hl)
    jr nz,jCells
jComputeCof:
    ld a,(jSize)
    cp 3
    jr z,jNine
    ld a,(jMatrix+3)
    ld (jCof),a
    ld a,(jMatrix)
    ld (jCof+3),a
    ld a,(jMatrix+2)
    call jNeg
    ld (jCof+1),a
    ld a,(jMatrix+1)
    call jNeg
    ld (jCof+2),a
    ld a,4
    jr jDeterminant
jNine:
    ld de,jMinors
    ld hl,jCof
    ld b,9
jMinorNext:
    push bc
    push hl
    call jTerm
    push af
    call jTerm
    pop bc
    ld c,a
    push de
    ld a,'-'
    call jMake
    pop de
    pop hl
    ld (hl),a
    inc hl
    pop bc
    djnz jMinorNext
    ld a,9
jDeterminant:
    ld (jTotal),a
    ld hl,jMatrix
    ld de,jCof
    ld a,1
    call jDot
    ld (jDet),a
    ld a,(tCount)
    ld (jMark),a
    ld hl,jDetText
    call puts
    ld a,(jDet)
    call tOutput
    call newline
    ld a,(jSolve)
    or a
    jr nz,jAfterTrace
    ld hl,jTrText
    call puts
    ld a,(jMatrix)
    ld b,a
    ld a,(jSize)
    inc a
    ld hl,jMatrix
    call jAddr
    ld c,(hl)
    ld a,'+'
    call jMake
    ld b,a
    ld a,(jSize)
    cp 3
    ld a,b
    jr nz,jTraceEnd
    ld a,(jMatrix+8)
    ld c,a
    ld a,'+'
    call jMake
jTraceEnd:
    ld (jTrace),a
    push af
    ld a,(tCount)
    ld (jMark),a
    pop af
    call tOutput
    call newline
jAfterTrace:
    ld a,(jDet)
    or a
    jr nz,jInverse
    ld a,(jSolve)
    or a
    ld hl,jSingular
    jr z,jSay
    ld hl,jNotUnique
jSay:
    call puts
    call newline
    jp jSingularInfo
jInverse:
    call jRat
    jr z,jRegular
    ld hl,jOnly
    call puts
    call newline
jRegular:
    xor a
jPrintRow:
    ld (jRow),a
    ld a,(jSolve)
    or a
    jr z,jPrintInverse
    ld hl,jVars
    ld a,(jRow)
    call jAddr
    ld a,(hl)
    call tag
    ld a,(jMark)
    ld (tCount),a
    ld a,(jRow)
    ld hl,jCof
    call jAddr
    ex de,hl
    ld hl,jRhs
    ld a,(jSize)
    call jDot
    call jQuotient
    call newline
    jr jRowAdvance
jPrintInverse:
    ld a,'I'
    call put
    ld a,(jRow)
    add a,'1'
    call tag
    xor a
    ld (jCol),a
    ld a,(jRow)
jPrintCol:
    push af
    ld hl,jCof
    call jAddr
    ld a,(jMark)
    ld (tCount),a
    ld a,(hl)
    call jQuotient
    pop af
    ld hl,jSize
    add a,(hl)
    ld hl,jTotal
    cp (hl)
    jr nc,jRowEnd
    push af
    ld a,','
    call put
    pop af
    jr jPrintCol
jRowEnd:
    call newline
jRowAdvance:
    ld a,(jRow)
    inc a
    ld hl,jSize
    cp (hl)
    jp c,jPrintRow
    jp jEigen
jDetText: .db "DET=",0
jTrText: .db "TR=",0
jSingular: .db "SINGULAR",0
jNotUnique: .db "NO UNIQUE SOLUTION",0
jOnly: .db "IF DET!=0",0
jVars: .db "XYA"
jMinors:
    .db 4,8,5,7, 5,6,3,8, 3,7,4,6
    .db 7,2,8,1, 8,0,6,2, 6,1,7,0
    .db 1,5,2,4, 2,3,0,5, 0,4,1,3
jTerm:
    ld hl,jMatrix
    ld a,(de)
    inc de
    call jAddr
    ld b,(hl)
    ld hl,jMatrix
    ld a,(de)
    inc de
    call jAddr
    ld c,(hl)
    push de
    ld a,'*'
    call jMake
    pop de
    ret
jDot:
    ld c,a
    ld a,(jSize)
    ld b,a
    xor a
jDotMore:
    push bc
    push hl
    push de
    push af
    ld a,(de)
    ld c,a
    ld b,(hl)
    ld a,'*'
    call jMake
    pop bc
    ld c,a
    ld a,'+'
    call jMake
    pop de
    pop hl
    pop bc
    inc hl
    push af
    ld a,c
jStride:
    inc de
    dec a
    jr nz,jStride
    pop af
    djnz jDotMore
    ret
jAddr:
    push bc
    ld c,a
    ld b,0
    add hl,bc
    pop bc
    ret
jQuotient:
    ld b,a
    ld a,(jDet)
    ld c,a
    ld a,'/'
    call jMake
    jp tOutput
jNeg:
    ld c,a
    ld b,0
    ld a,'-'
    jp jMake

; jLinear returns in A either an expression independent of all active
; variables (B=0), or the selected coefficient of their affine sum
; (B=1). Multiplication is allowed when at most one side depends on
; the unknowns. For jWhich=0 return the constant term instead.
jFold:
    push af
    ld a,1
    ld (jWhich),a
    pop af
    jp jLinear
jSelect:
    inc b
    dec b
    ret nz
    ld hl,jWhich
    inc (hl)
    dec (hl)
    ret z
    xor a
    ret
jLinear:
    call tSafe
    push af
    call tGet
    pop de
    jr z,jConstant
    cp '^'
    jr z,jChildren
    cp 'A'
    jr c,jChildren
    ld hl,jWhich
    ld b,(hl)
    dec b
    jr z,jConstant
    cp 'A'
    jr nz,jUnknown
    ld a,(jSize)
    cp 2
    jr z,jConstant
    ld a,'A'
jUnknown:
    ld b,1
    cp (hl)
    ld a,0
    ret nz
    inc a
    ret
jConstant:
    ld a,d
    ld b,0
    ret
jChildren:
    push af
    push de
    push bc
    ld a,b
    call jLinear
    pop de
    push bc
    push af
    ld a,e
    call jLinear
    ld c,a
    ld e,b
    pop af
    pop hl
    ld b,a
    ld d,h
    pop hl
    pop af
    push af
    ld a,d
    or e
    jr z,jIndependent
    pop af
    cp '+'
    jr z,jSum
    cp '-'
    jr z,jSum
    cp '*'
    jr z,jTimes
    cp '/'
    jr nz,jReject
    inc e
    dec e
    jr nz,jReject
    jr jDependent
jTimes:
    ld a,d
    and e
    jr nz,jReject
    ld a,'*'
    jr jDependent
jSum:
    ld hl,jWhich
    inc (hl)
    dec (hl)
    jr z,jDependent
    inc d
    dec d
    jr nz,jKeepB
    ld b,0
jKeepB:
    inc e
    dec e
    jr nz,jDependent
    ld c,0
jDependent:
    call jMake
    ld b,1
    ret
jIndependent:
    pop af
    call jMake
    ld b,0
    ret
jReject:
    ld a,(jSize)
    cp 2
    jr nz,jUnsupported
    ld a,17
    ld (nextBank),a
    jp doneEngine
jUnsupported:
    ld hl,jNonlinear
    jp problem
jNonlinear: .db "NONLINEAR SYSTEM",0

; Signed integer folding for exact determinants. Keep symbolic entries
; and ratios in the DAG, using reduced rational numbers when possible.
jInteger:
    call tGet
    jr z,jPlain
    cp '-'
    jr nz,jNotInt
    inc b
    dec b
    jr nz,jNotInt
    ld a,c
    call tGet
    jr nz,jNotInt
    ld h,b
    ld l,c
    call negative
    cp a
    ret
jPlain:
    ld h,b
    ld l,c
    cp a
    ret
jNotInt:
    ld a,1
    or a
    ret
jSigned:
    bit 7,h
    jr z,jPositive
    call negative
    call jPositive
    ld c,a
    ld b,0
    ld a,'-'
    jp tMake
jPositive:
    ld b,h
    ld c,l
    jp tConst
jNumL = lcd+356
jDenL = jNumL+2
jNumR = jNumL+4
jDenR = jNumL+6
jRat:
    push af
    call jInteger
    pop de
    jr nz,jNotInteger
    ld de,1
    ret
jNotInteger:
    ld a,d
    call tGet
    cp '/'
    ret nz
    push bc
    ld a,b
    call jInteger
    pop bc
    ret nz
    push hl
    ld a,c
    call jInteger
    ex de,hl
    pop hl
    ret nz
    bit 7,d
    ret nz
    ld a,d
    or e
    jr z,jRatBad
    cp a
    ret
jRatBad:
    ld a,1
    or a
    ret
jMake:
    cp 9
    jp c,tMake
    cp '^'
    jp z,tMake
    push af
    push bc
    ld a,b
    call jRat
    jp nz,jSymbol
    ld (jNumL),hl
    ld (jDenL),de
    pop bc
    push bc
    ld a,c
    call jRat
    jp nz,jSymbol
    ld (jNumR),hl
    ld (jDenR),de
    pop bc
    pop af
    cp '*'
    jr z,jPairMul
    cp '/'
    jr z,jPairDiv
    push af
    ld hl,(jNumR)
    ld de,(jDenL)
    call mul16
    pop af
    cp '-'
    call z,negative
    push hl
    ld hl,(jNumL)
    ld de,(jDenR)
    call mul16
    pop de
    call add16
    jr jPairDen
jPairDiv:
    ld (jNumR),de
    ld (jDenR),hl
jPairMul:
    ld hl,(jNumL)
    ld de,(jNumR)
    call mul16
jPairDen:
    push hl
    ld hl,(jDenL)
    ld de,(jDenR)
    call mul16
    ex de,hl
    pop hl
    ld a,d
    or e
    jp z,badDiv
    bit 7,d
    jr z,jPositiveDen
    call negative
    ex de,hl
    call negative
    ex de,hl
jPositiveDen:
    call reduce
    push de
    call jSigned
    pop hl
    push af
    call jPositive
    pop bc
    ld c,a
    ld a,'/'
    jp tMake
jSymbol:
    pop bc
    pop af
    cp '+'
    jr z,jSymbolSum
    cp '*'
    jp nz,tMake
    ld a,b
    cp c
    ld a,'*'
    jp nz,tMake
    ld a,'^'
    ld c,2
    jp tMake
jSymbolSum:
    ld a,b
    cp c
    jr nz,jCheckMinus
    ld b,2
    ld a,'*'
    jp tMake
jCheckMinus:
    push bc
    ld a,c
    call tGet
    cp '-'
    jr nz,jReverse
    inc b
    dec b
    jr nz,jReverse
    pop de
    ld b,d
    ld a,'-'
    jp tMake
jReverse:
    pop bc
    push bc
    ld a,b
    call tGet
    cp '-'
    jr nz,jKeepPlus
    inc b
    dec b
    jr nz,jKeepPlus
    pop de
    ld b,e
    ld a,'-'
    jp tMake
jKeepPlus:
    pop bc
    ld a,'+'
    jp tMake

; After all entries are printed the tree storage can be reused for
; the roots of lambda^2 - trace*lambda + determinant.
jEigen:
    ld a,(jSolve)
    or a
    ret nz
    ld a,(jDet)
    call jInteger
    ret nz
    ld (jEVdet),hl
    ld a,(jTrace)
    call jInteger
    ret nz
    call negative
    ld (jEVtr),hl
    ld a,(jSize)
    cp 3
    jp z,jEigen3
    ld a,(jMatrix)
    call jInteger
    ret nz
    ld (jEVa),hl
    ld a,(jMatrix+1)
    call jInteger
    ret nz
    ld (jEVb),hl
    ld a,(jMatrix+2)
    call jInteger
    ret nz
    ld (jEVc),hl
    ld a,(jMatrix+3)
    call jInteger
    ret nz
    ld (jEVd),hl
    ld ix,poly
    call initPoly
    ld hl,(jEVdet)
    ld (poly),hl
    ld hl,(jEVtr)
    ld (poly+2),hl
    ld (ix+4),1
    call jPrintEigen
    ld hl,jVector
    call puts
    ld hl,(jEVb)
    ld a,h
    or l
    jr z,jLower
    call signedNum
    call jComma
    ld hl,(jEVa)
    call jLambda
    jr jEndV
jLower:
    ld hl,(jEVc)
    ld a,h
    or l
    jr z,jAxes
    ld hl,(jEVd)
    call jLambda
    call jComma
    ld hl,(jEVc)
    call signedNum
jEndV:
    call endBracket
    jp newline
jAxes:
    ld hl,jAxisText
    call puts
    jp newline
jLambda:
    ld a,'L'
    call put
    ld a,h
    or l
    ret z
    bit 7,h
    jr z,jSubtract
    call plusSign
    call negative
    jp number
jSubtract:
    call minus
    jp number
jComma:
    ld a,','
    jp put
jVector: .db "V=(",0
jAxisText: .db "1,0),(0,1)",0
jEigen3:
    ld a,(jCof)
    call jInteger
    ret nz
    push hl
    ld a,(jCof+4)
    call jInteger
    pop de
    ret nz
    call add16
    push hl
    ld a,(jCof+8)
    call jInteger
    pop de
    ret nz
    call add16
    push hl
    ld ix,poly
    call initPoly
    pop hl
    ld (poly+2),hl
    ld hl,(jEVdet)
    call negative
    ld (poly),hl
    ld hl,(jEVtr)
    ld (poly+4),hl
    ld (ix+6),1
jPrintEigen:
    ld a,'L'
    call tag
    ld hl,roots
    jp card
jEVdet = lcd+372
jEVtr = lcd+374
jEVa = lcd+376
jEVb = lcd+378
jEVc = lcd+380
jEVd = lcd+382

; Convert literal matrices to fractions before the independent
; elimination stage reuses the DAG area for the augmented matrix.
jBigSquare:
    ld a,4
    ld (jSize),a
    xor a
    jr jStartBig
jAug:
    ld a,b
    ld (jSize),a
jStartBig:
    ld (jSolve),a
    ld de,zRaw
    xor a
jToNumber:
    push af
    ld hl,jList
    call jAddr
    ld a,(hl)
    push de
    call jFold
    call jRat
    jp nz,jNotNumeric
    call jSaveQ
    pop af
    inc a
    ld hl,jNum
    cp (hl)
    jr nz,jToNumber
    jr jGoZ
jNotNumeric:
    ld hl,jOnlyNum
    jp problem
jOnlyNum: .db "USE RATIONAL ENTRIES",0
jSaveQ:
    pop bc
    pop ix
    ld (ix+0),l
    ld (ix+1),h
    ld (ix+2),e
    ld (ix+3),d
    ld de,4
    add ix,de
    push ix
    pop de
    push bc
    ret
jSingularInfo:
    ld de,zRaw
    xor a
    ld (jRow),a
    ld hl,jMatrix
jSingRow:
    ld a,(jSize)
    ld b,a
jSingCol:
    push bc
    ld a,(hl)
    inc hl
    push hl
    push de
    call jRat
    jr nz,jDecline
    call jSaveQ
    pop hl
    pop bc
    djnz jSingCol
    ld a,(jSolve)
    or a
    jr z,jSingNext
    push bc
    push hl
    push de
    ld a,(jRow)
    ld hl,jRhs
    call jAddr
    ld a,(hl)
    call jRat
    jr nz,jDecline
    call jSaveQ
    pop hl
    pop bc
jSingNext:
    ld a,(jSize)
    push hl
    ld hl,jRow
    inc (hl)
    cp (hl)
    pop hl
    jr nz,jSingRow
jGoZ:
    ld a,(evFlag)
    cp evParseBank
    ld a,18
    jr nz,jSend
    ld a,evCalcBank
jSend:
    ld (nextBank),a
    ret
jDecline:
    pop de
    pop hl
    pop bc
    ret

#include "opcheck.inc"
