; Primitive content and affine-factor candidates over F_17.
; If an affine factor has a unit pivot, its root as a function of
; the other variables is affine as well. Three parallel sections
; recover this function. Two more sections prune accidental matches.
; ONLY exact division of the original rational polynomial can accept it.
#include "shared.inc"
#include "spstate.inc"
sfFirst = qFence-960
sfTable = sfFirst
sfPowers = sfTable+289
sfMasks = sfPowers+289
sfCoefs = sfMasks+85
sfVars = sfCoefs+17
sfEnd = sfVars+3
sfMatrix = sfEnd+2
sfPivot = sfMatrix+4
sfPass = sfPivot+1
sfPtr = sfPass+1
sfX = sfPtr+2
sfY = sfX+1
sfZ = sfY+1
sfLead = sfZ+1
sfU = sfLead+1
sfV = sfU+1
sfFirstRoot = sfV+1
sfAlpha = sfFirstRoot+3
sfBeta = sfAlpha+1
sfCheckPt = sfBeta+1
sfPrime = 17
sfMask = sfCheckPt+2
sfOrder = sfMask+3
sfMixed = sfOrder+2
.org mathSlot
    jp sfMain
sfMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld a,spViewBank
    ld (spStatus),a
    ld hl,endout
    ld (outptr),hl
    ld a,(special)
    cp spResumeBank
    ld hl,sfCollect
    jr z,sfDispatch
    ld hl,sfFind
sfDispatch:
    call protect
    jp c,parseError
    ld a,(spStatus)
    ld (nextBank),a
    jp doneEngine
sfFind:
    xor a
    ld (spFcount),a
    inc a
    ld (spScale),a
    ld (spScale+1),a
    ld (spScale+2),a
    ld hl,spContent
    ld de,spContent+1
    ld bc,6
    ld (hl),0
    ldir
    ld a,1
    ld (spContent+5),a
    ld hl,(spSize)
    ld a,h
    or l
    ret z
    ld de,result
    add hl,de
    ld (sfEnd),hl
    ; GCD of absolute numerators over LCM of positive denominators.
    ld a,127
    ld (spContent),a
    ld (spContent+1),a
    ld (spContent+2),a
    ld ix,result
sfContent:
    push ix
    pop hl
    ld de,spContent
    ld b,3
sfMin:
    ld a,(de)
    cp (hl)
    jr c,sfSmall
    ld a,(hl)
    ld (de),a
sfSmall:
    inc hl
    inc de
    djnz sfMin
    ld l,(ix+3)
    ld h,(ix+4)
    call absolute
    ld de,(spContent+3)
    call gcd
    ld (spContent+3),hl
    ld hl,(spContent+5)
    ld e,(ix+5)
    ld d,(ix+6)
    call reduce
    ld e,(ix+5)
    ld d,(ix+6)
    call mul16
    ld (spContent+5),hl
    call sfNext
    jr nz,sfContent
    ld a,(result+4)
    bit 7,a
    jr z,sfMakePrimitive
    ld hl,(spContent+3)
    call negative
    ld (spContent+3),hl
sfMakePrimitive:
    ld hl,0
    ld (sfMask),hl
    ld (sfMask+2),hl
    ld (sfMixed),hl
    dec hl
    ld (sfOrder),hl
    ld ix,result
sfRemove:
    push ix
    pop hl
    ld de,spContent
    ld b,3
sfTrim:
    ld a,(de)
    ld c,a
    ld a,(hl)
    sub c
    ld (hl),a
    inc hl
    inc de
    djnz sfTrim
    call sfMaskTerm
    ld l,(ix+3)
    ld h,(ix+4)
    ld e,(ix+5)
    ld d,(ix+6)
    call fKeep
    ld hl,(spContent+5)
    ld de,(spContent+3)
    bit 7,d
    jr z,sfPositive
    call negative
    ex de,hl
    call negative
    ex de,hl
sfPositive:
    call fTimes
    ld (ix+3),l
    ld (ix+4),h
    ld (ix+5),e
    ld (ix+6),d
    call sfNext
    jr nz,sfRemove
    ld hl,(spSize)
    ld de,7
    or a
    sbc hl,de
    ret z
sfSearch:
    ld a,(spFcount)
    cp spFmax
    jp nc,sfRestore
    ld (spFbase),a
    call sfTables
    xor a
