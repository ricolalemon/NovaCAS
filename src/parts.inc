; Repeated integration by parts for P(X)*exp(u), P(X)*sin(u) or
; P(X)*cos(u). Certify a constant nonzero slope and a terminating
; sequence of derivatives. Re-use the recursive derivative engine.
vTryParts:
    push de
    ld a,e
    call tGet
    call vKind
    pop de
    jr z,vOrderOK
    ld a,d
    push de
    call tGet
    call vKind
    pop de
    jp nz,tNo
    ld a,d
    ld d,e
    ld e,a
vOrderOK:
    ; D = P, E = function handle.
    push de
    ld a,e
    call tGet
    ld a,b
    call tDiff
    pop de
    cp d
    jp z,tSub
    or a
    jp z,tNo
    push de
    ld a,e
    call tGet
    call gSlope
    pop de
    ld (vSlope),a
    push de
    ld a,d
    call vPolynomial
    pop de
    ld a,8
    ld (vBudget),a
    ld b,d
    ld c,e
    jp vParts
vKind:
    cp 1
    ret z
    cp 2
    ret z
    cp 5
    ret
vSlope = base+42
vBudget = base+43
vParts:
    call tSafe
    ld hl,vBudget
    dec (hl)
    jp m,tNo
    push bc
    ld a,c
    call tGet
    ld c,0
    cp 5
    jr z,vSame
    xor 3
vSame:
    push af
    call tMake
    pop de
    pop bc
    ld c,a
    push de
    push bc
    ld a,b
    call tDiff
    pop bc
    push bc
    or a
    jr z,vStop
    ld b,a
    call vParts
vStop:
    pop bc
    pop de
    push de
    push af
    ld a,'*'
    call vMake
    ld b,a
    pop af
    ld c,a
    pop de
    ld a,d
    cp 2
    jr nz,vForward
    ld a,b
    ld b,c
    ld c,a
vForward:
    ld a,'-'
    call vMake
    ld b,a
    ld a,(vSlope)
    ld c,a
    ld a,'/'
    jp tMake

; Reject a non-polynomial multiplier before generating derivatives.
vPolynomial:
    call tSafe
    call tGet
    ret z
    cp 'X'
    ret z
    cp '+'
    jr z,vPolyBoth
    cp '-'
    jr z,vPolyBoth
    cp '*'
    jr z,vPolyBoth
    cp '^'
    jr z,vCheckNum
    cp '/'
    jp nz,tNo
vCheckNum:
    push bc
    ld a,c
    call tGet
    jp nz,tNo
    pop bc
    ld a,b
    jr vPolynomial
vPolyBoth:
    push bc
    ld a,b
    call vPolynomial
    pop bc
    ld a,c
    jr vPolynomial
