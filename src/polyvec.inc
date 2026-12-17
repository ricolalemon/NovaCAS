; Read an expression tree into a vector of eight exact rational handles.
; Work only with a proved polynomial, never fit values at sample points.
; On a miss (including a nonconstant divisor), abort the whole reduction.
; Scratch ends before uPending, so the integral linearity stack survives.
pvA = lcd+338
pvB = lcd+346
pvC = lcd+354
pvBase = lcd+362
pvOp = lcd+370
pvI = lcd+371
pvJ = lcd+372
pvSaved = lcd+373
pvParse:
    call tSafe
    push af
#ifdef PV_VARIABLE
    ld hl,qaBinding
    cp (hl)
    jp z,pvVariable
#endif
    call tGet
    jr z,pvLiteral
    cp 'X'
#ifdef PV_VARIABLE
    jp z,tNo
    pop de
    cp 5
    jp z,qaExpPower
#else
    jr z,pvVariable
    pop de
#endif
    cp '^'
    jr z,pvPower
    cp '*'
    jr z,pvChildren
    cp '+'
    jr z,pvChildren
    cp '-'
    jr z,pvChildren
    cp '/'
    jp nz,tNo
pvChildren:
    push af
    push bc
    ld a,b
    call pvParse
    pop bc
    ld hl,(pvA)
    push hl
    ld hl,(pvA+2)
    push hl
    ld hl,(pvA+4)
    push hl
    ld hl,(pvA+6)
    push hl
    ld a,c
    call pvParse
    pop hl
    ld (pvB+6),hl
    pop hl
    ld (pvB+4),hl
    pop hl
    ld (pvB+2),hl
    pop hl
    ld (pvB),hl
    pop af
    cp '*'
    jp z,pvTimes
    jp pvLinear
pvLiteral:
    call pvEmpty
    pop af
    ld (pvA),a
    ret
pvVariable:
    pop af
    call pvEmpty
    ld a,1
    ld (pvA+1),a
    ret
pvEmpty:
    ld hl,pvA
pvErase:
    xor a
    ld b,8
pvClear:
    ld (hl),a
    inc hl
    djnz pvClear
    ret
pvPower:
#ifdef FORMAL_MOMENT
    ; Degree zero in a polynomial moment denotes the unit weight.
    ; Never extend that convention to a composite or rational base.
    ld a,c
    or a
    jr nz,pvPositive
    ld a,b
    cp 4
    jp nz,tNo
    ld a,1
    push af
    jr pvLiteral
pvPositive:
#endif
    push bc
    ld a,c
    call tGet
    jp nz,tNo
    ld a,b
    or a
    jp nz,tNo
    ld a,c
    or a
    jp z,tNo
    cp 8
    jp nc,tNo
    pop bc
    push af
    ld a,b
    call pvParse
    ld hl,pvA
    ld de,pvBase
    call pvCopy
    pop af
pvPowerNext:
    dec a
    ret z
    push af
    ld hl,pvBase
    ld de,pvB
    call pvCopy
    call pvTimes
    pop af
    jr pvPowerNext
pvCopy:
    ld bc,8
    ldir
    ret
pvDegree:
    ld hl,pvA+7
    ld a,7
pvDegreeNext:
    ld b,(hl)
    inc b
    dec b
    ret nz
    dec hl
    dec a
    jp p,pvDegreeNext
    ret
pvLinear:
    ld (pvOp),a
    cp '/'
    jr nz,pvStart
    call pvDegree
    or a
    jp nz,tNo
    ld a,(pvA)
    ld (pvSaved),a
pvStart:
    ld ix,pvA
    ld a,8
pvLinearLoop:
    push af
    ld b,(ix+8)
    ld c,(ix)
    ld a,(pvOp)
    cp '/'
    jr nz,pvAdd
    ld a,(pvSaved)
    ld c,a
    ld a,'/'
pvAdd:
    call pvBinary
    ld (ix),a
    inc ix
    pop af
    dec a
    jr nz,pvLinearLoop
    ret
pvBinary:
    call tMake
    jp pNumber

pvTimes:
    ld hl,pvC
    call pvErase
    xor a
pvOuter:
    ld (pvI),a
    ld hl,pvA
    call pvIndex
    ld a,(hl)
    or a
    jr z,pvAdvanceI
    ld (pvSaved),a
    xor a
pvInner:
    ld (pvJ),a
    ld hl,pvB
    call pvIndex
    ld a,(hl)
    or a
    jr z,pvAdvanceJ
    ld c,a
    ld a,(pvSaved)
    ld b,a
    ld a,'*'
    call pvBinary
    ld c,a
    ld a,(pvI)
    ld hl,pvJ
    add a,(hl)
    cp 8
    jp nc,tNo
    ld hl,pvC
    call pvIndex
    push hl
    ld b,(hl)
    ld a,'+'
    call pvBinary
    pop hl
    ld (hl),a
pvAdvanceJ:
    ld a,(pvJ)
    inc a
    cp 8
    jr c,pvInner
pvAdvanceI:
    ld a,(pvI)
    inc a
    cp 8
    jr c,pvOuter
    ld hl,pvC
    ld de,pvA
    jp pvCopy
pvIndex:
    ld e,a
    ld d,0
    add hl,de
    ret