sfPassNext:
    ld (sfPivot),a
    call sfBuild
    jr c,sfMove
    call sfReconstruct
sfMove:
    ld a,(spFcount)
    cp spFmax
    jr nc,sfFound
    ld a,(sfPivot)
    inc a
    cp 3
    jr c,sfPassNext
sfFound:
    ld a,(spFcount)
    ld hl,spFbase
    cp (hl)
    jr z,sfResidual
    ld a,spTrialBank
    ld (spStatus),a
    ret

; Keep only certified factors. New rounds append factors in a
; deflated ring Q[X^r,Y^s,A^t]. Each row carries its own exponents.
sfCollect:
    ld a,(spFcount)
    ld b,a
    xor a
    ld (spFcount),a
    ld hl,spFactors
    ld de,spFactors
sfKeep:
    push bc
    push hl
    ld bc,4
    add hl,bc
    ld a,(hl)
    pop hl
    or a
    jr z,sfDiscard
    ld bc,spStride
    ldir
    ld a,(spFcount)
    inc a
    ld (spFcount),a
    jr sfKept
sfDiscard:
    ld bc,spStride
    add hl,bc
sfKept:
    pop bc
    djnz sfKeep
sfResidual:
    ld hl,(spSize)
    ld de,result
    add hl,de
    ld (sfEnd),hl
    ld hl,0
    ld (spG),hl
    ld (spG+1),hl
    ld ix,result
sfFindPower:
    ld a,(spG)
    ld l,(ix)
    call sfGcd
    ld (spG),a
    ld a,(spG+1)
    ld l,(ix+1)
    call sfGcd
    ld (spG+1),a
    ld a,(spG+2)
    ld l,(ix+2)
    call sfGcd
    ld (spG+2),a
    call sfNext
    jr nz,sfFindPower
    ld hl,spG
    ld b,3
    ld c,0
sfOnePower:
    ld a,(hl)
    or a
    jr nz,sfNonzero
    inc (hl)
sfNonzero:
    ld a,(hl)
    or c
    ld c,a
    inc hl
    djnz sfOnePower
    cp 2
    jp c,sfRestore
    ld hl,0
    ld (sfMask),hl
    ld (sfMask+2),hl
    ld (sfMixed),hl
    dec hl
    ld (sfOrder),hl
    ld ix,result
sfLower:
    ld l,(ix)
    ld a,(spG)
    call sfQuot
    ld (ix),l
    ld l,(ix+1)
    ld a,(spG+1)
    call sfQuot
    ld (ix+1),l
    ld l,(ix+2)
    ld a,(spG+2)
    call sfQuot
    ld (ix+2),l
    call sfMaskTerm
    call sfNext
    jr nz,sfLower
    ld hl,spScale
    ld de,spG
    ld b,3
sfScale:
    push hl
    push de
    ld a,(de)
    ld e,a
    ld d,0
    ld l,(hl)
    ld h,0
    call mul16
    ld a,l
    pop de
    pop hl
    ld (hl),a
    inc hl
    inc de
    djnz sfScale
    jp sfSearch
sfMaskTerm:
    ; A factor cannot contain a variable absent from the product.
    ; A homogeneous polynomial has homogeneous factors.
    push ix
    pop de
    ld hl,sfMask
    ld b,3
    ld c,0
sfRange:
    ld a,(de)
    or (hl)
    ld (hl),a
    inc hl
    inc de
    djnz sfRange
    ld l,(ix+0)
    ld h,0
    ld e,(ix+1)
    ld d,0
    add hl,de
    ld e,(ix+2)
    add hl,de
    ld de,(sfOrder)
    ld (sfOrder),hl
    bit 7,d
    jr nz,sfSameOrder
    or a
    sbc hl,de
    jr z,sfSameOrder
    ld a,1
    ld (sfMixed),a
sfSameOrder:
    ret
sfRestore:
    ld ix,result
sfRaise:
    ld l,(ix)
    ld a,(spScale)
    call sfMulExp
    ld (ix),l
    ld l,(ix+1)
    ld a,(spScale+1)
    call sfMulExp
    ld (ix+1),l
    ld l,(ix+2)
    ld a,(spScale+2)
    call sfMulExp
    ld (ix+2),l
    call sfNext
    jr nz,sfRaise
    ret
sfMulExp:
    ld e,a
    ld d,0
    ld h,0
    jp mul16
sfQuot:
    ld e,a
    ld d,0
    ld h,0
    jp divide
