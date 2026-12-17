; HL,DE input polynomials, BC separate product destination.
rpMultiply:
    call rpIndex
    ld h,b
    ld l,c
    call rpClear
    ld hl,(rpLeft)
    call rpDegree
    ret m
    ld (rpTop),a
    ld hl,(rpRight)
    call rpDegree
    ret m
    ld (rpMax),a
    ld hl,rpTop
    add a,(hl)
    cp rpCount
    jp nc,tooBig
    xor a
rpMulRow:
    ld (rpI),a
    ld hl,(rpLeft)
    call rpFetch
    ld a,h
    or l
    jr z,rpMulNext
    ld (rpValue),hl
    ld (rpValue+2),de
    xor a
rpMulCol:
    ld (rpJ),a
    ld hl,(rpRight)
    call rpFetch
    ld a,h
    or l
    jr z,rpMulSkip
    call fKeep
    ld hl,(rpValue)
    ld de,(rpValue+2)
    call fTimes
    call fKeep
    ld a,(rpI)
    ld hl,rpJ
    add a,(hl)
    push af
    ld hl,(rpOut)
    call rpFetch
    call fPlus
    pop af
    call rpToOut
rpMulSkip:
    ld a,(rpJ)
    ld hl,rpMax
    cp (hl)
    jr z,rpMulNext
    inc a
    jr rpMulCol
rpMulNext:
    ld a,(rpI)
    ld hl,rpTop
    cp (hl)
    ret z
    inc a
    jr rpMulRow
; A is '+' or '-'. A result may alias either input.
rpLinear:
    ld (rpSign),a
    call rpIndex
    xor a
rpLinearTerm:
    ld (rpI),a
    ld hl,(rpLeft)
    call rpFetch
    call fKeep
    ld a,(rpI)
    ld hl,(rpRight)
    call rpFetch
    ld a,(rpSign)
    cp '-'
    call z,negative
    call fPlus
    ld a,(rpI)
    call rpToOut
    ld a,(rpI)
    inc a
    cp rpCount
    jr c,rpLinearTerm
    ret
; Multiply polynomial at BC by a fraction in HL/DE in place.
rpScale:
    ld (rpValue),hl
    ld (rpValue+2),de
    ld (rpLeft),bc
    ld (rpOut),bc
    xor a
rpScaleTerm:
    ld (rpI),a
    ld hl,(rpLeft)
    call rpFetch
    ld a,h
    or l
    jr z,rpScaleSkip
    call fKeep
    ld hl,(rpValue)
    ld de,(rpValue+2)
    call fTimes
    ld a,(rpI)
    call rpToOut
rpScaleSkip:
    ld a,(rpI)
    inc a
    cp rpCount
    jr c,rpScaleTerm
    ret
rpMonic:
    push hl
    call rpDegree
    jp m,rpMonicZero
    pop hl
    push hl
    call rpFetch
    call rpRecip
    pop bc
    jp rpScale
rpMonicZero:
    pop hl
    ret
; Exact Euclidean division. rpQ and rpR cannot be source vectors.
rpDivide:
    ld (rpRight),de
    ld de,rpR
    call rpMove
    ld hl,rpQ
    call rpClear
    ld hl,(rpRight)
    call rpDegree
    jp m,badDiv
    ld (rpMax),a
    ld hl,(rpRight)
    call rpFetch
    call rpRecip
    ld (rpArg),hl
    ld (rpArg+2),de
rpDivNext:
    ld hl,rpR
    call rpDegree
    ret m
    ld hl,rpMax
    cp (hl)
    ret c
    ld (rpTop),a
    sub (hl)
    ld (rpShift),a
    ld a,(rpTop)
    ld hl,rpR
    call rpFetch
    call fKeep
    ld hl,(rpArg)
    ld de,(rpArg+2)
    call fTimes
    ld (rpValue),hl
    ld (rpValue+2),de
    ld bc,rpQ
    ld (rpOut),bc
    ld a,(rpShift)
    call rpToOut
    ld bc,rpR
    ld (rpOut),bc
    xor a
rpDivTerm:
    ld (rpI),a
    ld hl,(rpRight)
    call rpFetch
    ld a,h
    or l
    jr z,rpDivSkip
    call fKeep
    ld hl,(rpValue)
    ld de,(rpValue+2)
    call fTimes
    call negative
    call fKeep
    ld a,(rpShift)
    ld hl,rpI
    add a,(hl)
    push af
    ld hl,rpR
    call rpFetch
    call fPlus
    pop af
    call rpToOut
rpDivSkip:
    ld a,(rpI)
    ld hl,rpMax
    cp (hl)
    jp z,rpDivNext
    inc a
    jr rpDivTerm
; Monic gcd of HL and DE. Keeps both originals, returns rpG.
rpGCD:
    push de
    ld de,rpG
    call rpMove
    pop hl
    ld de,rpH
    call rpMove
rpEuclid:
    ld hl,rpH
    call rpDegree
    jp m,rpGcdDone
#ifdef NORMALIZE_GCD
    ld hl,rpH
    call rpMonic
#endif
    ld hl,rpG
    ld de,rpH
    call rpDivide
    ld hl,rpH
    ld de,rpG
    call rpMove
    ld hl,rpR
    ld de,rpH
    call rpMove
    jr rpEuclid
rpGcdDone:
    ld hl,rpG
    jp rpMonic
