; Binary 48-bit complex arithmetic. A complex value is two consecutive
; real floats. Input pairs can alias the output of any operation.
#macro fbin(dst,left,action,right)
    ld hl,left
    call fpLoad
    ld hl,right
    call fpLoadB
    call action
    ld de,dst
    call fpStore
#endmacro
#macro cxop(dst,left,action,right)
    ld hl,left
    ld de,right
    call action
    ld de,dst
    call cxStore
#endmacro
#macro cxmove(dst,src)
    ld hl,src
    ld de,dst
    call cxCopy
#endmacro
cxCopy:
    ld bc,16
    ldir
    ret
cxStore:
    ld hl,cxC
    jr cxCopy
cxInputs:
    push de
    ld de,cxA
    call cxCopy
    pop hl
    ld de,cxB
    jr cxCopy
cxMul:
    call cxInputs
cxTimes:
    fbin(cxTmp,cxA,fpMul,cxB)
    fbin(cxTmp+8,cxA+8,fpMul,cxB+8)
    fbin(cxC,cxTmp,fpSub,cxTmp+8)
    fbin(cxTmp,cxA+8,fpMul,cxB)
    fbin(cxTmp+8,cxA,fpMul,cxB+8)
    fbin(cxC+8,cxTmp,fpAdd,cxTmp+8)
    ret
cxPlus:
    call cxInputs
    fbin(cxC,cxA,fpAdd,cxB)
    fbin(cxC+8,cxA+8,fpAdd,cxB+8)
    ret
cxMinus:
    call cxInputs
    fbin(cxC,cxA,fpSub,cxB)
    fbin(cxC+8,cxA+8,fpSub,cxB+8)
    ret
cxDivide:
    call cxInputs
    call cxNormB
    ld de,cxNorm
    call fpStore
    ld hl,cxB+8
    call fpLoad
    call fpNeg
    ld de,cxB+8
    call fpStore
    call cxTimes
    fbin(cxC,cxC,fpDiv,cxNorm)
    fbin(cxC+8,cxC+8,fpDiv,cxNorm)
    ret
cxNormB:
    ld hl,cxB
cxNormOf:
    push hl
    call fpLoad
    call fpSquare
    call fpPush
    pop hl
    ld de,8
    add hl,de
    call fpLoad
    call fpSquare
    call fpPop
    jp fpAdd
cxScale:
    ; DE holds one real factor.
    push de
    ld de,cxA
    call cxCopy
    pop hl
    ld de,cxB
    call fpCopy
    fbin(cxC,cxA,fpMul,cxB)
    fbin(cxC+8,cxA+8,fpMul,cxB)
    ret
cxNegate:
    push hl
    call fpLoad
    call fpNeg
    pop de
    call fpStore
    push de
    ex de,hl
    call fpLoad
    call fpNeg
    pop de
    jp fpStore
cxSquareRoot:
    ld de,cxA
    call cxCopy
    ld a,(cxA+14)
    or a
    jr nz,cxNonreal
    call fpClear
    ld de,cxC
    call fpStore
    call fpStore
    ld hl,cxA
    call fpLoad
    call fpAbs
    call fmSqrt
    ld a,(cxA+7)
    or a
    ld de,cxC
    jp z,fpStore
    ld de,cxC+8
    jp fpStore
cxNonreal:
    ; t = sqrt((|z|+|Re z|)/2). Compute the smaller component
    ; by division, avoiding subtraction of two nearly equal numbers.
    ld hl,cxA
    call cxNormOf
    call fmSqrt
    ld hl,cxA
    call fpLoadB
    xor a
    ld (fpBS),a
    call fpAdd
    call fpHalf
    call fmSqrt
    ld a,(cxA+7)
    or a
    ld de,cxC
    jr z,cxRootT
    ld de,cxC+8
cxRootT:
    call fpStore
    call fpTwice
    ld hl,fpA
    call fpLoadB
    ld hl,cxA+8
    call fpLoad
    call fpDiv
    ld a,(cxA+7)
    or a
    ld de,cxC+8
    jp z,fpStore
    ld a,(fpAS)
    ld (cxC+15),a
    call fpAbs
    ld de,cxC
    jp fpStore
