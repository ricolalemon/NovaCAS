; Horner at rfRoot. The quotient is rpA. Preserve the input and
; return the exact remainder as HL/DE even for a constant or zero.
rfSynthetic:
    ld (rfCurrent),hl
    ld hl,rpA
    call rpClear
    ld hl,(rfCurrent)
    call rpDegree
    jp m,rfZeroRemainder
    ld (rfI),a
    ld hl,(rfCurrent)
    call rpFetch
rfHorner:
    ld a,(rfI)
    or a
    ret z
    dec a
    ld (rfI),a
    ld bc,rpA
    ld (rpOut),bc
    call rpToOut
    call fKeep
    ld hl,(rfRoot)
    ld de,(rfRoot+2)
    call fTimes
    call fKeep
    ld a,(rfI)
    ld hl,(rfCurrent)
    call rpFetch
    call fPlus
    jr rfHorner
rfZeroRemainder:
    ld hl,0
    ld de,1
    ret
; Search coprime candidates from the rational-root theorem after
; clearing denominators. The budget can leave a residual factor.
rfFind:
    ld hl,(rpD)
    ld a,h
    or l
    jr z,rfSimple
    ld a,(rfDegree)
    dec a
    jr nz,rfMany
rfSimple:
    call negative
    ld (rfRoot),hl
    ld hl,(rpD+2)
    ld (rfRoot+2),hl
    ld hl,rpD
    call rfSynthetic
    ld a,h
    or l
    jp nz,tooBig
    ret
rfMany:
    call rfInteger
    jr rfSearch
rfInteger:
    ld hl,1
    ld (rfBottom),hl
    ld b,rpCount
    ld ix,rpD+2
rfLcm:
    push bc
    ld hl,(rfBottom)
    ld e,(ix)
    ld d,(ix+1)
    push hl
    call reduce
    pop hl
    call mul16
    ld (rfBottom),hl
    ld de,4
    add ix,de
    pop bc
    djnz rfLcm
    ld hl,(rfBottom)
    ld de,(rpD+2)
    call divide
    ld de,(rpD)
    call mul16
    call absolute
    ld (rfTop),hl
    ret
rfSearch:
    ld hl,180
    ld (rfBudget),hl
    ld hl,1
rfNextDen:
    ld (rfY),hl
    ld de,(rfBottom)
    ex de,hl
    call divide
    ld a,b
    or c
    jp nz,rfAdvanceDen
    ld hl,1
rfNextNum:
    ld (rfX),hl
    ld de,(rfTop)
    ex de,hl
    call divide
    ld a,b
    or c
    jr nz,rfAdvanceNum
    ld hl,(rfX)
    ld de,(rfY)
    call gcd
    dec hl
    ld a,h
    or l
    jr nz,rfAdvanceNum
    ld hl,(rfBudget)
    dec hl
    ld (rfBudget),hl
    ld a,h
    or l
    jr z,rfFoundNone
    ld hl,(rfY)
    ld (rfRoot+2),hl
    ld hl,(rfX)
    ld (rfRoot),hl
    call rfTrial
    ret nc
    ld hl,(rfX)
    call negative
    ld (rfRoot),hl
    call rfTrial
    ret nc
rfAdvanceNum:
    ld hl,(rfX)
    inc hl
    ld a,l
    cp 129
    jr nc,rfAdvanceDen
    ld de,(rfTop)
    or a
    sbc hl,de
    add hl,de
    jr c,rfNextNum
    jr z,rfNextNum
rfAdvanceDen:
    ld hl,(rfY)
    inc hl
    ld a,l
    cp 65
    jr nc,rfFoundNone
    ld de,(rfBottom)
    or a
    sbc hl,de
    add hl,de
    jp c,rfNextDen
    jp z,rfNextDen
rfFoundNone:
    scf
    ret
; An overflowing candidate is skipped. Preserve the enclosing error
; boundary so arithmetic failures outside a trial abort the whole card.
rfTrial:
    ld hl,(catchsp)
    push hl
    ld hl,(catchpc)
    push hl
    ld hl,(hint)
    push hl
    ld hl,rfTryDen
    call protect
    pop bc
    ld (hint),bc
    pop bc
    ld (catchpc),bc
    pop bc
    ld (catchsp),bc
    ret c
    ld a,h
    or l
    ret z
    scf
    ret
rfTryDen:
    ld hl,rpD
    jp rfSynthetic
