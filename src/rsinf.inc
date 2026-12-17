; Shift the tail to 1 or 1/2. For simple fractions the coefficients
; of the divergent harmonic part already sum to zero. The difference
; between the two progressions is then 2 ln(2).
rsZetaEvaluate:
    ld hl,rsZeta
    jp rsForGroups
rsZeta:
    ld a,(sqLKind)
    or a
    jr z,rsZetaAt
    ld hl,(rsFactor+2)
    dec hl
    ld a,h
    or l
    jp nz,rsUnsupported
    jr rsZetaOne
rsZetaAt:
    ld hl,(sqIndex)
    call rsDiff
    ld a,d
    or a
    jp nz,rsUnsupported
    ld a,e
    cp 3
    jp nc,rsUnsupported
    ld (rsE),de
    ld a,(rsDefer+2)
    or a
    jr nz,rsZetaBase
    ld a,h
    or a
    jp nz,rsUnsupported
    ld a,l
    cp 65
    jp nc,rsUnsupported
    or a
    jp z,badDiv
rsZetaNext:
    ld de,(rsE)
    ld a,l
    dec a
    jr z,rsZetaBase
    or a
    sbc hl,de
    push hl
    call rpRecip
    ld a,(rsK)
    call rsPow
    call fKeep
    ld hl,(rsC)
    ld de,(rsC+2)
    call fTimes
    call negative
    call rsTotal
    pop hl
    jr rsZetaNext
rsZetaBase:
    dec e
    jr z,rsZetaOne
    ld a,(rsK)
    ld b,a
    ld hl,1
rsTwoPower:
    add hl,hl
    djnz rsTwoPower
    dec a
    jr z,rsTwoLog
    dec hl
rsTwoLog:
    ld de,1
    call fKeep
    ld hl,(rsC)
    ld de,(rsC+2)
    call fTimes
    jr rsZetaAdd
rsZetaOne:
    ld a,(rsK)
    dec a
    ret z
    ld hl,(rsC)
    ld de,(rsC+2)
rsZetaAdd:
    call fKeep
    ld a,(rsK)
    ld hl,rsPowers
    call rpAddr
    push hl
    call rpPair
    call fPlus
    pop bc
    jp rpPut

; Constant leading ratio and equal degrees were checked earlier.
; The first moment determines whether the normalized product tends
; to zero, grows without bound, or has a finite nonzero limit.
rsInfProduct:
    ld hl,0
    ld (rsA0),hl
    inc hl
    ld (rsA0+2),hl
    ld a,(rfCount)
    ld ix,rfList
    or a
    jr z,rsBalanced
rsMomentLoop:
    push af
    push ix
    pop hl
    call rpPair
    ld a,(ix+4)
    cp 1
    call nz,negative
    call fKeep
    ld hl,(rsA0)
    ld de,(rsA0+2)
    call fPlus
    ld (rsA0),hl
    ld (rsA0+2),de
    ld de,9
    add ix,de
    pop af
    dec a
    jr nz,rsMomentLoop
    ld hl,(rsA0)
    ld a,h
    or l
    jr z,rsBalanced
    bit 7,h
    jp nz,rsDiverge
    jp rsGiveZero
rsBalanced:
    ld hl,rsGamma
    call rsForGroups
    jp rsNumeric
; For unmatched half-integer classes use Gamma(t+1)=t Gamma(t).
; Gamma(1/2)=sqrt(pi), with an integral final exponent in this case.
rsGamma:
    ld a,(sqLKind)
    or a
    jp nz,rsUnsupported
    ld hl,(sqIndex)
    call rsDiff
    ld a,h
    or a
    jp nz,rsUnsupported
    ld a,l
    or a
    jp z,badDiv
    cp 65
    jp nc,rsUnsupported
    ld a,d
    or a
    jp nz,rsUnsupported
    ld a,e
    cp 3
    jp nc,rsUnsupported
    ld (rsE),de
rsGammaNext:
    ld de,(rsE)
    ld a,l
    dec a
    jr z,rsGammaBase
    or a
    sbc hl,de
    push hl
    ld a,(rsC)
    neg
    call rsExponent
    pop hl
    jr rsGammaNext
rsGammaBase:
    dec e
    ret z
    ld hl,(rsTop)
    ld de,(rsC)
    or a
    sbc hl,de
    ld (rsTop),hl
    ret
