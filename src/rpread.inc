; The expression stack uses 128 bytes per pair in the unused end of
; this overlay. A polynomial is promoted to a fraction with D=1.
rrCheck:
    push ix
    pop hl
#ifdef RI_ENABLED
    ld de,qFence-255
#else
    ld de,qFence-127
#endif
    or a
    sbc hl,de
    ret c
    jp tooDeep
rrPush:
    ld de,128
    add ix,de
    jp rrCheck
rrPop:
    ld de,-128
    add ix,de
    ret
rrSelect:
    rrca
    rrca
    ld e,a
    ld d,0
    push ix
    pop hl
    add hl,de
    ret
rrReadNode:
    ld l,a
    ld h,0
    ld d,h
    ld e,l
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
rrRead:
    ld hl,-(lcd+458)
    add hl,sp
    jp nc,tooDeep
    call rrReadNode
    jr z,rrConstant
    cp 'X'
    jr z,rrVariable
    cp '^'
    jp z,rrPower
    cp 7
    jr nz,rrOrdinary
    ld a,b
    call rrRead
    jp rrReverse
rrOrdinary:
    cp '+'
    jr z,rrPair
    cp '-'
    jr z,rrPair
    cp '*'
    jr z,rrPair
    cp '/'
    jp nz,syntaxError
rrPair:
    push af
    push bc
    ld a,b
    call rrRead
    call rrPush
    pop bc
    ld a,c
    call rrRead
    pop af
    cp '/'
    push af
    call z,rrReverse
    call rrPop
    pop af
    cp '+'
    jp z,rrSum
    cp '-'
    jp z,rrSum
    jp rrTimes
rrVariable:
    call rrCreate
    ld (ix+4),1
    ret
rrConstant:
    push bc
    call rrCreate
    pop bc
    ld (ix),c
    ld (ix+1),b
    ret
rrCreate:
    push ix
    pop hl
    call rpClear
    call rpClear
    ld (ix+64),1
    ret
rrPower:
    ld a,c
    push bc
    call rrReadNode
    jr z,rrNatural
    cp '-'
    jp nz,syntaxError
    ld a,b
    or a
    jp nz,syntaxError
    ld a,c
    call rrReadNode
    jp nz,syntaxError
    ld a,1
    jr rrCheckPower
rrNatural:
    xor a
rrCheckPower:
    push af
    ld a,b
    or a
    jp nz,tooBig
    ld a,c
    or a
#ifdef SIGN_CONTEXT
    jp z,rrZeroExponent
#else
    jp z,syntaxError
#endif
    cp 32
    jp nc,tooBig
    pop de
    pop bc
    push de
    push af
    ld a,b
    call rrRead
    pop af
    pop de
    push af
    ld a,d
    or a
    call nz,rrReverse
    pop af
    dec a
    ret z
    push af
    push ix
    call rrPush
    push ix
    pop de
    pop hl
    ld bc,128
    ldir
    call rrPop
    pop af
rrPowerLoop:
    push af
    call rrTimes
    pop af
    dec a
    jr nz,rrPowerLoop
    ret
; Never erase a hidden denominator by reversing an unreduced fraction.
rrReverse:
#ifdef SIGN_CONTEXT
    ld a,(opID)
    cp opGt
    jr c,rrFlatRecip
    ld a,1
    call rrSelect
    call rpDegree
    or a
    jr nz,rrNested
rrFlatRecip:
#endif
    call rrFlatten
    push ix
    pop hl
    call rpDegree
    jp m,badDiv
    push ix
    pop hl
    ld de,rpA
    call rpMove
    push ix
    pop de
    call rpMove
    ld a,1
    call rrSelect
    ex de,hl
    ld hl,rpA
    jp rpMove
#ifdef SIGN_CONTEXT
; For 1/(A/B) preserve both A!=0 and B!=0 as B^2/(A*B).
rrNested:
    push ix
    pop hl
    call rpDegree
    jp m,badDiv
    ld a,1
    call rrSelect
    push hl
    push ix
    pop de
    ld bc,rpA
    call rpMultiply
    pop hl
    ld d,h
    ld e,l
    ld bc,rpB
    call rpMultiply
    ld hl,rpB
    push ix
    pop de
    call rpMove
    ld hl,rpA
    jp rpMove
; For (N/D)^0 preserve every original hole and every zero by
; returning (N*D)/(N*D). Formal polynomial ROOTS keeps its convention.
rrZeroExponent:
    ld a,(opID)
    cp opRoots
    jp c,syntaxError
    jr nz,rrZeroReal
    pop de
    pop bc
    ld a,b
    cp 4
    jp nz,syntaxError
    ld bc,1
    jp rrConstant
rrZeroReal:
    pop de
    pop bc
    ld a,b
    call rrRead
    push ix
    pop hl
    call rpDegree
    jp m,badDiv
    ld a,1
    call rrSelect
    push ix
    pop de
    ld bc,rpA
    call rpMultiply
    ld hl,rpA
    push ix
    pop de
    call rpMove
    ld hl,rpA
    jp rpMove
#endif
rrFlatten:
    ld a,1
    call rrSelect
    call rpDegree
    or a
    jp nz,syntaxError
    ld a,(ix+64)
    dec a
    or (ix+65)
    jr nz,rrRescale
    ld a,(ix+66)
    dec a
    or (ix+67)
    ret z
rrRescale:
    ld a,1
    call rrSelect
    call rpPair
    call rpRecip
    push ix
    pop bc
    call rpScale
    ld (ix+64),1
    ld (ix+65),0
    ld (ix+66),1
    ld (ix+67),0
    ret
rrSum:
    push af
    ld a,3
    call rrSelect
    ex de,hl
    push ix
    pop hl
    ld bc,rpA
    call rpMultiply
    ld a,2
    call rrSelect
    push hl
    ld a,1
    call rrSelect
    pop de
    ld bc,rpB
    call rpMultiply
    ld hl,rpA
    ld de,rpB
    push ix
    pop bc
    pop af
    call rpLinear
    jr rrDen
rrTimes:
    ld a,2
    call rrSelect
    ex de,hl
    push ix
    pop hl
    ld bc,rpA
    call rpMultiply
    ld hl,rpA
    push ix
    pop de
    call rpMove
rrDen:
    ld a,3
    call rrSelect
    push hl
    ld a,1
    call rrSelect
    pop de
    ld bc,rpA
    call rpMultiply
    ld a,1
    call rrSelect
    ex de,hl
    ld hl,rpA
    jp rpMove
