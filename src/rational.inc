; Exact Q[X]. Work on copies because the original domain and the
; reduced operands must survive every card, including overflow.
qN = lcd+300
qD = qN+18
qHole = qD+18
qA = qHole+18
qB = qA+18
qZ = qB+18
qRem = poly+36
qMul = poly+54
qTerm = poly+72
qDiv = poly+90
qDeg = qZ+18
qRun:
    ld hl,poly
    ld de,qN
    ld bc,36
    ldir
    ld hl,qPrepare
    call protect
    jr nc,qReady
    ; Euclidean cancellation can overflow even for a harmless input.
    ; Preserve domain errors. Otherwise rebuild the original DAG and
    ; compute its cards without assuming a cancelled fraction.
    ld de,errDiv
    or a
    sbc hl,de
    add hl,de
    jp z,parseError
    ld a,86
    ld (nextBank),a
    jp doneEngine
qReady:
    ld hl,qSet
    jp showCards
qSet: .dw qValue,qRoots,qDerivative,qIntegral
qCopy:
    ld bc,psize
    ldir
    ret
qLoad:
    ld de,poly
    ld ix,poly
    jr qCopy
qLoadN:
    ld hl,qN
    jr qLoad
qLoadD:
    ld hl,qD
    jr qLoad
qSave:
    ld hl,poly
    jr qCopy

; Divide *HL by *DE. Return quotient in poly, remainder in qRem.
qDivide:
    push de
    ld de,qRem
    call qCopy
    pop hl
    ld de,qDiv
    call qCopy
    ld ix,poly
    call initPoly
    ld ix,qDiv
    call degree
    cp 255
    jp z,badDiv
    ld (qDeg),a
qDivideNext:
    ld ix,qRem
    call degree
    cp 255
    ret z
    ld hl,qDeg
    sub (hl)
    ret c
    push af
    add a,(hl)
    call qCoef
    ld de,(qDiv+16)
    call mul16
    push hl
    ld ix,qDiv
    ld a,(qDeg)
    call qCoef
    ld de,(qRem+16)
    call mul16
    ex de,hl
    pop hl
    call signDen
    call reduce
    pop af
    push af
    push hl
    push de
    ld ix,qTerm
    call initPoly
    pop hl
    ld (qTerm+16),hl
    pop de
    pop af
    add a,a
    ld l,a
    ld h,0
    ld bc,qTerm
    add hl,bc
    ld (hl),e
    inc hl
    ld (hl),d
    ld hl,qTerm
    ld de,poly+18
    call qCopy
    ld ix,poly+18
    call addPoly
    ld hl,qDiv
    ld de,qMul
    call qCopy
    ld ix,qTerm
    call multiply
    call negPoly
    call addPoly
    jp qDivideNext
qCoef:
    push ix
    pop hl
    add a,a
    ld e,a
    ld d,0
    add hl,de
    ld a,(hl)
    inc hl
    ld h,(hl)
    ld l,a
    ret
; Replace a nonzero polynomial by its primitive integer associate.
; normalize with denominator zero computes just the content of the
; numerator, returned in DE. Set its denominator to one afterwards.
qPrimitive:
    ld (ix+16),0
    ld (ix+17),0
    call normalize
    ld (ix+16),1
    call degree
    call qCoef
    bit 7,h
    ret z
    jp negPoly
; Euclid: reducing content on every step avoids coefficient swell.
qGcd:
    push de
    ld de,qA
    call qCopy
    pop hl
    ld de,qB
    call qCopy
qGcdNext:
    ld ix,qB
    call degree
    cp 255
    jr z,qGcdDone
    or a
    jr nz,qGcdStep
    ld ix,qA
    call initPoly
    ld (ix+0),1
    ret
qGcdStep:
    call qPrimitive
    ld hl,qA
    ld de,qB
    call qDivide
    ld hl,qB
    ld de,qA
    call qCopy
    ld hl,qRem
    ld de,qB
    call qCopy
    jr qGcdNext
qGcdDone:
    ld ix,qA
    jp qPrimitive
qPrepare:
    ld hl,qN
    ld de,qD
    call qGcd
    ld hl,qA
    ld de,qHole
    call qCopy
    ld ix,qHole
    call degree
    or a
    jr z,qAdjust
    ld hl,qN
    ld de,qHole
    call qDivide
    ld de,qN
    call qSave
    ld hl,qD
    ld de,qHole
    call qDivide
    ld de,qD
    call qSave
qAdjust:
    ; Integer primitive denominator with positive leading term. Divide
    ; numerator by the signed rational content of the old denominator.
    ld ix,qD
    call degree
    call qCoef
    push hl
    ld hl,(qD+16)
    push hl
    ld (ix+16),0
    ld (ix+17),0
    call normalize
    ld (ix+16),1
    pop hl
    pop bc
    bit 7,b
    jr z,qPosD
    call negPolyPreserve
    call negative
qPosD:
    call reduce
    push hl
    push de
    call qLoadN
    ld ix,poly+18
    call initPoly
    pop hl
    ld (poly+34),hl
    pop hl
    ld (poly+18),hl
    call multiply
    ld de,qN
    jp qSave
negPolyPreserve:
    push hl
    push de
    call negPoly
    pop de
    pop hl
    ret
qDegD:
    ld ix,qD
    call degree
    or a
    ret
qValue:
    call qLoadN
    call qDegD
    jr z,qPlain
    call qFraction
    jr qDomain
qPlain:
    call original
qDomain:
    ld ix,qHole
    call degree
    or a
    ret z
    cp 1
    jr nz,qDomainPoly
    ld hl,qHoleText
    call puts
    ld hl,(qHole)
    call negative
    ld de,(qHole+2)
    jp frac
qHoleText: .db "  X!=",0
qDomainPoly:
    ld a,' '
    call put
    call put
    ld hl,qHole
    call qLoad
    call original
    ld hl,qNotZero
    jp puts
qNotZero: .db "!=0",0
qFraction:
    ld ix,poly
    call degree
    or a
    jr nz,qParenN
    ld hl,(poly+16)
    dec hl
    ld a,h
    or l
    jr nz,qParenN
    call original
    jr qFractionD
qParenN:
    call bracket
    call original
    call endBracket
qFractionD:
    call slash
    call qLoadD
    jp parens
qRoots:
    call qLoadN
    call degree
    cp 255
    jr nz,qCheckHole
    call allRoots
    jp qDomain
qCheckHole:
    ld ix,qHole
    call degree
    or a
    jp z,roots
    ld de,qZ
    call qSave
qStrip:
    ld hl,qZ
    ld de,qHole
    call qGcd
    ld ix,qA
    call degree
    or a
    jr z,qStripped
    ld hl,qZ
    ld de,qA
    call qDivide
    ld de,qZ
    call qSave
    jr qStrip
qStripped:
    ld hl,qZ
    call qLoad
    jp roots
qDerivative:
    call qLoadN
    call qDegD
    jp z,derivative
    call differentiate
    ld hl,qD
    call qRight
    ld de,qZ
    call qSave
    call qLoadD
    call differentiate
    ld hl,qN
    call qRight
    call negPoly
    ld hl,qZ
    ld de,poly+18
    call qCopy
    ld ix,poly+18
    call addPoly
    call qFraction
    ld hl,fSquare
    jp puts
qRight:
    ld de,poly+18
    call qCopy
    ld ix,poly+18
    jp multiply
