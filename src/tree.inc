tSafe:
    call checkStop
    ld hl,-(tTmp+psize+104)
    add hl,sp
    ret c
    jp tooDeep
tPtr:
    ld l,a
    ld h,0
    ld e,l
    ld d,h
    add hl,hl
    add hl,de
    ld de,lcd
    add hl,de
    ret
tGet:
    call tPtr
    ld a,(hl)
    inc hl
    ld b,(hl)
    inc hl
    ld c,(hl)
    or a
    ret
; Intern identical nodes. Keeps repeated inner functions and their
; derivatives shared, with structural equality by comparing handles.
tConst:
    xor a
tIntern:
    ld e,a
    ld a,(tCount)
    ld d,a
    ld hl,lcd
tSeek:
    ld a,e
    cp (hl)
    inc hl
    jr nz,tNext2
    ld a,b
    cp (hl)
    inc hl
    jr nz,tNext1
    ld a,c
    cp (hl)
    jr z,tFound
    jr tNext1
tNext2:
    inc hl
tNext1:
    inc hl
    dec d
    jr nz,tSeek
    ld a,(tCount)
    cp tMax
    jr nc,tLimit
    ld (hl),e
    inc hl
    ld (hl),b
    inc hl
    ld (hl),c
    ld hl,tCount
    inc (hl)
    ret
tFound:
    ld a,(tCount)
    sub d
    ret
tLimit:
    ld hl,tSpace
    jp problem
tSpace: .db "TREE LIMIT",0

tPrec:
    ld c,1
    cp '+'
    jr z,tKnown
    cp '-'
    jr z,tKnown
    inc c
    cp '*'
    jr z,tKnown
    cp '/'
    jr z,tKnown
    ld c,4
    cp '^'
    jr z,tKnown
    cp a
    ret
tKnown:
    or a
    ret
; Only apply identities that preserve evaluation on the input domain.
tMake:
    cp '/'
    jr z,tDivide
    cp 4
    jr z,tNonzero
    cp 7
    jr nz,tNotInv
tNonzero:
    inc b
    dec b
    jp z,badDiv
tNotInv:
    cp '^'
    jr z,tPow
    cp '*'
    jr z,tTimes
    cp '+'
    jr z,tAdd
    cp '-'
    jp nz,tIntern
    ld a,b
    cp c
    ld a,'-'
    jr nz,tDrop0
    ld a,(tMark)
    or a
    ld a,'-'
    jr z,tDrop0
    xor a
    ret
tAdd:
    inc b
    dec b
    jr z,tReturnR
tDrop0:
    inc c
    dec c
    jp nz,tIntern
tReturnL:
    ld a,b
    ret
tReturnR:
    ld a,c
    ret
tPow:
    inc c
    dec c
    jr nz,tDrop1
    inc b
    dec b
    jp z,badDiv
    ; Do not discard the base during input. Preserve the original
    ; domain for the solver and the real comparison reader.
    ld a,(tMark)
    or a
    ld a,'^'
    jp z,tIntern
    ld a,1
    ret
tTimes:
    ld a,(tMark)
    or a
    ld a,'*'
    jr z,tScale
    inc b
    dec b
    jr z,tReturnL
    inc c
    dec c
    jr z,tReturnR
tScale:
    dec b
    jr z,tReturnR
    inc b
    jr tDrop1
tDivide:
    inc c
    dec c
    jp z,badDiv
    ld a,(tMark)
    or a
    ld a,'/'
    jr z,tDrop1
    ld a,b
    or a
    ret z
    cp c
    ld a,1
    ret z
    ld a,'/'
tDrop1:
    dec c
    jr z,tReturnL
    inc c
    jp tIntern
