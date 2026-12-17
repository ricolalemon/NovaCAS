; Prove a nonconstant rational affine map, not a fit at two points.
; A slope independent of X after symbolic differentiation suffices
; for a polynomial. Reject all variable denominators *before* reducing.
oArg = base+40
oSlopeN = base+41
oSlopeD = base+43
oLeftSign = base+45
oRightSign = base+46
oLeftNum = base+47
oLeftDen = base+49
oRightNum = base+51
oRightDen = base+53
wRhs = base+55
oAffine:
    ld (oArg),a
    call oPolynomial
    ld a,(oArg)
    call tDiff
    call oConstant
    ld (oSlopeN),hl
    ld (oSlopeD),de
    ld a,h
    or l
    jp z,tNo
    ret
oConstant:
    push af
    ld a,4
    ld (wRhs),a
    pop af
    call wEval
    jp c,tNo
    ret
oPolynomial:
    call tSafe
    call tGet
    ret z
    cp 'X'
    ret z
    cp '+'
    jr z,oPolyChildren
    cp '-'
    jr z,oPolyChildren
    cp '*'
    jr z,oPolyChildren
    cp '/'
    jp nz,tNo
    push bc
    ld a,c
    call oConstant
    ld a,h
    or l
    jp z,tNo
    pop bc
    ld a,b
    jr oPolynomial
oPolyChildren:
    push bc
    ld a,b
    call oPolynomial
    pop bc
    ld a,c
    jr oPolynomial
oRange:
    call oAffine
oEvaluate:
    ld a,(dfLoTag)
    ld b,a
    ld a,(dfLo)
    ld hl,(dfLoN)
    call oAtBound
    ld (oLeftSign),a
    ld (oLeftNum),hl
    ld (oLeftDen),de
    ld a,(dfHiTag)
    ld b,a
    ld a,(dfHi)
    ld hl,(dfHiN)
    call oAtBound
    ld (oRightSign),a
    ld (oRightNum),hl
    ld (oRightDen),de
    ret
oAtBound:
    inc b
    dec b
    jr z,oAtRational
    dec b
    jp z,tNo
    ld a,(oSlopeN+1)
    xor h
    ld h,a
    jr oNonzero
oAtRational:
    ld (wRhs),a
    ld a,(oArg)
    call wEval
    jp c,tNo
    ld a,h
    or l
    ret z
oNonzero:
    bit 7,h
    ld a,1
    ret z
    ld a,-1
    ret
oInfMask:
    ld b,0
    ld a,(dfLoTag)
    cp 2
    jr nz,oNoLowerInf
    inc b
oNoLowerInf:
    ld a,(dfHiTag)
    cp 2
    jr nz,oNoUpperInf
    set 1,b
oNoUpperInf:
    ld a,b
    or a
    ret
