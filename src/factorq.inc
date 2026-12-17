; Separate q times an arbitrary symbolic core. Recursively pull
; rational scales through products, signs and quotients. Addition is
; kept opaque unless both terms have exactly the same interned core.
; This is used only on expressions already defined at the endpoint.
qCollect:
    push af
    push bc
    ld a,b
    call qSplitCore
    pop bc
    push af
    push hl
    push de
    ld a,c
    call qSplitCore
    pop bc
    ld (fBelow),bc
    pop bc
    ld (fLeft),bc
    pop bc
    ld c,a
    pop af
    cp '*'
    jr z,qJoinProducts
    cp '/'
    jr z,qJoinProducts
    push af
    ld a,b
    cp c
    jr nz,qSeparateTerms
    pop af
    cp '-'
    call z,negative
    push bc
    call fPlus
    pop bc
    ld a,b
    jp qRestore
qSeparateTerms:
    ; If neither term can be joined, restore their own scales.
    push bc
    push hl
    push de
    call fRecall
    ld a,b
    call qRestore
    pop de
    pop hl
    pop bc
    push af
    ld a,c
    call qRestore
    pop bc
    ld c,a
    pop af
    jp tMake
qJoinProducts:
    call qMultiple
    jp qRestore
qSplitCore:
    call tSafe
    push af
    call tGet
    jr nz,qInspect
    pop hl
    ld h,b
    ld l,c
    ld a,1
    ld de,1
    ret
qInspect:
    cp '-'
    jr nz,qTryScaled
    inc b
    dec b
    jr nz,qIndependent
    pop hl
    ld a,c
    call qSplitCore
    push af
    call negative
    pop af
    ret
qTryScaled:
    cp '*'
    jr z,qScaled
    cp '/'
    jr nz,qIndependent
qScaled:
    pop hl
    push af
    push bc
    ld a,b
    call qSplitCore
    pop bc
    push af
    push hl
    push de
    ld a,c
    call qSplitCore
    pop bc
    ld (fBelow),bc
    pop bc
    ld (fLeft),bc
    pop bc
    ld c,a
    pop af
qMultiple:
    push af
    push bc
    cp '/'
    jr nz,qBoth
    ld a,h
    or l
    jp z,badDiv
    bit 7,h
    jr z,qDenPos
    call negative
    ex de,hl
    call negative
    ex de,hl
qDenPos:
    ex de,hl
qBoth:
    call fTimes
    pop bc
    pop af
    push hl
    push de
    call qProductCore
    pop de
    pop hl
    ret
qIndependent:
    pop af
    ld hl,1
    ld de,1
    ret
qProductCore:
    cp '*'
    jp nz,tMake
    push bc
    ld a,c
    call qReciprocal
    ld a,c
    pop bc
    jr z,qByC
    push bc
    ld a,b
    call qReciprocal
    ld a,c
    pop bc
    jr nz,qSort
    ld b,c
qByC:
    jp mkOver
qSort:
    ld a,b
    cp c
    jr c,qDirect
    ld b,c
    ld c,a
qDirect:
    ld a,'*'
    jp tMake
qReciprocal:
    call tGet
    cp '/'
    ret nz
    dec b
    ret
qRestore:
    ld b,a
    ld a,h
    or l
    ret z
    ld a,b
    cp 1
    jp z,mkRational
    ld a,h
    push af
    push bc
    push de
    call absolute
    call mkInteger
    pop de
    pop bc
    push de
    ld c,b
    ld b,a
    ld a,'*'
    call tMake
    pop hl
    push af
    call mkInteger
    pop bc
    call mkOver
    pop bc
    bit 7,b
    ret z
    jp mkNegate
