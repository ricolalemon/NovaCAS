; Fall back to F_251[X] when a rational Euclidean chain outgrows
; word coefficients. The leading coefficients and all denominators
; must survive reduction. The modular degree then bounds the rational
; gcd degree from above. Accept a signed lift only after proving that
; it divides BOTH originals in Q[X]. Last quotient is N/G, exact.
qmH = rpB
qmF = rpA
qmLead = lcd+350
qmLen = lcd+351
qmSource = lcd+352
qmTarget = lcd+354
qmDegreeH = lcd+356
qmGcd:
    ld hl,rpN
    ld de,qmF
    call qmInput
    ld hl,rpD
    ld de,qmH
    call qmInput
qmNext:
    ld hl,qmH
    call qmDegree
    jp m,qmLift
    ld (qmDegreeH),a
    ld a,(hl)
    call qmInv
    ld (qmLead),a
    ld hl,qmH
    ld b,16
qmNormalize:
    ld a,(qmLead)
    ld e,(hl)
    call qmMul
    ld (hl),a
    inc hl
    djnz qmNormalize
qmSubtract:
    ld hl,qmF
    call qmDegree
    jp m,qmSwap
    ld c,(hl)
    ld hl,qmDegreeH
    sub (hl)
    jr c,qmSwap
    ld e,a
    ld d,0
    ld hl,qmF
    add hl,de
    ld (qmTarget),hl
    ld a,c
    ld (qmLead),a
    ld a,(qmDegreeH)
    inc a
    ld b,a
    ld hl,qmH
qmTerm:
    ld a,(qmLead)
    ld e,(hl)
    inc hl
    call qmMul
    push hl
    ld hl,(qmTarget)
    ld c,a
    ld a,(hl)
    sub c
    jr nc,qmPositive
    sub 5
qmPositive:
    ld (hl),a
    inc hl
    ld (qmTarget),hl
    pop hl
    djnz qmTerm
    jr qmSubtract
qmSwap:
    ld hl,qmH
    ld de,qmF
    ld b,16
qmExchange:
    ld a,(de)
    ld c,(hl)
    ld (hl),a
    ld a,c
    ld (de),a
    inc hl
    inc de
    djnz qmExchange
    jp qmNext
qmDegree:
    ld de,15
    add hl,de
    ld b,16
qmScan:
    ld a,(hl)
    or a
    jr nz,qmFound
    dec hl
    djnz qmScan
qmFound:
    ld a,b
    dec a
    ret
qmInput:
    ld (qmSource),hl
    ld (qmTarget),de
    call rpDegree
    jp m,badDiv
    ld (qmLen),a
    ld b,16
qmLoad:
    push bc
    ld hl,(qmSource)
    push hl
    call rpPair
    push hl
    ex de,hl
    call qmResidue
    call qmInv
    pop hl
    push af
    call qmResidue
    ld e,a
    pop af
    call qmMul
    ld hl,(qmTarget)
    ld (hl),a
    inc hl
    ld (qmTarget),hl
    pop hl
    ld de,4
    add hl,de
    ld (qmSource),hl
    pop bc
    djnz qmLoad
    ld hl,(qmTarget)
    ld de,-16
    add hl,de
    call qmDegree
    ld hl,qmLen
    cp (hl)
    jp nz,badDiv
    ret
qmResidue:
    ld a,h
    or a
    jr nz,qmLarge
    ld a,l
    cp 251
    ret c
    sub 251
    ret
qmLarge:
    ld a,h
    push af
    call absolute
    ld de,251
    call divide
    pop af
    ld a,c
    ret p
    or a
    ret z
    ld a,251
    sub c
    ret
qmInv:
    or a
    jp z,badDiv
    cp 1
    ret z
    ld b,a
    xor a
    ld c,a
qmInvStep:
    inc c
    add a,b
    jr c,qmWrap
    cp 251
    jr c,qmTest
qmWrap:
    add a,5
qmTest:
    cp 1
    jr nz,qmInvStep
    ld a,c
    ret
; A*E modulo 251. Preserve BC and HL.
qmMul:
    or a
    ret z
    push bc
    ld c,a
    ld b,8
    xor a
qmBit:
    add a,a
    jr c,qmDoubleWrap
    cp 251
    jr c,qmShift
qmDoubleWrap:
    add a,5
qmShift:
    sla e
    jr nc,qmSkip
    add a,c
    jr c,qmAddWrap
    cp 251
    jr c,qmSkip
qmAddWrap:
    add a,5
qmSkip:
    djnz qmBit
    pop bc
    ret
qmLift:
    ld hl,rpG
    call rpClear
    ld hl,qmF
    ld de,rpG
    ld b,16
qmLiftNext:
    ld a,(hl)
    inc hl
    ld c,0
    cp 126
    jr c,qmWord
    sub 251
    dec c
qmWord:
    ld (de),a
    inc de
    ld a,c
    ld (de),a
    inc de
    inc de
    inc de
    djnz qmLiftNext
    ld hl,rpD
    call qmVerify
    ld hl,rpN
qmVerify:
    ld de,rpG
    call rpDivide
    ld hl,rpR
    call rpDegree
    ret m
    jp badDiv
