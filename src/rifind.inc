; A perfect m-th power can be recognised from its top two terms,
; even when the monic coefficients are rational.
riM = rrWork+740
riPlus = riM+2
riMinus = riM+4
riL = riM+6
riC = riM+8
riX = riM+10
riSteps = riM+12
riFindFactor:
    ld hl,riS
    call rpClear
    ld hl,1
    ld (riS+8),hl
    ld hl,riPowerTrial
    call riTry
    ret nc
    ; For an integral primitive multiple of D and a primitive factor
    ; lX^2+pX+c, l and c divide the extreme coefficients; both
    ; l+c+p and l+c-p divide the corresponding values at +/-1.
    call rfInteger
    call riEndValues
    ld hl,48
    ld (riSteps),hl
    ld hl,1
riNextL:
    ld (riL),hl
    ex de,hl
    ld hl,(rfBottom)
    call divide
    ld a,b
    or c
    jp nz,riAdvanceL
    ld hl,1
riNextC:
    ld (riC),hl
    ex de,hl
    ld hl,(rfTop)
    call divide
    ld a,b
    or c
    jr nz,riAdvanceC
riTryC:
    ld hl,0
riNextP:
    ld (riX),hl
    ld hl,(riC)
    ld de,(riL)
    add hl,de
    ld de,(riX)
    push hl
    push de
    add hl,de
    ld de,(riPlus)
    call riDivides
    pop de
    pop hl
    jr nz,riAdvanceP
    or a
    sbc hl,de
    ld de,(riMinus)
    call riDivides
    jr nz,riAdvanceP
    ld hl,(riSteps)
    dec hl
    ld (riSteps),hl
    ld a,h
    or l
    jp z,syntaxError
    ld hl,(riX)
    ld de,(riL)
    call reduce
    ld bc,riA
    call rpPut
    ld hl,(riC)
    ld de,(riL)
    call reduce
    ld bc,riB
    call rpPut
    ld hl,riVerify
    call riTry
    ret nc
riAdvanceP:
    ld hl,(riX)
    call negative
    bit 7,h
    jr nz,riNextP
    inc hl
    ld a,l
    cp 21
    jr c,riNextP
    ld hl,(riC)
    bit 7,h
    jr nz,riAdvanceC
    call negative
    ld (riC),hl
    jr riTryC
riAdvanceC:
    ld hl,(riC)
    call absolute
    inc hl
    ld a,l
    cp 65
    jr nc,riAdvanceL
    ld de,(rfTop)
    or a
    sbc hl,de
    add hl,de
    jp c,riNextC
    jp z,riNextC
riAdvanceL:
    ld hl,(riL)
    inc hl
    ld a,l
    cp 17
    jp nc,syntaxError
    ld de,(rfBottom)
    or a
    sbc hl,de
    add hl,de
    jp c,riNextL
    jp z,riNextL
    jp syntaxError
riDivides:
    ld a,h
    or l
    jr nz,riDivNonzero
    inc a
    ret
riDivNonzero:
    call absolute
    ex de,hl
    call divide
    ld a,b
    or c
    ret
riEndValues:
    ld hl,0
    ld (riPlus),hl
    ld (riMinus),hl
    ld a,(rfDegree)
riEndLoop:
    ld (rfI),a
    ld hl,rpD
    call rpFetch
    push hl
    ld hl,(rfBottom)
    call divide
    pop de
    call mul16
    ld de,(riPlus)
    push hl
    call add16
    ld (riPlus),hl
    pop hl
    ld a,(rfI)
    bit 0,a
    call nz,negative
    ld de,(riMinus)
    call add16
    ld (riMinus),hl
    ld a,(rfI)
    dec a
    jp p,riEndLoop
    ld hl,(riPlus)
    call absolute
    ld (riPlus),hl
    ld hl,(riMinus)
    call absolute
    ld (riMinus),hl
    ret

; Nested protection lets a large unpromising candidate be skipped.
riTry:
    ld de,(catchsp)
    push de
    ld de,(catchpc)
    push de
    ld de,(hint)
    push de
    call protect
    pop de
    ld (hint),de
    pop de
    ld (catchpc),de
    pop de
    ld (catchsp),de
    ret c
    or a
    ret z
    scf
    ret
riPowerTrial:
    ld a,(rfDegree)
    srl a
    ld l,a
    ld h,0
    ld (riM),hl
    ld a,(rfDegree)
    dec a
    call riDivM
    ld bc,riA
    call rpPut
    ld hl,riA
    ld de,riA
    call riMul
    call fKeep
    ld hl,(riM)
    dec hl
    ld de,2
    call fTimes
    call negative
    call riHold
    ld a,(rfDegree)
    sub 2
    call riDivM
    call riAddHeld
    ld bc,riB
    call rpPut
riVerify:
    ld hl,rpD
    ld de,riS
    call rpDivide
    ld hl,rpR
    call rpDegree
    inc a
    ret
riDivM:
    ld hl,rpD
    call rpFetch
    call fKeep
    ld hl,1
    ld de,(riM)
    jp fTimes
