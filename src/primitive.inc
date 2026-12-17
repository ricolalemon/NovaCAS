; Integral of Q + R/D. Remove a multiple of D'/D and complete the
; square exactly. Also handle simple integer poles of higher degrees.
qSeen = qDeg+1
qTwice = qDeg+2
qDelta = qDeg+4
qH = qDeg+6
qScale = qDeg+8
qIntegral:
    call qDegD
    cp 3
    jr c,qOld
    ld a,84
    ld (nextBank),a
    jp doneEngine
qOld:
    call qLoadN
    call qDegD
    jp z,integral
    ld hl,qN
    ld de,qD
    call qDivide
    ld ix,poly
    call degree
    cp 255
    ld a,0
    jr z,qProper
    call integral
    ; Remove the trailing +C even when it straddles a screen row.
    call qBack
    call qBack
    ld a,1
qProper:
    ld (qSeen),a
qPartial:
    call qDegD
    cp 1
    jr z,qLinear
    cp 2
    jp z,qQuadratic
    ; For any degree, test R=kD' by exact polynomial division.
    ld hl,qRem
    ld de,qN
    call qCopy
    call qLoadD
    call differentiate
    ld de,qZ
    call qSave
    ld hl,qN
    ld de,qZ
    call qDivide
    ld ix,qRem
    call degree
    cp 255
    jp nz,qTryPole
    ld hl,(poly)
    ld de,(poly+16)
    jr qLogEnd
qLinear:
    ld hl,(qRem+16)
    ld de,(qD+2)
    call mul16
    ex de,hl
    ld hl,(qRem)
qLogEnd:
    call qLog
qPlusC:
    call plusSign
    ld a,'C'
    jp put
qUnsolved:
    ld hl,unknown
    jp problem
qBack:
    ld hl,(outptr)
    dec hl
    ld (hl),' '
    ld (outptr),hl
    ld hl,col
    ld a,(hl)
    or a
    jr nz,qDec
    ld (hl),24
    inc hl
    dec (hl)
    dec hl
qDec:
    dec (hl)
    ret
qPrefix:
    call reduce
    bit 7,h
    jr nz,qPref
    ld a,(qSeen)
    or a
    call nz,plusSign
qPref:
    ld a,1
    ld (qSeen),a
    jp prefactor
qLog:
    ld a,h
    or l
    ret z
    call qPrefix
    ld hl,lnAbs
    call puts
    call qLoadD
    call original
    call endBracket
    call endBracket
    jp chainDen

; D=aX^2+bX+c and R=(mX+n)/d. k=m/(2ad),
; h=(2an-bm)/(2ad). Integral is k ln|D| + h integral(1/D).
qQuadratic:
    ld hl,(qD+4)
    ld de,2
    call mul16
    ld (qTwice),hl
    ld de,(qRem+16)
    call mul16
    ld (qScale),hl
    ex de,hl
    ld hl,(qRem+2)
    call qLog
    ld hl,(qD+2)
    ld de,(qRem+2)
    call mul16
    call negative
    push hl
    ld hl,(qTwice)
    ld de,(qRem)
    call mul16
    pop de
    call add16
    ld a,h
    or l
    jp z,qPlusC
    ld de,(qScale)
    call reduce
    ld (qH),hl
    ld (qScale),de
    ld hl,(qD+2)
    ld d,h
    ld e,l
    call mul16
    call negative
    push hl
    ld hl,(qTwice)
    ld de,(qD)
    call mul16
    ld d,h
    ld e,l
    call add16
    pop de
    call add16
    ld a,h
    or l
    jp z,qDouble
    ld (qDelta),hl
    call absolute
    call splitSquare
    ld hl,(qDelta)
    bit 7,h
    jr nz,qRealPair
    call qDoubleH
    call qRadPrefix
    ld hl,qAtan
    call puts
    ; With square discriminant, reduce the affine argument first.
    call qAffine
    ld hl,(rad)
    dec hl
    ld a,h
    or l
    jr nz,qArgRad
    ld hl,(outside)
    ld (poly+16),hl
    call normalize
    call original
    jr qArgEnd
qArgRad:
    call parens
    call slash
    call bracket
    call qRadical
    call endBracket
qArgEnd:
    call endBracket
    jr qFinish