sfGcd:
    ld e,a
    ld d,0
    ld h,0
    call gcd
    ld a,l
    ret
sfNext:
    ld de,7
    add ix,de
    push ix
    pop hl
    ld de,(sfEnd)
    or a
    sbc hl,de
    ret
; Rows indexed by the base, columns by the multiplier or exponent.
sfTables:
    ld hl,sfTable
    ld c,0
sfTimesRows:
    ld b,17
    xor a
sfTimesCols:
    ld (hl),a
    inc hl
    add a,c
    call sfMod
    djnz sfTimesCols
    inc c
    ld a,c
    cp 17
    jr c,sfTimesRows
    ld c,0
sfPowerRows:
    ld b,17
    ld a,1
sfPowerCols:
    ld (hl),a
    inc hl
    push hl
    call sfMul
    pop hl
    djnz sfPowerCols
    inc c
    ld a,c
    cp 17
    jr c,sfPowerRows
    ret
sfMod:
    cp 17
    ret c
    sub 17
    ret
sfModNeg:
    ret nc
    add a,17
    ret
; Input C row, A column, BC preserved.
sfMul:
    ld hl,sfTable
    jr sfLookup
sfPow:
    or a
    jr z,sfPowZero
    dec a
    and 15
    inc a
sfPowZero:
    ld hl,sfPowers
sfLookup:
    ld e,a
    ld d,0
    add hl,de
    ld e,c
    add hl,de
    sla e
    rl d
    sla e
    rl d
    sla e
    rl d
    sla e
    rl d
    add hl,de
    ld a,(hl)
    ret

sfBuild:
    ld hl,sfMasks
    ld (sfPtr),hl
    ld hl,sfSamples
    xor a
sfSample:
    ld (sfPass),a
    ld a,(hl)
    ld (sfU),a
    inc hl
    ld a,(hl)
    ld (sfV),a
    inc hl
    push hl
    ld hl,sfCoefs
    ld de,sfCoefs+1
    ld bc,16
    ld (hl),0
    ldir
    ld ix,result
    xor a
    ld (sfLead),a
sfMonomial:
    ld l,(ix+3)
    ld h,(ix+4)
    ld a,h
    push af
    call absolute
    ld de,17
    call divide
    pop af
    or a
    ld a,c
    jp p,sfResidue
    neg
    call sfModNeg
sfResidue:
    push af
    ld a,(sfPivot)
    ld b,(ix)
    ld c,(ix+1)
    ld d,(ix+2)
    or a
    jr z,sfRotated
sfCycle:
    ld e,b
    ld b,c
    ld c,d
    ld d,e
    dec a
    jr nz,sfCycle
sfRotated:
    ld a,b
    or a
    jr z,sfConst
    dec a
    and 15
    inc a
sfConst:
    ld (sfX),a
    ld hl,sfLead
    cp (hl)
    jr c,sfStay
    ld (hl),a
sfStay:
    ld a,d
    ld (sfZ),a
    ld a,c
    ld hl,sfU
    ld c,(hl)
    call sfPow
    ld c,a
    pop af
    call sfMul
    push af
    ld a,(sfV)
    ld c,a
    ld a,(sfZ)
    call sfPow
    ld c,a
    pop af
    call sfMul
    ld hl,sfX
    ld e,(hl)
    ld d,0
    ld hl,sfCoefs
    add hl,de
    add a,(hl)
    call sfMod
    ld (hl),a
    call sfNext
    jr nz,sfMonomial
    ld a,(sfLead)
    or a
    jr z,sfNoPivot
    ld c,0
    ld a,0
    ld (sfY),a
sfEvalNext:
    ld a,(sfLead)
    ld b,a
    ld e,a
    ld d,0
    ld hl,sfCoefs
    add hl,de
    ld a,(hl)
sfHorner:
    dec hl
    push hl
    call sfMul
    pop hl
    add a,(hl)
    call sfMod
    djnz sfHorner
    ld hl,(sfPtr)
    or a
    ld a,0
    jr nz,sfEvalWrite
    inc a
    ld (sfY),a
sfEvalWrite:
    ld (hl),a
    inc hl
    ld (sfPtr),hl
    inc c
    ld a,c
    cp 17
    jr c,sfEvalNext
    pop hl
    ld a,(sfY)
    or a
    scf
    ret z
    ld a,(sfPass)
    inc a
    cp 5
    jp c,sfSample
    or a
    ret
