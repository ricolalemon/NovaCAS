; A sign-changing bracket alone is not a certificate: a pole also
; changes sign. Require a residual decrease relative to BOTH ends.
nrSolve:
    ld hl,nrX
    ld de,nrL
    call fpCopy
    call nrFunction
    ld de,nrFL
    call fpStore
    ld a,(fpAE)
    or a
    jp z,nrFound
    ld hl,nrR
    ld de,nrX
    call fpCopy
    call nrFunction
    ld de,nrFR
    call fpStore
    ld a,(fpAE)
    or a
    jp z,nrFound
    ld hl,nrFL+7
    ld a,(fpAS)
    cp (hl)
    jr nz,nrBracket
    ld a,nrNoBracket
    ld (nrStatus),a
    ret
nrBracket:
    ld hl,nrFL+6
    ld a,(fpAE)
    cp (hl)
    jr c,nrSmaller
    ld a,(hl)
nrSmaller:
    sub 29
    jr nc,nrTolerance
    xor a
nrTolerance:
    ld (nrRadius),a
    xor a
    ld (nrGuard),a
; Use a secant inside the bracket. When the last evaluation cut
; the smaller residual by at least two binary orders, its predecessor
; is a better second interpolation point than the opposite endpoint.
; Alternate with a midpoint step if progress is poor.
nrLoop:
    ld hl,nrSteps
    inc (hl)
    ld hl,nrFL
    call fpLoad
    ld hl,nrFR
    call fpLoadB
    call fpAbsCmp
    ld hl,nrL
    ld de,nrR
    jr c,nrBest
    ex de,hl
nrBest:
    push de
    ld de,nrC
    call nrSavePair
    pop hl
    ld a,(nrGuard)
    cp 1
    jp z,nrBisect
    cp 2
    ld de,nrT
    call nz,nrSavePair
    ld a,(nrP+6)
    ld hl,nrD+6
    sub (hl)
    cp 116
    jp nc,nrBisect
    ld a,(nrP+6)
    cp 254
    jp nc,nrBisect
    ld a,(nrT+6)
    cp 254
    jp nc,nrBisect
    ld a,(nrC+6)
    cp 254
    jp nc,nrBisect
    ld hl,nrD
    call fpLoad
    ld hl,nrP
    call fpLoadB
    call fpSub
    ld hl,nrD
    call fpLoadB
    call fpSwap
    call fpDiv
    call fpPush
    ld hl,nrT
    call fpLoad
    ld hl,nrC
    call fpLoadB
    call fpSub
    call fpPop
    call fpMul
    ld hl,nrC
    call fpLoadB
    call fpAdd
    ld hl,nrL
    call fpLoadB
    call fpCompare
    jr z,nrRepeated
    sbc a,a
    push af
    ld hl,nrR
    call fpLoadB
    call fpCompare
    pop bc
    jr z,nrRepeated
    sbc a,a
    cp b
    jr nz,nrCandidate
    jr nrBisect
nrRepeated:
    ; A rounded iterate can coincide with the current best point.
    ld hl,nrC
    call fpLoadB
    call fpCompare
    jr nz,nrBisect
    ld a,(nrRadius)
    ld hl,nrD+6
    cp (hl)
    jr c,nrBisect
    ld de,nrX
    call fpStore
    ld hl,nrD
    call fpLoad
    jp nrFound
nrBisect:
    ld a,1
    ld (nrGuard),a
    ld hl,nrL
    call fpLoad
    call fpHalf
    call fpPush
    ld hl,nrR
    call fpLoad
    call fpHalf
    call fpPop
    call fpAdd
nrCandidate:
    ld de,nrX
    call fpStore
    call nrFunction
    ld a,(fpAE)
    or a
    jp z,nrFound
    ld a,(nrRadius)
    ld hl,fpAE
    cp (hl)
    jr c,nrNotClose
    call fpPush
    ld hl,nrX
    call fpLoad
    ld hl,nrC
    call fpLoadB
    call fpSub
    ld a,(nrC+6)
    cp 128
    jr nc,nrScaled
    ld a,128
nrScaled:
    sub 42
    ld hl,fpAE
    cp (hl)
    push af
    call fpPop
    call fpSwap
    pop af
    jr nc,nrFound
nrNotClose:
    ld a,(nrSteps)
    cp 94
    jr nc,nrStop
    ld hl,nrFL+7
    ld a,(fpAS)
    cp (hl)
    ld de,nrFL
    ld hl,nrL
    jr z,nrMove
    ld de,nrFR
    ld hl,nrR
nrMove:
    push hl
    call fpStore
    pop de
    ld hl,nrX
    call fpCopy
    ld a,(nrD+6)
    ld hl,fpAE
    sub (hl)
    jr c,nrWeak
    cp 2
    jr c,nrWeak
    ld hl,nrC
    ld de,nrT
    call fpCopy
    ld hl,nrD
    ld de,nrP
    call fpCopy
    ld a,2
    jr nrPolicy
nrWeak:
    ld a,(nrGuard)
    dec a
    ld a,0
    jr z,nrPolicy
    inc a
nrPolicy:
    ld (nrGuard),a
    jp nrLoop
nrStop:
    ld a,nrUncertain
    ld (nrStatus),a
    ret
nrFound:
    ld de,nrY
    jp fpStore
; Copy one endpoint and its actual residual. nrD immediately
; precedes nrC, so this pair is stored in reverse order.
nrSavePair:
    ld a,e
    push af
    call fpCopy
    ld bc,8
    add hl,bc
    pop af
    cp nrC & 255
    jr nz,nrPeer
    ld de,nrD
nrPeer:
    jp fpCopy
