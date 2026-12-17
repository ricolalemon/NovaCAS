; Normalized IVPs. Print just the occupied basis functions. Omit a
; unit multiplier, using the sign as an infix operator after a term.
dActiveV:
    ld hl,(dV)
    ld a,h
    or l
    ret
dActiveW:
    ld hl,(dW)
    ld a,h
    or l
    ret
dBoth:
    call dActiveV
    ret z
    jp dActiveW
dBothBracket:
    call dBoth
    ret z
    ld hl,(dAlpha)
    ld a,h
    or l
    ret
dZeroH:
    ld a,'0'
    jp put
dNextSign:
    call dBoth
    ret z
    bit 7,h
    ret nz
    jp plusSign
dCoefficient:
    bit 7,h
    jr z,dIVMagnitude
    call minus
    call negative
dIVMagnitude:
    or a
    sbc hl,de
    add hl,de
    ret z
    call frac
    jp dStar
dIVPair:
    call dBothBracket
    call nz,bracket
    call dActiveV
    jr nz,dPairV
    call dActiveW
    jr z,dZeroH
    jr dPairW
dPairV:
    ld hl,(dDelta)
    ld a,h
    or l
    push af
    call dGetV
    pop af
    jr nz,dPairCos
    call frac
    jr dPairCheck
dPairCos:
    call dCoefficient
    ld hl,dCos1+1
    call puts
    call dFrequency
dPairCheck:
    call dActiveW
    jr z,dPairDone
    call dNextSign
dPairW:
    ld hl,(dDelta)
    ld a,h
    or l
    jr nz,dPairWave
    call dGetW
    call dCoefficient
    call symbolX
    jr dPairDone
dPairWave:
    ld hl,(rad)
    dec hl
    ld a,h
    or l
    jr nz,dPairIrr
    call dGetW
    call dCoefficient
    jr dPairSin
dPairIrr:
    call dGetW
    call frac
    call dInvRoot
    call dStar
dPairSin:
    ld hl,dSin2+1
    call puts
    call dFrequency
dPairDone:
    call dBothBracket
    call nz,endBracket
    jp dRepeatedExp
dDistinctIV:
    call dActiveV
    jr nz,dIVFastRoot
    call dActiveW
    jp z,dZeroH
    jr dIVSlowRoot
dIVFastRoot:
    ld hl,(outside)
    ld de,(dAlpha)
    call add16
    ld b,h
    ld c,l
    call dGetV
    call dIVExponential
    call dActiveW
    ret z
    call dNextSign
dIVSlowRoot:
    ld hl,(outside)
    call negative
    ld de,(dAlpha)
    call add16
    ld b,h
    ld c,l
    call dGetW
dIVExponential:
    ; BC/dDbl is the exponent slope. HL/DE is the coefficient.
    ld a,b
    or c
    jp z,frac
    push bc
    call dCoefficient
    ld hl,fExp
    call puts
    pop hl
    ld de,(dDbl)
    jp dArg
