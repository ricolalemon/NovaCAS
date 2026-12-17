; Try combining each endpoint. On coefficient overflow restore
; the accumulator and emit the individual exact terms instead.
rsTryGroup:
    ld hl,rsDoGroup
    ld a,(rsSide)
    add a,2
    jr rsTry
rsDoGroup:
    ld a,(rsSide)
    or a
    ld hl,rsLowGroup
    jp z,rsForGroups
    ld hl,rsHighGroup
    jp rsForGroups
rsTryTerms:
    ld hl,rsDoTerms
    ld a,(rsSide)
    jr rsTry
rsDoTerms:
    ld hl,rsEvaluate
    jp rsForTerms
rsTry:
    push af
    ld de,(rsY)
    ld (rsBackup),de
    ld de,(rsY+2)
    ld (rsBackup+2),de
    ld de,(catchsp)
    push de
    ld de,(catchpc)
    push de
    ld de,(hint)
    push de
    call protect
    pop de
    ld (hint),de
    pop de
    ld (catchpc),de
    pop de
    ld (catchsp),de
    pop bc
    ret nc
    ld de,errDiv
    or a
    sbc hl,de
    jp z,badDiv
    ld hl,(rsBackup)
    ld (rsY),hl
    ld hl,(rsBackup+2)
    ld (rsY+2),hl
    ld e,b
    ld d,0
    ld hl,rsDefer
    add hl,de
    ld (hl),1
    ret
rsEmitDeferred:
    xor a
    ld (rsSymbol),a
    ld (rsSide),a
    ld hl,(sqIndex)
    ld (rsBound),hl
    ld a,(rsDefer)
    or a
    ld hl,rsWriteTerm
    call nz,rsForTerms
    ld a,(rsDefer+2)
    or a
    ld hl,rsDeferredGroup
    call nz,rsForGroups
    ld a,1
    ld (rsSide),a
    ld hl,(sqStop)
    ld (rsBound),hl
    ld a,(rsDefer+1)
    or a
    ld hl,rsWriteTerm
    call nz,rsForTerms
    ld a,(rsDefer+3)
    or a
    ret z
    ld hl,rsDeferredGroup
    jp rsForGroups
rsAddBound:
    call fKeep
    ld hl,(rsBound)
    ld de,1
    jp fPlus
rsBlockNumber:
    call rsAddBound
    ld a,h
    or l
    jp z,badDiv
    bit 7,h
    jr nz,rsBlockFraction
    ld a,d
    or a
    jr nz,rsBlockFraction
    ld a,e
    dec a
    jp z,number
rsBlockFraction:
    call bracket
    call frac
    jp endBracket
rsOffsetNumber:
    call rsAddBound
    jp frac

; Finite negative intervals are reflected before evaluating an
; endpoint. Formal negative harmonic numbers and factorials have
; poles even when the original quotient/difference is regular.
; F(n)=(-1)^(n+1)/(-n-1)! obeys F(n)/F(n-1)=n on n<0.
rsDeferredGroup:
    call rsLast
    call rsAddBound
    dec de
    ld a,d
    or e
    jp nz,rsDNoninteger
    bit 7,h
    jr z,rsDPositive
    call negative
    dec hl
    ld a,(opID)
    or a
    jr nz,rsDNegativeFactorial
    ld a,(rsK)
    and 1
    jr nz,rsDPositive
    call rsFlip
    jr rsDPositive
rsDNegativeFactorial:
    call rsFlip
    bit 0,l
    jr z,rsDPositive
    ld a,(rsC)
    and 1
    jr z,rsDPositive
    push hl
    call rsDot
    ld hl,rsMinusOne
    call puts
    pop hl
rsDPositive:
    ld a,h
    or l
    ret z
    ld (rsBoundValue),hl
    ld a,(opID)
    or a
    jr nz,rsDFact
    ld hl,(rsC)
    ld de,(rsC+2)
    ld a,(rsSide)
    or a
    call z,negative
    call rsMagnitude
rsDHarmonic:
    ld hl,rsHarmonic
    call puts
    ld hl,(rsBoundValue)
    call number
    jp rsHOrder
rsDFact:
    ld a,(rsSide)
    or a
    ld a,(rsC)
    jr nz,rsDFSign
    neg
rsDFSign:
    call rsPrefix
    push af
    ld hl,(rsBoundValue)
    call number
    jp rsFPost
rsFlip:
    push hl
    ld hl,(rsC)
    call negative
    ld (rsC),hl
    pop hl
    ret
rsMinusOne: .db "(-1)",0
rsBoundValue = lcd+492

; n=m-1/2. The increment on a half-integer lattice is represented
; by the odd part 2^k H(2m,k) - H(m,k), with the same reflection
; rule as above. The logarithmic tail has its own 2 ln(2) term.
rsDNoninteger:
    dec de
    ld a,d
    or e
    jp nz,rsUnsupported
    ld a,(opID)
    or a
    jp nz,rsUnsupported
    ld de,1
    call add16
    bit 7,h
    jr z,rsHalfPositive
    call negative
    ld a,(rsK)
    bit 0,a
    call z,rsFlip
rsHalfPositive:
    ld a,h
    or l
    ret z
    ld (rsBoundValue),hl
    ld a,(rsK)
    ld b,a
    ld hl,1
rsHalfPower:
    add hl,hl
    djnz rsHalfPower
    bit 7,h
    jp nz,tooBig
    ld de,1
    call fKeep
    ld hl,(rsC)
    ld de,(rsC+2)
    call fTimes
    ld a,(rsSide)
    or a
    call z,negative
    call rsMagnitude
    call rsDHarmonic
    ld hl,(rsC)
    ld de,(rsC+2)
    ld a,(rsSide)
    or a
    call nz,negative
    call rsMagnitude
    ld hl,(rsBoundValue)
    srl h
    rr l
    ld (rsBoundValue),hl
    jp rsDHarmonic
