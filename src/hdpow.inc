; D(A/B^f)=(A'B-AfB')/B^(f+1), when f is independent of the
; differentiation variable. Repeated rational derivatives then raise
; the pole order by one instead of doubling the denominator degree.
hdRaisedQuot:
    ld a,(pSlots+1)
    call tGet
    cp '^'
    jr nz,hdPlainQuot
    ld a,c
    call gcLookup
    ld a,(hl)
    or a
    jr nz,hdPlainQuot
    ld a,c
    ld (pSlots+5),a
    ld a,b
    ld (pSlots+2),a
    call gcLookup
    ld a,(hl)
    ld (pSlots+6),a
    ld hl,hdRaised
    jp pRun
hdPlainQuot:
    ld a,(pSlots+3)
    ld d,a
    jp hdQuotient
hdRaised: .db "DC*AF*G*-CF1+^/",0

; Fold powers of rational numbers using the real odd-root branch.
; Bound the trial root search by n<=15 and radicands<=32767. Larger
; or inexact roots keep the power as an expression.
hdMakePower:
    ld a,c
    cp 1
    ld a,b
    ret z
    push bc
    call moGet
    jp c,hdPowBase
    or a
    jp nz,hdPowBase
    ld a,h
    or l
    jp z,hdPowBase
    ld (hdNa),hl
    ld (hdDa),de
    pop bc
    push bc
    ld a,c
    call moGet
    jp c,hdPowBase
    or a
    jp nz,hdPowBase
    ld (hdN),hl
    ld (hdD),de
    ld hl,(hdNa)
    bit 7,h
    jr z,hdRatBase
    bit 0,e
    jp z,badDiv
    call negative
hdRatBase:
    ld a,d
    or a
    jp nz,hdPowBase
    ld a,e
    cp 16
    jp nc,hdPowBase
    call hdNth
    jp c,hdPowBase
    push hl
    ld hl,(hdDa)
    call hdNth
    ex de,hl
    pop hl
    jp c,hdPowBase
    pop bc
    ld bc,(hdNa)
    bit 7,b
    call nz,negative
    ld bc,(hdN)
    bit 7,b
    jr z,hdRatSign
    ex de,hl
    bit 7,d
    jr z,hdRatSign
    call negative
    ex de,hl
    call negative
    ex de,hl
hdRatSign:
    call fKeep
    ld hl,(hdN)
    call absolute
    ld a,h
    or a
    jr nz,hdRatLarge
    ld a,l
    cp 16
    jr c,hdRatMul
hdRatLarge:
    ld hl,(fBelow)
    dec hl
    ld a,h
    or l
    jr nz,hdRatRebuild
    ld hl,(fLeft)
    call absolute
    dec hl
    ld a,h
    or l
    jr nz,hdRatRebuild
    ld a,(hdN)
    and 1
hdRatMul:
    or a
    jp nz,hdRatMore
    ld a,1
    ret
hdRatMore:
    ld b,a
    ld hl,1
    ld de,1
    jp kMulMore
hdRatRebuild:
    call fRecall
    call mkRational
    push af
    ld hl,(hdN)
    call absolute
    call mkInteger
    pop bc
    ld c,a
    ld a,'^'
    jp tMake
hdPowBase:
    pop bc
    ld a,c
    cp 2
    jr nz,hdRawPower
    push bc
    ld a,b
    call qSplitCore
    call fKeep
    push af
    call tGet
    cp 6
    jr nz,hdRestorePow
    pop af
    pop hl
    push bc
    call fRecall
    call fTimes
    pop bc
    ld a,b
    jp qRestore
hdRestorePow:
    pop af
    pop bc
hdRawPower:
    ld a,'^'
    jp kBuild

; Exact root by division. A failed trial stops once k^n exceeds the
; numerator or denominator. No powers or widened intermediate needed.
hdNth:
    ld a,(hdD)
    dec a
    or a
    ret z
    dec hl
    ld a,h
    or l
    inc hl
    ret z
    ld a,(hdD)
    cp 2
    jr nz,hdTrial
    call hdSplit
    ld hl,(rad)
    dec hl
    ld a,h
    or l
    ld hl,(outside)
    ret z
    scf
    ret
hdTrial:
    ld de,2
hdCandidate:
    push hl
    ld a,(hdD)
    ld b,a
    ld c,0
hdTestDiv:
    push bc
    push de
    call divide
    pop de
    ld a,b
    or c
    pop bc
    jr z,hdExactDiv
    inc c
hdExactDiv:
    ld a,h
    or l
    jr z,hdTooFar
    djnz hdTestDiv
    dec hl
    ld a,h
    or l
    or c
    pop hl
    jr z,hdTrialOk
    inc de
    jr hdCandidate
hdTrialOk:
    ex de,hl
    ret
hdTooFar:
    pop hl
    scf
    ret
