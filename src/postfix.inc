; Compact postfix construction. Capital letters are DAG handles in
; pSlots. Lowercase operators build typed special-function nodes.
pRun:
    ld a,(hl)
    inc hl
    or a
    jr z,pDone
    cp '~'
    jr z,pFold
    cp 'A'
    jr c,pLow
    cp 'Z'+1
    jr c,pSlot
    cp 'a'
    jr c,pBinary
    cp 'g'
    jr z,pBinary
    cp 'h'
    jr z,pBinary
    cp 'q'
    jr z,pBinary
    cp 'r'
    jr z,pBinary
    cp 's'
    jr z,pBinary
    jr pUnary
pLow:
    cp 9
    jr c,pUnary
    cp '0'
    jr c,pBinary
    sub '0'
    jr pSave
pSlot:
    sub 'A'
    ld e,a
    ld d,0
    push hl
    ld hl,pSlots
    add hl,de
    ld a,(hl)
    pop hl
    jr pSave
pFold:
    pop af
    push hl
    call pNumber
    pop hl
    jr pSave
pBinary:
    pop de
    pop bc
    ld c,d
    jr pMake
pUnary:
    pop bc
    ld c,0
    inc b
    dec b
    jr nz,pNonzero
    cp 2
    jr z,pOne
    cp 5
    jr z,pOne
    cp 1
    jr nz,pMake
    xor a
    jr pSave
pNonzero:
    cp 6
    jr nz,pMake
    dec b
    jr z,pOne
    inc b
pMake:
    push hl
#ifdef HD_ENGINE
    call hdBuild
#else
    call tMake
#endif
    pop hl
pSave:
    push af
    jr pRun
pOne:
    ld a,1
    jr pSave
pDone:
    pop af
    ret

