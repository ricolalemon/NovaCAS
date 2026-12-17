; Compact expression DAG. One-byte handles refer to records (tag,B,C).
; 0..3 are small integers and 4 = X. The framebuffer is scratch between
; keypresses. Leave the upper part for recursion and interrupts.
tSeed: .db 0,0,0, 0,0,1, 0,0,2, 0,0,3, 'X',0,0
; Precedence climbing. The min binding power lives on our private stack.
; Unary minus binds below exponentiation. Power is right associative.
tParse:
    call tInit
    jr tSingle
tInit:
    xor a
    ld (varFlags),a
    ld a,'X'
    ld (diffVar),a
    ld hl,input
    ld (readptr),hl
    ld hl,tSeed
    ld de,lcd
    ld bc,15
    ldir
    ld a,5
    ld (tCount),a
    ld a,8
    ld (special),a
    xor a
    ld (level),a
    ld (tMark),a
    ret
tSingle:
    call tExpr
    ld (tRoot),a
    ld a,(tCount)
    ld (tMark),a
    call peek
    or a
    ret z
    jp syntaxError
tExpr:
    call tSafe
    push af
    call tAtom
tMore:
    pop de                 ; D = minimum binding
    ld b,a                 ; B = left
    call peek
    or a
    jr z,tDone
    cp ')'
    jr z,tDone
    cp ':'
    jr z,tDone
    cp '.'
    jp z,syntaxError
    call tPrec
    jr nz,tExplicit
    ld a,'*'
    ld c,2
    jr tCheck
tExplicit:
    ; tPrec returns C=precedence. Flags Z only for implicit multiplication.
tCheck:
    ld e,a
    ld a,c
    cp d
    jr c,tDone
    push de
    ld a,(hl)
    cp e
    call z,advance
    ld a,e
    push af
    push bc
    cp '^'
    ld a,c
    jr z,tRight
    inc a
tRight:
    call tExpr
    pop bc
    ld c,a
    pop af
    call tMake
    jr tMore
tDone:
    ld a,b
    ret
tAtom:
    call peek
    cp 'X'
    jr nz,tSign
    call advance
    ld a,4
    ret
tSign:
    cp '-'
    jr z,tSigned
    cp '+'
    jr nz,tOther
tSigned:
    push af
    call advance
    ld a,3
    call tExpr
    ld c,a
    pop af
    ld b,0
    jp tMake
tOther:
    cp '('
    ld b,0
    jr z,tGroup
    cp 'A'
    jr c,tNumber
    ld hl,varFlags
    bit 7,(hl)
    jp nz,mathSlot+3
    cp 'A'
    jr z,tParam
    cp 'Y'
    jr z,tParam
tParseFunc:
    call matchFunction
    jp nc,syntaxError
    ld (readptr),hl
tGroup:
    push bc
    ld hl,level
    inc (hl)
    ld a,(hl)
    cp 9
    jp nc,tooDeep
    call advance
    xor a
    call tExpr
    ld b,a
    ld hl,level
    dec (hl)
    call peek
    cp ')'
    jp nz,syntaxError
    call advance
    ld a,b
    pop de
    inc d
    dec d
    ret z
    ld a,d
    ld c,0
    jp tMake
tParam:
    push af
    ld hl,varFlags
    cp 'Y'
    jr z,tY
    set 1,(hl)
    jr tParamNext
tY:
    set 0,(hl)
tParamNext:
    ld a,10
    ld (special),a
    call advance
    pop af
    ld bc,0
    jp tIntern
tNumber:
    ld hl,varFlags
    bit 6,(hl)
    jp nz,mathSlot+9
    ld ix,tTmp
    call initPoly
    call peek
    call literal
    ld bc,(tTmp)
    call tConst
    push af
    ld bc,(tTmp+16)
    call tConst
    pop bc
    ld c,a
    ld a,'/'
    jp tMake