sfNoPivot:
    pop hl
    scf
    ret
; Section roots r0,r1,r2 yield a=r0-r1, b=r0-r2 and
; c=-r0-2a-5b for the normalized factor T+aU+bV+c.
sfSamples: .db 2,5,3,5,2,6,4,8,6,1
sfReconstruct:
    xor a
sfR0:
    ld (sfFirstRoot),a
    ld hl,sfMasks
    call sfHasRoot
    jp z,sfNextR0
    xor a
sfR1:
    ld (sfFirstRoot+1),a
    ld hl,sfMasks+17
    call sfHasRoot
    jr z,sfNextR1
    ld a,(sfFirstRoot)
    sub e
    call sfModNeg
    ld (sfAlpha),a
    ld c,a
    ld a,(sfPivot)
    cp 2
    jr nz,sfDoB
    ld a,c
    or a
    jr nz,sfNextR1
sfDoB:
    xor a
sfR2:
    ld (sfFirstRoot+2),a
    ld hl,sfMasks+34
    call sfHasRoot
    jr z,sfNextR2
    ld a,(sfFirstRoot)
    sub e
    call sfModNeg
    ld (sfBeta),a
    ld c,a
    ld a,(sfPivot)
    or a
    jr z,sfVerify
    ld a,c
    or a
    jr nz,sfNextR2
sfVerify:
    ld b,2
    ld c,3
    call sfPredict
    ld hl,sfMasks+51
    call sfHasRoot
    jr z,sfNextR2
    ld b,4
    ld c,13
    call sfPredict
    ld hl,sfMasks+68
    call sfHasRoot
    jr z,sfNextR2
    call sfSave
    ld a,(spFcount)
    cp spFmax
    ret nc
sfNextR2:
    ld a,(sfFirstRoot+2)
    inc a
    cp 17
    jr c,sfR2
sfNextR1:
    ld a,(sfFirstRoot+1)
    inc a
    cp 17
    jp c,sfR1
sfNextR0:
    ld a,(sfFirstRoot)
    inc a
    cp 17
    jp c,sfR0
    ret
sfHasRoot:
    ld e,a
    ld d,0
    add hl,de
    ld a,(hl)
    or a
    ret
sfPredict:
    ld a,(sfBeta)
    call sfMul
    push af
    ld c,b
    ld a,(sfAlpha)
    call sfMul
    ld e,a
    pop af
    add a,e
    call sfMod
    ld e,a
    ld a,(sfFirstRoot)
    sub e
    jp sfModNeg
sfSave:
    ld a,(spFcount)
    ld e,a
    ld d,0
    ld hl,spFactors
    add hl,de
    add hl,de
    add hl,de
    add hl,de
    add hl,de
    add hl,de
    add hl,de
    add hl,de
    push hl
    ld a,(sfFirstRoot)
    ld b,a
    ld c,2
    ld a,(sfAlpha)
    call sfMul
    add a,b
    call sfMod
    ld b,a
    ld c,5
    ld a,(sfBeta)
    call sfMul
    add a,b
    call sfMod
    neg
    call sfModNeg
    ld e,a
    ld a,(sfAlpha)
    ld c,a
    ld a,(sfBeta)
    ld d,a
    ld b,1
    ld a,(sfPivot)
    or a
    jr z,sfStored
sfRotate:
    ld h,d
    ld d,c
    ld c,b
    ld b,h
    dec a
    jr nz,sfRotate
sfStored:
    pop hl
    ld a,(sfMask)
    or a
    jr nz,sfKeepY
    ld a,b
    or a
    ret nz
sfKeepY:
    ld a,(sfMask+1)
    or a
    jr nz,sfKeepA
    ld a,c
    or a
    ret nz
sfKeepA:
    ld a,(sfMask+2)
    or a
    jr nz,sfKeepConstant
    ld a,d
    or a
    ret nz
sfKeepConstant:
    ld a,(sfMixed)
    or a
    jr nz,sfKeepAll
    ld a,e
    or a
    ret nz
sfKeepAll:
    ld (hl),b
    inc hl
    ld (hl),c
    inc hl
    ld (hl),d
    inc hl
    ld (hl),e
    inc hl
    ld (hl),0
    inc hl
    ex de,hl
    ld hl,spScale
    ld bc,3
    ldir
    ld hl,spFcount
    inc (hl)
    ret
#include "fractions.inc"
