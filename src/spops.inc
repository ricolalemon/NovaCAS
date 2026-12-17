; The insertion routine keeps a sparse vector sorted. The destination
; occupies [spOut,IX). spStop is the last permissible new term address.
spRoom:
    push ix
    pop hl
    ld de,(spStop)
    or a
    sbc hl,de
    ret c
    ret z
spSpace:
    ld hl,spFull
    ld de,result
    ld bc,11
    ldir
    ld hl,result
    jp spSpaceRaise
spFull: .db "TERM LIMIT",0
spSpaceRaise:
    jp problem
spCopy:
    ld a,b
    or c
    ret z
    ldir
    ret
spAcc:
    ld hl,(spNum)
    ld a,h
    or l
    ret z
    ld hl,(spOut)
    ld (spAt),ix
spFind:
    ld de,(spAt)
    ld a,h
    cp d
    jr nz,spCompare
    ld a,l
    cp e
    jr z,spPlace
spCompare:
    push hl
    ld de,spTmp
    ld b,3
spLex:
    ld a,(de)
    cp (hl)
    jr nz,spUnequal
    inc de
    inc hl
    djnz spLex
    ld e,(hl)
    inc hl
    ld d,(hl)
    ld (fLeft),de
    inc hl
    ld e,(hl)
    inc hl
    ld d,(hl)
    ld (fBelow),de
    ld hl,(spNum)
    ld de,(spDen)
    call fPlus
    ld a,h
    or l
    jr z,spRemove
    ex (sp),hl
    ld bc,3
    add hl,bc
    pop bc
    ld (hl),c
    inc hl
    ld (hl),b
    inc hl
    ld (hl),e
    inc hl
    ld (hl),d
    ret
spUnequal:
    pop hl
    jr nc,spPlace
    ld de,spStep
    add hl,de
    jr spFind
spRemove:
    pop de
    ld hl,7
    add hl,de
    push hl
    ex de,hl
    ld hl,(spAt)
    or a
    sbc hl,de
    ld c,l
    ld b,h
    pop hl
    ld de,-7
    add ix,de
    add hl,de
    ex de,hl
    ld hl,7
    add hl,de
    jp spCopy
spPlace:
    push hl
    call spRoom
    pop de
    push de
    ld hl,(spAt)
    or a
    sbc hl,de
    jr z,spInsert
    ld b,h
    ld c,l
    ld hl,(spAt)
    dec hl
    ld de,7
    add hl,de
    ex de,hl
    ld hl,(spAt)
    dec hl
    lddr
spInsert:
    pop de
    ld hl,spTmp
    ld bc,7
    ldir
    ld de,7
    add ix,de
    ret
spLoad:
    ld de,spTmp
    ld bc,7
    ldir
    ret
#ifndef SP_ACC_ONLY
spNextL:
    ld hl,(spWalk)
    ld de,7
    add hl,de
    ld (spWalk),hl
    ret
spNextR:
    ld hl,(spOther)
    ld de,7
    add hl,de
    ld (spOther),hl
    ret
spCommit:
    push ix
    pop hl
    ld de,(spOut)
    or a
    sbc hl,de
    ld b,h
    ld c,l
    ld hl,(spOut)
    ld de,(spDest)
    call spCopy
    push de
    pop ix
    ret
spSum:
    ld (spKind),a
    ld (spOut),ix
    ld hl,(spL)
    ld (spWalk),hl
spSumNext:
    ld de,(spE)
    or a
    sbc hl,de
    jr z,spCommit
    ld hl,(spWalk)
    ld de,(spR)
    or a
    sbc hl,de
    push af
    ld hl,(spWalk)
    call spLoad
    pop af
    jr c,spSumAdd
    ld a,(spKind)
    cp '-'
    jr nz,spSumAdd
    ld hl,(spNum)
    call negative
    ld (spNum),hl
spSumAdd:
    call spAcc
    call spNextL
    jr spSumNext
spProduct:
    ld (spOut),ix
    ld hl,(spL)
    ld (spWalk),hl