qAtan: .db "ATAN(",0
qRealPair:
    ld hl,(qH)
    ld de,(qScale)
    call qRadPrefix
    ld hl,lnAbs
    call puts
    call qAffine
    call bracket
    call original
    call minus
    call qRadical
    call endBracket
    call slash
    call bracket
    call original
    call plusSign
    call qRadical
    call endBracket
    call endBracket
    call endBracket
qFinish:
    call chainDen
    jp qPlusC
qDouble:
    call qDoubleH
    call negative
    call reduce
    bit 7,h
    jr z,qDoublePos
    call minus
    call negative
    jr qDoubleNum
qDoublePos:
    ld a,(qSeen)
    or a
    call nz,plusSign
qDoubleNum:
    call frac
    call slash
    call qAffine
    call parens
    jp qPlusC
qDoubleH:
    ld hl,2
    ld de,(qScale)
    call reduce
    push de
    ld de,(qH)
    call mul16
    pop de
    ret
qAffine:
    ld ix,poly
    call initPoly
    ld hl,(qD+2)
    ld (poly),hl
    ld hl,(qTwice)
    ld (poly+2),hl
    ret
qRadPrefix:
    push de
    ld de,(outside)
    call reduce
    ex (sp),hl
    call mul16
    ex de,hl
    pop hl
    push hl
    ld hl,(rad)
    dec hl
    ld a,h
    or l
    pop hl
    jp z,qPrefix
    ; Put the radical after the transcendental, avoiding ambiguous
    ; implicit multiplication in the denominator.
    call qPrefix
    call qBareRad
    call slash
    ld hl,(rad)
    call number
    ld a,'*'
    jp put
qRadical:
    ld hl,(rad)
    dec hl
    ld a,h
    or l
    ld hl,(outside)
    jp z,number
    call magnitude
qBareRad:
    ld hl,fSqrt
    call puts
    ld hl,(rad)
    call number
    jp endBracket
qTryPole:
    ; Extract one simple integer pole r: k=R(r)/D1(r) with
    ; D1=D/(X-r). Then R1=(R-k*D1)/(X-r). Repeat on R1/D1.
    ld hl,qD
    ld de,poly+18
    call qCopy
    call qDegD
    ld (deg),a
    ld hl,1
    ld (divisor),hl
    ld hl,0
qTryNext:
    ld (num),hl
    call testRoot
    jr z,qTryResidue
qSkipPole:
    ld hl,(num)
    call negative
    bit 7,h
    jr nz,qTryNext
    inc hl
    ld a,l
    cp 17
    jr c,qTryNext
    jp qRepeated
qTryResidue:
    ld hl,temp
    ld de,qB
    call qCopy
    ld hl,1
    ld (qB+16),hl
    ld ix,qA
    call initPoly
    ld (ix+2),1
    ld hl,(num)
    call negative
    ld (qA),hl
    ld hl,qB
    ld de,qA
    call qDivide
    ld hl,(qRem)
    ld a,h
    or l
    jr nz,qSimple
    ld hl,qD
    ld de,poly+18
    call qCopy
    jr qSkipPole
qSimple:
    push hl
    ld hl,qN
    ld de,qA
    call qDivide
    pop de
    ld hl,(qRem+16)
    call mul16
    ex de,hl
    ld hl,(qRem)
    call signDen
    call reduce
    push hl
    push de
    ld hl,qA
    ld de,qD
    call qCopy
    pop de
    pop hl
    push hl
    push de
    call qLog
    ld hl,qB
    call qLoad
    ld ix,poly+18
    call initPoly
    pop hl
    ld (poly+34),hl
    pop hl
    ld (poly+18),hl
    call multiply
    call negPoly
    ld hl,qN
    ld de,poly+18
    call qCopy
    ld ix,poly+18
    call addPoly
    ld de,qZ
    call qSave
    ld hl,qZ
    ld de,qA
    call qDivide
    ld de,qRem
    call qSave
    ld hl,qB
    ld de,qD
    call qCopy
    jp qPartial

