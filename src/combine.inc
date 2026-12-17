; Evaluate rational expressions as polynomial pairs. While the LCD is
; reused, keep a copy of all nodes in the unused output buffer. If the
; expression is not rational or too large, resume the DAG unchanged.
rLeft = base+40
rOp = base+42
rN = lcd+252
rM = rN+18
rSave = rM+18
rPow = rSave+18
rTry:
    ld hl,input
    ld a,(length)
    ld c,a
    ld b,0
    ld a,'/'
    cpir
    ret nz
    ld hl,lcd
    ld de,result
    ld bc,288
    ldir
    ld hl,endout
    ld (outptr),hl
    ld a,(tCount)
    push af
    ld hl,rStart
    call protect
    pop bc
    jr nc,rReady
    ld a,b
    ld (tCount),a
    ld hl,result
    ld de,lcd
    ld bc,288
    ldir
    jp clearRows
rReady:
    call clearRows
    ld a,9
    ld (nextBank),a
    pop hl
    jp doneEngine
rStart:
    ld ix,poly
    ld a,(tRoot)
    call rNode
    ld ix,poly+18
    call degree
    cp 255
    jp z,tNo
    or a
    jp z,tNo
    ret
rGet:
    call tPtr
    ld de,result-lcd
    add hl,de
    ld a,(hl)
    inc hl
    ld b,(hl)
    inc hl
    ld c,(hl)
    or a
    ret
rNode:
    call tSafe
    push af
    push ix
    pop hl
    ld de,poly+181
    or a
    sbc hl,de
    jp nc,tNo
    pop af
    call rGet
    jr z,rLeaf
    cp 'X'
    jr z,rLeaf
    cp '^'
    jp z,rPower
    cp 9
    jp c,tNo
    push af
    push bc
    ld a,b
    call rNode
    pop bc
    ld de,36
    add ix,de
    ld a,c
    call rNode
    ld de,-36
    add ix,de
    pop af
    ld (rOp),a
    ld (rLeft),ix
    cp '*'
    jr z,rTimes
    cp '/'
    jr nz,rCross
    ld de,54
    add ix,de
    call degree
    or a
    jp nz,tNo
    ld ix,(rLeft)
rCross:
    ; (A/B) +/- (C/D) = (AD +/- BC)/BD. For division,
    ; D must be constant so cancellation cannot hide its zeros.
    ld bc,$0036
    call rProduct
    ld de,rSave
    call rKeep
    ld bc,$1224
    call rProduct
    ld a,(rOp)
    cp '/'
    jr z,rFinish
    cp '-'
    call z,negPoly
    ld hl,rSave
    ld de,rM
    call rCopy
    ld ix,rM
    call addPoly
    jr rDen
rLeaf:
    push af
    push bc
    call initPoly
    pop bc
    pop af
    or a
    jr z,rNumber
    ld (ix+2),1
    jr rLeafD
rNumber:
    ld (ix+0),c
    ld (ix+1),b
rLeafD:
    ld de,18
    add ix,de
    call initPoly
    ld (ix+0),1
    jp popPoly
rTimes:
    ld bc,$0024
    call rProduct
rDen:
    ld de,rSave
    call rKeep
    ld bc,$1236
    call rProduct
rFinish:
    ld ix,(rLeft)
    push ix
    pop de
    ld hl,rSave
    call rCopy
    ld hl,rN
    jr rCopy
rKeep:
    ld hl,rN
rCopy:
    ld bc,18
    ldir
    ret
rProduct:
    push bc
    ld c,b
    ld b,0
    ld hl,(rLeft)
    add hl,bc
    ld de,rN
    call rCopy
    pop bc
    ld b,0
    ld hl,(rLeft)
    add hl,bc
    call rCopy
    ld ix,rM
    jp multiply
rPower:
    ld a,b
    push bc
    call rNode
    pop bc
    ld a,c
    call rGet
    jp nz,tNo
    inc b
    dec b
    jp nz,tNo
    ld a,c
    cp 8
    jp nc,tNo
    cp 2
    jp c,tNo
    dec a
    ld b,a
    push bc
    call rPowerOne
    ld de,18
    add ix,de
    pop bc
    call rPowerOne
    jp popPoly
rPowerOne:
    push bc
    push ix
    pop hl
    ld de,rPow
    call rCopy
    pop bc
rPowLoop:
    push bc
    push ix
    push ix
    pop hl
    ld de,rN
    call rCopy
    ld hl,rPow
    call rCopy
    ld ix,rM
    call multiply
    pop ix
    push ix
    pop de
    ld hl,rN
    call rCopy
    pop bc
    djnz rPowLoop
    ret
