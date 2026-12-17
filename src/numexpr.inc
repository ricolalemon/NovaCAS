; Numeric interpretation of the unchanged expression DAG. The machine
; stack holds handles, an independent checked stack holds real operands.
nrValue:
    ld hl,-(lcd+526)
    add hl,sp
    jp nc,tooDeep
    call nrNode
    jr nz,nrNotLiteral
    ld h,b
    ld l,c
    jp fpInt
nrNode:
    call checkStop
    ld l,a
    ld h,0
    ld e,l
    ld d,h
    add hl,hl
    add hl,de
    ld de,lcd
    add hl,de
    ld a,(hl)
    inc hl
    ld b,(hl)
    inc hl
    ld c,(hl)
    or a
    ret
nrNotLiteral:
    cp 'X'
    jr z,nrVariable
    cp 'n'
    ld hl,fpPi
    jp z,fpLoad
    cp 'i'
    jp z,syntaxError
    cp '+'
    jr z,nrBinary
    cp '-'
    jr z,nrBinary
    cp '*'
    jr z,nrBinary
    cp '/'
    jr z,nrBinary
    cp '^'
    jr z,nrBinary
    push af
    ld a,b
    call nrValue
    pop af
    jp nrUnary
nrVariable:
    ld a,(nrBound)
    or a
    jp nz,syntaxError
    ld hl,nrX
    jp fpLoad
nrBinary:
    push af
    push bc
    ld a,b
    call nrValue
    call fpPush
    pop bc
    push bc
    ld a,c
    call nrValue
    call fpPop
    call fpSwap
    pop bc
    pop af
    cp '+'
    jp z,fpAdd
    cp '-'
    jp z,fpSub
    cp '*'
    jp z,fpMul
    cp '/'
    jp z,fpDiv
    xor a
    ld (fmPowerSign),a
    ld a,(fpAS)
    or a
    call nz,nrOddDen
    jp fmIntPower

; Exact structural certificate for a literal rational exponent.
nrOddDen:
    ld a,c
    call nrNode
    cp '-'
    jr nz,nrRatio
    inc b
    dec b
    ret nz
    ld a,c
    call nrNode
nrRatio:
    cp '/'
    ret nz
    push bc
    ld a,b
    call nrNode
    cp '-'
    jr nz,nrNumerator
    inc b
    dec b
    jr nz,nrNotRatio
    ld a,c
    call nrNode
nrNumerator:
    or a
    jr nz,nrNotRatio
    ld a,c
    or b
    jr z,nrNotRatio
    pop de
    ld a,e
    push bc
    call nrNode
    jr nz,nrNotRatio
    ld a,b
    or c
    jr z,nrNotRatio
    ld d,b
    ld e,c
    pop hl
    call reduce
    bit 0,e
    ret z
    ld a,1
    bit 0,l
    jr nz,nrOdd
    inc a
nrOdd:
    ld (fmPowerSign),a
    ret
nrNotRatio:
    pop bc
    ret

nrUnary:
    cp 1
    jp z,fmSin
    cp 2
    jp z,fmCos
    cp 3
    jp z,fmTan
    cp 4
    jp z,fmLog
    cp 5
    jp z,fmExp
    cp 6
    jp z,fmSqrt
    cp 7
    jp z,fpRecip
    cp 8
    jr z,nrLogAbs
    cp $81
    jr z,nrAbs
    cp 'u'
    jr z,nrSign
    cp 'a'
    jp z,fmAtan
    cp 'b'
    jp z,fmAsin
    cp $80
    jp z,fmAcos
    cp $82
    jp z,fmSinh
    cp $83
    jp z,fmCosh
    cp $84
    jp z,fmTanh
    cp $85
    jp z,fmAsinh
    cp $86
    jp z,fmAcosh
    cp $87
    jp z,fmAtanh
    cp 'x'
    jp z,fmLambert
    jp syntaxError
nrLogAbs:
    call fpAbs
    jp fmLog
nrAbs:
    call fpAbs
    ld a,(fpAE)
    or a
    ret nz
nrNotSmooth:
    ld a,1
    ld (nrKink),a
    ret
nrSign:
    ld a,(fpAE)
    or a
    jr z,nrNotSmooth
    ld a,(fpAS)
    push af
    call fpOne
    pop af
    or a
    ret z
    jp fpNeg