; A Hermite reduction step when D is the kth power of H of degree 1
; or 2. G=gcd(D,D'), H=D/G. Verify H^k=D before using the recurrence.
qK = qScale+2
qPowerLeft = qK+1
qRepeated:
    call qLoadD
    call differentiate
    ld de,qZ
    call qSave
    ld hl,qD
    ld de,qZ
    call qGcd
    ld ix,qA
    call degree
    or a
    jr nz,qWithGcd
    ; The remaining denominator has distinct roots.
    ld a,20
    ld (nextBank),a
    jp doneEngine
qWithGcd:
    ld hl,qD
    ld de,qA
    call qDivide
    ld ix,poly
    call degree
    or a
    jp z,qUnsolved
    cp 3
    jp nc,qUnsolved
    push af
    ld de,qB
    call qSave
    call qDegD
    pop bc
    dec b
    jr z,qLinearPow
    srl a
    jp c,qUnsolved
qLinearPow:
    dec a
    ld (qK),a
    ld (qPowerLeft),a
    ld hl,qA
    call qLoad
qPowCheck:
    ld de,qZ
    call qSave
    ld hl,qZ
    ld de,qB
    call qDivide
    ld ix,qRem
    call degree
    cp 255
    jp nz,qUnsolved
    ld hl,qPowerLeft
    dec (hl)
    jr nz,qPowCheck
    ld hl,qN
    ld de,qB
    call qDivide
    ld de,qZ
    call qSave
    ld hl,(qB+4)
    ld a,h
    or l
    jp nz,qQuadPow
    ld hl,(qB+2)
    ld de,(qRem+16)
    call mul16
    ld a,(qK)
    ld e,a
    ld d,0
    call mul16
    ex de,hl
    ld hl,(qRem)
    call negative
    call reduce
    push hl
    push de
    ld ix,poly
    call initPoly
    pop hl
    ld (poly+16),hl
    pop hl
    ld (poly),hl
    jr qPowPrint
qPowPrint:
    ld ix,poly
    call degree
    cp 255
    jr z,qPowEnd
    ld a,(qSeen)
    or a
    call nz,plusSign
    ld a,1
    ld (qSeen),a
    call parens
    call slash
    ld hl,qB
    call qLoad
    call parens
    ld a,(qK)
    cp 1
    jr z,qPowEnd
    ld a,'^'
    call put
    ld a,(qK)
    add a,'0'
    call put
qPowEnd:
    ld hl,qA
    ld de,qD
    call qCopy
    ld hl,qZ
    ld de,qRem
    call qCopy
    ld ix,qRem
    call degree
    cp 255
    jp z,qPlusC
    jp qPartial
qQuadPow:
    ; R=(mX+n)/d, u=2aX+b, delta=4ac-b^2, j=k-1.
    ; Rational contribution (h*u - m*delta)/(2ad*j*delta*H^j)
    ; and add h*(2j-1)/(d*j*delta) to the next numerator,
    ; h=2an-bm. This also works if delta is negative.
    ld hl,(qB+4)
    ld de,2
    call mul16
    ld (qTwice),hl
    ld de,(qB)
    call mul16
    ld d,h
    ld e,l
    call add16
    push hl
    ld hl,(qB+2)
    ld d,h
    ld e,l
    call mul16
    call negative
    pop de
    call add16
    ld a,h
    or l
    jp z,qUnsolved
    ld (qDelta),hl
    ld a,(qK)
    ld e,a
    ld d,0
    call mul16
    ld de,(qRem+16)
    call mul16
    ld (qScale),hl
    ld hl,(qB+2)
    ld de,(qRem+2)
    call mul16
    call negative
    push hl
    ld hl,(qTwice)
    ld de,(qRem)
    call mul16
    pop de
    call add16
    ld (qH),hl
    ld a,(qK)
    add a,a
    dec a
    ld e,a
    ld d,0
    call mul16
    ld de,(qScale)
    call signDen
    call reduce
    push hl
    push de
    ld hl,qZ
    call qLoad
    ld ix,poly+18
    call initPoly
    pop hl
    ld (poly+34),hl
    pop hl
    ld (poly+18),hl
    call addPoly
    ld de,qZ
    call qSave
    call initPoly
    ld hl,(qTwice)
    ld de,(qH)
    call mul16
    ld (poly+2),hl
    ld hl,(qRem+2)
    ld de,(qDelta)
    call mul16
    call negative
    push hl
    ld hl,(qH)
    ld de,(qB+2)
    call mul16
    pop de
    call add16
    ld (poly),hl
    ld hl,(qTwice)
    ld de,(qScale)
    call mul16
    bit 7,h
    jr z,qPosK
    call negative
    push hl
    call negPoly
    pop hl
qPosK:
    ld (poly+16),hl
    call normalize
    jp qPowPrint