spProdNext:
    ld de,(spR)
    or a
    sbc hl,de
    jr z,spCommit
    ld (spOther),de
    ex de,hl
spProdInner:
    ld de,(spE)
    or a
    sbc hl,de
    jr z,spProdAdvance
    ld hl,(spWalk)
    ld de,(spOther)
    call spTermMul
    call spAcc
    call spNextR
    jr spProdInner
spProdAdvance:
    call spNextL
    jr spProdNext
spTermMul:
    ld bc,spTmp
    call spVarSum
    call spVarSum
    call spVarSum
    push de
    call spPair
    call fKeep
    pop hl
    call spPair
    call fTimes
spRecord:
    ld (spNum),hl
    ld (spDen),de
    ret
spVarSum:
    ld a,(de)
    add a,(hl)
    jp m,tooBig
    ld (bc),a
    inc hl
    inc de
    inc bc
    ret
spPair:
    ld c,(hl)
    inc hl
    ld b,(hl)
    inc hl
    ld e,(hl)
    inc hl
    ld d,(hl)
    ld h,b
    ld l,c
    ret

#ifndef GB_MODE
; Divide by one nonzero polynomial. Reduce the first divisible monomial
; at every step. Skipped monomials already belong to the remainder.
; The leading monomial strictly decreases after each subtraction.
spDivide:
    ld hl,(spL)
    ld de,(spR)
    ex de,hl
    or a
    sbc hl,de
    ld bc,596
    or a
    sbc hl,bc
    jp nc,spSpace
    add hl,bc
    ld b,h
    ld c,l
    ex de,hl
    ld de,result
    call spCopy
    ld (spREnd),de
    ld hl,(spE)
    ld (spQEnd),hl
    ld a,120
    ld (spSteps),a
spDivNext:
    ld hl,result
spCandidate:
    ld de,(spREnd)
    or a
    sbc hl,de
    jp z,spDivDone
    add hl,de
    push hl
    ld de,(spR)
    ld bc,spQuot
    call spDiff
    jr c,spSkipTerm
    call spDiff
    jr c,spSkipTerm
    call spDiff
    jr nc,spCanUse
spSkipTerm:
    pop hl
    ld de,7
    add hl,de
    jr spCandidate
spCanUse:
    pop bc
    push de
    call spPair
    call fKeep
    pop hl
    call spPair
    bit 7,h
    jr z,spRatio
    call negative
    ex de,hl
    call negative
    ex de,hl
spRatio:
    ex de,hl
    call fTimes
    ld (spQuot+3),hl
    ld (spQuot+5),de
    ld hl,spQuot
    call spLoad
    ld hl,(spE)
    ld (spOut),hl
    ld hl,spCeil-7
    ld (spStop),hl
    ld ix,(spQEnd)
    call spAcc
    ld (spQEnd),ix
    ld ix,(spREnd)
    ld hl,result
    ld (spOut),hl
    ld hl,endout-7
    ld (spStop),hl
    ld hl,(spR)
    ld (spOther),hl
spReduce:
    ld de,spQuot
    call spTermMul
    ld hl,(spNum)
    call negative
    ld (spNum),hl
    call spAcc
    call spNextR
    ld de,(spE)
    or a
    sbc hl,de
    add hl,de
    jr nz,spReduce
    ld (spREnd),ix
    ld hl,spSteps
    dec (hl)
    jp nz,spDivNext
    jp spSpace
spDivDone:
    ld hl,(spREnd)
    ld de,result
    or a
    sbc hl,de
    ld (spRest),hl
#ifdef TRIAL_DIVISION
    ld a,h
    or l
    ret nz
#endif
    ld hl,spCeil-7
    ld (spStop),hl
    ld hl,(spE)
    ld (spOut),hl
    ld ix,(spQEnd)
    jp spCommit
#endif
spDiff:
    ld a,(de)
    ld (bc),a
    ld a,(hl)
    push hl
    ld h,b
    ld l,c
    sub (hl)
    ld (hl),a
    pop hl
    inc hl
    inc de
    inc bc
    ret

#endif
