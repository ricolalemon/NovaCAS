hfPower:
    ld hl,(hfE+2)
    dec hl
    ld a,h
    or l
    jp nz,hfAnalytic
    ld hl,(hfE)
    ld a,h
    or l
    jr nz,hfPowerArg
    xor a
    call hfGetA
    jp z,badDiv
hfPowerArg:
    ld hl,(hfE)
    call absolute
    ld (hfPowerN),hl
    ld hl,(hfB)
    ld (hl),1
hfRaise:
    ld hl,(hfPowerN)
    ld a,h
    or l
    jr z,hfRaised
    srl h
    rr l
    ld (hfPowerN),hl
    jr nc,hfSquare
    call hfConvolve
    ld de,(hfB)
    ld bc,(hfSpan)
    ldir
hfSquare:
    ld hl,(hfPowerN)
    ld a,h
    or l
    jr z,hfRaised
    ld hl,(hfB)
    push hl
    ld hl,(hfA)
    ld (hfB),hl
    call hfConvolve
    ld de,(hfA)
    ld bc,(hfSpan)
    ldir
    pop hl
    ld (hfB),hl
    jr hfRaise
hfRaised:
    ld a,(hfE+1)
    bit 7,a
    ld hl,(hfB)
    ret z
    ld hl,(hfA)
    call hfBlank
    ld (hl),1
    jp hfDivide

; Compose an analytic outer series with the jet u(T), u(0)=0. B is
; c_prev*u^k (last non-zero scalar), D is the cumulative polynomial.
; Ratios c_k/c_prev avoid constructing k! even for a high inner order.
hfAnalytic:
    ld a,(hfOp)
    cp 6
    jr nz,hfClassify
    ld hl,1
    ld (hfE),hl
    inc hl
    ld (hfE+2),hl
    ld a,'^'
    ld (hfOp),a
hfClassify:
    cp '^'
    jr z,hfUnitArg
    cp 4
    jr z,hfUnitArg
    cp 8
    jr z,hfUnitArg
    ld hl,hfKinds
    ld bc,hfKindsEnd-hfKinds
    cpir
    jp nz,tNo
    xor a
    call hfGetA
    jp nz,tNo
    ld a,(hfOp)
    cp 3
    jr z,hfTangent
    cp $84
    jr z,hfTangent
    jr hfCompose
hfKinds:
    .db 1,2,3,5,$82,$83,$84,'a','b',$85,$87,'d','w','x'
hfKindsEnd:
hfUnitArg:
    xor a
    call hfGetA
    dec hl
    dec de
    ld a,h
    or l
    or d
    or e
    jp nz,tNo
    ld hl,(hfA)
    ld (hl),0
    jr hfCompose
hfTangent:
    sub 2
    ld (hfOp),a
    call hfFresh
    ld (hfWork),hl
    call hfCompose
    ld de,(hfWork)
    ld bc,(hfSpan)
    ldir
    ld hl,(hfB)
    call hfBlank
    ld hl,(hfD)
    call hfBlank
    ld hl,hfOp
    inc (hl)
    call hfCompose
    ld (hfB),hl
    ld hl,(hfWork)
    ld (hfA),hl
    jp hfDivide
hfCompose:
    ld hl,(hfB)
    ld (hl),1
    ld a,(hfOp)
    cp 2
    jr z,hfOne
    cp 5
    jr z,hfOne
    cp $83
    jr z,hfOne
    cp '^'
    jr nz,hfStart
hfOne:
    ld hl,(hfD)
    ld (hl),1
hfStart:
    ld a,1
hfComposeNext:
    ld (hfTerm),a
    ld hl,(hfC)
    call hfBlank
    ld a,(hfTerm)
    ld (hfN),a
    xor a
    ld (hfBoth),a
    ld a,(hfTerm)
    dec a
    ld (hfStep),a
    call hfOuter
    ld de,(hfB)
    ld bc,(hfSpan)
    ldir
    call hfRate
    ld (hfRatio),hl
    ld (hfRatio+2),de
    xor a
    ld (hfFound),a
    ld a,(hfTerm)
