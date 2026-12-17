; Exact simplification of real or imaginary square roots of rationals.
qConstant:
    ld hl,qConstSet
    jp showCards
qConstSet: .dw qRadValue,qConstRoots,qConstD,qConstI
qConstRoots:
    ld hl,(poly)
    ld a,h
    or l
    jp z,allRoots
    jp noRoots
qConstD:
    ld a,'0'
    jp put
qConstI:
    ld hl,(poly)
    ld a,h
    or l
    jr z,qOnlyC
    call qRadValue
    ld a,'*'
    call put
    call symbolX
    jp qPlusC
qOnlyC:
    ld a,'C'
    jp put
qRadValue:
    ld hl,(poly)
    ld a,h
    or l
    jp z,qConstD
    call absolute
    call splitSquare
    ld hl,(rad)
    push hl
    ld hl,(outside)
    push hl
    ld hl,(poly+16)
    call splitSquare
    ld hl,(outside)
    ld de,(rad)
    call mul16
    ld (den),hl
    pop bc
    pop hl
    ld de,(rad)
    call mul16
    ld (rad),hl
    ld h,b
    ld l,c
    ld de,(den)
    call reduce
    ld (den),de
    push hl
    ld hl,(rad)
    dec hl
    ld a,h
    or l
    pop hl
    jr nz,qConstSurd
    ld a,(poly+1)
    bit 7,a
    jp z,frac
    call magnitude
    jr qImag
qConstSurd:
    call magnitude
    ld a,'$'
    call put
    ld hl,(rad)
    call number
    ld a,(poly+1)
    bit 7,a
    jp z,chainDen
qImag:
    ld a,'&'
    call put
    jp chainDen

; For X^4+bX^3+cX^2+dX+e try (X^2+pX+q)(X^2+rX+s).
; Enumerate q|e with |q|<=sqrt(|e|); r=b-p and (s-q)p=d-bq.
; When q=s solve p+r=b, pr=c-2q. Verify all coefficients.
q4P = qA+2
q4Q = qA
q4R = qB+2
q4S = qB
q4Run:
    ld hl,q4Find
    call protect
    jr c,q4Miss
    ld a,(special)
    cp 13
    jp z,detailsStart
    xor a
    ld (special),a
    ld hl,q4Cards
    jp showCards
q4Miss:
    ld a,(special)
    ld b,a
    xor a
    ld (special),a
    ld a,b
    cp 13
    jp z,detailsStart
    jp polynomialCards
q4Cards: .dw original,q4Roots,derivative,integral
q4Find:
    ld ix,qA
    call initPoly
    ld (ix+4),1
    ld ix,qB
    call initPoly
    ld (ix+4),1
    ld hl,1
q4Next:
    ld (q4Q),hl
    call absolute
    ex de,hl
    ld hl,(poly)
    call absolute
    call divide
    or a
    sbc hl,de
    jp c,qUnsolved
    add hl,de
    ld a,b
    or c
    jr nz,q4Skip
    ld a,(poly+1)
    ld de,q4Q+1
    ld b,a
    ld a,(de)
    xor b
    call m,negative
    ld (q4S),hl
    ld de,(q4Q)
    or a
    sbc hl,de
    push hl
    ld hl,(poly+6)
    call mul16
    call negative
    ld de,(poly+2)
    call add16
    pop de
    ld a,d
    or e
    jr z,q4Equal
    call signDen
    call reduce
    dec de
    ld a,d
    or e
    jr nz,q4Skip
q4Check:
    ld (q4P),hl
    call negative
    ld de,(poly+6)
    call add16
    ld (q4R),hl
    ld de,(q4P)
    call mul16
    ld de,(q4Q)
    call add16
    ld de,(q4S)
    call add16
    ld de,(poly+4)
    or a
    sbc hl,de
    ret z
q4Skip:
    ld hl,(q4Q)
    call negative
    bit 7,h
    jp nz,q4Next
    inc hl
    jp q4Next
q4Equal:
    ld a,h
    or l
    jr nz,q4Skip
    ld hl,(poly+4)
    call negative
    ld de,(q4Q)
    call add16
    call add16
    ld de,4
    call mul16
    push hl
    ld hl,(poly+6)
    ld d,h
    ld e,l
    call mul16
    pop de
    call add16
    bit 7,h
    jr nz,q4Skip
    ld a,h
    or l
    jr z,q4Half
    call splitSquare
    ld hl,(rad)
    dec hl
    ld a,h
    or l
    jr nz,q4Skip
    ld hl,(outside)
q4Half:
    ld de,(poly+6)
    call add16
    bit 0,l
    jr nz,q4Skip
    sra h
    rr l
    jp q4Check
q4Factor:
    xor a
    ld (special),a
    ld hl,1
    ld de,(poly+16)
    call fracIfScaled
    ld a,1
    jr q4Both
fracIfScaled:
    dec de
    ld a,d
    or e
    ret z
    inc de
    call frac
    ld a,'*'
    jp put
q4Roots:
    xor a
q4Both:
    ld (factoring),a
    ld hl,qA
    call q4One
    ld a,(factoring)
    or a
    jr nz,q4Last
    ld a,','
    call put
q4Last:
    ld hl,qB
q4One:
    ld de,poly+18
    call qCopy
    jp rootsWork
