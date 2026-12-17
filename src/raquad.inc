; Q=X^2+aX+b=(X+a/2)^2+d. Integrate the logarithmic derivative
; separately. For Jk=integral(1/Q^k), k>=2 and U=X+a/2,
; 2d(k-1) Jk = U/Q^(k-1) + (2k-3) J(k-1).
; Feed the second coefficient to the next residue of the same pole.
raQ = lcd+294
raU = lcd+295
raRad = lcd+296
raDisc = lcd+297
raCarry = lcd+301
raP = lcd+305
raV = lcd+309
raPowerQ = lcd+313
raRootD = lcd+314
raH = lcd+318
raRootN = lcd+322
raArc = lcd+323
raN = lcd+324
raQuadratics:
    ld a,(riQuadCount)
    or a
    ret z
    cp 8
    jp nc,tNo
    ld (raN),a
raNewQuad:
    call raClearCarry
    ; Construct the original quadratic once.
    ld a,(raSum)
    push af
    ld bc,$0402
    ld a,'^'
    call tMake
    ld (raSum),a
    call raGetA
    ld a,4
    call raAcc
    call raGetB
    ld a,1
    call raAcc
    ld a,(raSum)
    ld (raQ),a
    pop af
    ld (raSum),a
    call raGetA
    call raHalf
    ld (raH),hl
    ld (raH+2),de
    call raShift
    ld (raU),a
    ld hl,raH
    call raLoad
    call fKeep
    call fTimes
    call negative
    call fKeep
    call raGetB
    call fPlus
    ld a,h
    or l
    jp z,tNo
    ld (raDisc),hl
    ld (raDisc+2),de
raNextResidue:
    ld a,(ix+8)
    dec a
    ld (raOrder),a
    ld l,(ix+13)
    ld h,(ix+14)
    ld e,(ix+15)
    ld d,(ix+16)
    call raHalf
    ld (raP),hl
    ld (raP+2),de
    call fKeep
    call raGetA
    call fTimes
    call negative
    call fKeep
    ld l,(ix+9)
    ld h,(ix+10)
    ld e,(ix+11)
    ld d,(ix+12)
    call fPlus
    call fKeep
    ld hl,raCarry
    call raLoad
    call fPlus
    ld (raV),hl
    ld (raV+2),de
    ld a,(raOrder)
    or a
    jp z,raSimpleQ
    ; Contribution from the multiple of Q' at this order.
    ld a,(raQ)
    ld b,a
    ld a,(raOrder)
    call raPower
    ld (raPowerQ),a
    ld (raDen),a
    ld hl,raP
    call raLoad
    call fKeep
    ld hl,-1
    ld a,(raOrder)
    ld e,a
    ld d,0
    call fTimes
    ld a,1
    call raDivide
    ; Integrate the constant numerator by recurrence.
    ld hl,raV
    call raLoad
    jr z,raNoV
    call fKeep
    ld hl,raDisc
    call raLoad
    call rpRecipQ
    call fTimes
    call fKeep
    ld a,(raOrder)
    add a,a
    ld e,a
    ld d,0
    ld hl,1
    call fTimes
    push hl
    push de
    ld a,(raPowerQ)
    ld (raDen),a
    ld a,(raU)
    call raDivide
    pop de
    pop hl
    call fKeep
    ld a,(raOrder)
    add a,a
    dec a
    ld l,a
    ld h,0
    ld de,1
    call fTimes
    ld (raCarry),hl
    ld (raCarry+2),de
    jr raAdvanceQ
raNoV:
    call raClearCarry
raAdvanceQ:
    ld de,17
    add ix,de
    ld hl,raN
    dec (hl)
    ret z
    ld a,(raOrder)
    or a
    jp z,raNewQuad
    jp raNextResidue
raClearCarry:
    ld hl,0
    ld (raCarry),hl
    inc hl
    ld (raCarry+2),hl
    ret
raGetB:
    push ix
    pop hl
    jp raLoad
raGetA:
    push ix
    pop hl
    ld de,4
    add hl,de
    jp raLoad
raHalf:
    call fKeep
    ld hl,1
    ld de,2
    jp fTimes
rpRecipQ:
    ex de,hl
    bit 7,d
    ret z
    jp fNormalize
raSimpleQ:
    ld hl,raP
    call raLoad
    jr z,raNoLog
    push hl
    push de
    ld a,(raQ)
    ld b,a
    ld c,0
    ld hl,(raDisc)
    bit 7,h
    ld a,4
    jr z,raQLog
    ld a,8
raQLog:
    call tMake
    pop de
    pop hl
    call raAcc
raNoLog:
    ld hl,raV
    call raLoad
    jp z,raAdvanceQ
    ld hl,(raDisc)
    call absolute
    push hl
    ld hl,(raDisc+2)
    call raRootInt
    ld (raRootD),a
    pop hl
    call raRootInt
    ld (raRootN),a
    ld b,a
    ld a,(raRootD)
    call mkOver
    ld (raRad),a
    ld hl,(raDisc)
    bit 7,h
    jr nz,raRealPair
    ld a,(raU)
    ld b,a
    ld a,(raRad)
    call mkOver
    ld b,a
    ld c,0
    ld a,'a'
    call tMake
    ld (raArc),a
    call raRecordLimit
    jr raArcTerm
raRealPair:
    ld a,(raU)
    ld b,a
    ld a,(raRad)
    ld c,a
    push bc
    ld a,'-'
    call tMake
    pop bc
    push af
    ld a,'+'
    call tMake
    pop bc
    call mkOver
    ld b,a
    ld c,0
    ld a,8
    call tMake
    ld (raArc),a
    ld hl,raV
    call raLoad
    call raHalf
    ld (raV),hl
    ld (raV+2),de
raArcTerm:
    ; V/sqrt(d). Move exact integer factors into the coefficient.
    ld hl,raV
    call raLoad
    call fKeep
    ld a,(raRootD)
    call tGet
    jr nz,raSurdD
    ld h,b
    ld l,c
    ld de,1
    call fTimes
    call fKeep
    jr raArcTop
raSurdD:
    ld a,(raArc)
    ld b,a
    ld a,(raRootD)
    call mkTimes
    ld (raArc),a
raArcTop:
    ld a,(raRootN)
    call tGet
    jr nz,raSurdN
    ld d,b
    ld e,c
    ld hl,1
    call fTimes
    ld a,(raArc)
    call raAcc
    jp raAdvanceQ
raSurdN:
    ld a,(raRootN)
    ld (raDen),a
    call fRecall
    ld a,(raArc)
    call raDivide
    jp raAdvanceQ
; Exact square recognition without a floating-point round trip.
raRootInt:
    push hl
    ld de,1
    ld bc,0
raTrySquare:
    or a
    sbc hl,de
    jr c,raIrrational
    inc bc
    inc de
    inc de
    ld a,h
    or l
    jr nz,raTrySquare
    pop hl
    jp tConst
raIrrational:
    pop hl
    call mkInteger
    jp mkRoot
