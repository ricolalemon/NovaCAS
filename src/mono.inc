; Read a DAG as q, q*PI or a signed infinity. Preserve exact ratios
; through multiplication, addition of like units, and division. Return
; A=0,1,2, HL/DE=q; carry marks expressions outside this algebra.
moGet:
    call tSafe
    call tGet
    jr nz,moNode
    ld h,b
    ld l,c
    ld de,1
    ret
moNode:
    cp 'n'
    jp z,moPi
    cp 'z'
    jp z,moInfinity
    cp '+'
    jr z,moExpr
    cp '-'
    jr z,moExpr
    cp '*'
    jr z,moExpr
    cp '/'
    jr z,moExpr
    cp '^'
    jp nz,moUnknown
    ld a,c
    cp 2
    jp nz,moUnknown
    ld c,b
    ld a,'*'
moExpr:
    push af
    push bc
    ld a,b
    call moGet
    pop bc
    jp c,moMiss
    push af
    push hl
    push de
    ld a,c
    call moGet
    pop bc
    ld (fBelow),bc
    pop bc
    ld (fLeft),bc
    pop bc
    jp c,moMiss
    ld c,a
    pop af
    cp '*'
    jr z,moProduct
    cp '/'
    jr z,moDivide
    cp '-'
    call z,negative
    ld a,b
    cp c
    jr z,moAdd
    ld a,h
    or l
    jr z,moLeft
    push hl
    ld hl,(fLeft)
    ld a,h
    or l
    pop hl
    jp nz,moUnknown
    ld a,c
    or a
    ret
moLeft:
    call fRecall
    ld a,b
    or a
    ret
moAdd:
    cp 2
    jr nc,moUnknown
    push af
    call fPlus
    jr moExit
moProduct:
    ld a,b
    or a
    jr z,moRight
    ld a,c
    or a
    jp nz,moUnknown
    ld c,b
moRight:
    ld a,c
    push af
    call fTimes
    jr moExit
moDivide:
    ld a,c
    or a
    jp nz,moUnknown
    ld a,h
    or l
    jp z,badDiv
    ld a,b
    push af
    bit 7,h
    jr z,moDenPos
    call negative
    ex de,hl
    call negative
    ex de,hl
moDenPos:
    ex de,hl
    call fTimes
moExit:
    pop af
moChecked:
    ld b,a
    ld a,h
    or l
    ld a,b
    ret nz
    cp 2
    jr z,moUnknown
    xor a
    ret
moMiss:
    pop af
moUnknown:
    scf
    ret
moPi:
    ld a,1
    jr moUnit
moInfinity:
    ld a,2
moUnit:
    ld hl,1
    ld de,1
    or a
    ret