hfAccumulate:
    ld (hfK),a
    call hfGetB
    jr z,hfAccumNext
    ld a,1
    ld (hfFound),a
    call fKeep
    ld hl,(hfRatio)
    ld a,h
    or l
    jr z,hfAccumNext
    ld de,(hfRatio+2)
    call fTimes
    call fKeep
    ld a,(hfK)
    call hfPutB
    ld a,(hfK)
    ld hl,(hfD)
    call hfGet
    call fPlus
    ld a,(hfK)
    ld bc,(hfD)
    call hfPut
hfAccumNext:
    ld a,(hfK)
    ld hl,hdOrder
    cp (hl)
    jr z,hfAdvance
    inc a
    jr hfAccumulate
hfAdvance:
    ld a,(hfFound)
    or a
    jr z,hfDone
    ld a,(hfTerm)
    ld hl,hdOrder
    cp (hl)
    jr z,hfDone
    inc a
    jp hfComposeNext
hfDone:
    ld hl,(hfD)
    ret

; c_k/c_prev, zero if this parity is absent. Handles a positive
; integer k <= 32. All non-unit signed pairs are reduced by fTimes.
hfRate:
    ld a,(hfTerm)
    ld e,a
    ld d,0
    ld a,(hfOp)
    cp '^'
    jr z,hfBinomial
    cp 5
    jp z,hfReciprocal
    cp 4
    jr z,hfLog
    cp 8
    jr z,hfLog
    cp 'w'
    jp z,hfDilog
    cp 'x'
    jp z,hfLambert
    cp 2
    jr z,hfEven
    cp $83
    jr z,hfEven
    bit 0,e
    jr z,hfMissing
    ld a,e
    cp 1
    jr z,hfIdentity
    ld a,(hfOp)
    cp 'a'
    jr z,hfAtan
    cp $87
    jr z,hfAtan
    cp 'd'
    jr z,hfSi
    cp 'b'
    jr z,hfAsin
    cp $85
    jr z,hfAsin
    jr hfTrig
hfEven:
    bit 0,e
    jr nz,hfMissing
hfTrig:
    call hfKPair
    ld hl,1
    ld a,(hfOp)
    cp 3
    ret nc
    jp negative
hfMissing:
    ld hl,0
    ret
hfIdentity:
    ld hl,1
    ret
hfBinomial:
    push de
    ld hl,(hfE)
    ld de,(hfE+2)
    call fKeep
    pop de
    ld hl,1
    or a
    sbc hl,de
    push de
    ld de,1
    call fPlus
    call fKeep
    pop de
    ld hl,1
    jp fTimes
hfLog:
    ld a,e
    cp 1
    jr z,hfIdentity
    ld hl,1
    or a
    sbc hl,de
    ret
hfAtan:
    ld hl,-2
    add hl,de
    cp 'a'
    ret nz
    jp negative
hfSi:
    push de
    call hfKPair
    pop hl
    push hl
    call mul16
    ex de,hl
    pop hl
    dec hl
    dec hl
    jp negative
hfAsin:
    push de
    call hfKPair
    pop hl
    dec hl
    dec hl
    call hfSquareNum
    ld a,(hfOp)
    cp $85
    ret nz
    jp negative
hfDilog:
    ld a,e
    cp 1
    jr z,hfIdentity
    ld h,d
    ld l,e
    push de
    call mul16
    ex de,hl
    pop hl
    dec hl
hfSquareNum:
    push de
    ld d,h
    ld e,l
    call mul16
    pop de
    ret
hfKPair:
    ld h,d
    ld l,e
    dec hl
    call mul16
    ex de,hl
    ret
hfReciprocal:
    ld hl,1
    ret
hfLambert:
    ; [z^k] W(z) = (-k)^(k-1)/k!.
    ld a,e
    cp 2
    jp c,hfIdentity
    cp 8
    jp nc,tNo
    sub 2
    add a,a
    add a,a
    ld hl,hfWRates
    jp hfGetOffset
hfWRates:
    .dw -1,1,-3,2,-16,9,-125,64,-1296,625,-16807,7776
hfGetOffset:
    ld e,a
    ld d,0
    add hl,de
    xor a
    jp hfGet
