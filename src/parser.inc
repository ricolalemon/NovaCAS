; Grammar: sum -> product ((+|-) product)*. Juxtaposition is multiplication.
; product -> signedPower ((*|/) signedPower | power)*.
; A literal exponent binds before unary minus. Capacity is 12 polynomial
; slots including one temporary and at most eight nested parenthesis pairs.
parse:
    ld ix,poly
    ld hl,input
    ld (readptr),hl
    xor a
    ld (level),a
    ld (special),a
    call tryFunction
    ld a,(special)
    or a
    ret nz
    call sumExpr
    call peek
    or a
    jp nz,syntaxError
    ret
sumExpr:
    call product
sumNext:
    call peek
    cp '+'
    jr z,sumOp
    cp '-'
    ret nz
sumOp:
    push af
    call advance
    call pushPoly
    call product
    pop af
    cp '-'
    call z,negPoly
    call addPoly
    jr sumNext
product:
    call signedPower
prodNext:
    call peek
    cp '*'
    jr z,prodOp
    cp '/'
    jr z,prodOp
    cp 'X'
    jr z,implicit
    cp '('
    jr z,implicit
    ; A number following a variable or closing bracket also multiplies.
    call isDigit
    ret nc
implicit:
    ld a,'*'
    jr prodKeep
prodOp:
    push af
    call advance
    pop af
prodKeep:
    push af
    call pushPoly
    call signedPower
    pop af
    cp '/'
    jr nz,prodMul
    call invertConstant
prodMul:
    call multiply
    jr prodNext

signedPower:
    ld b,0
signNext:
    call peek
    cp '+'
    jr z,signMore
    cp '-'
    jr nz,signReady
    inc b
signMore:
    call advance
    jr signNext
signReady:
    push bc
    call atom
    call peek
    cp '^'
    jr nz,signEnd
    call advance
    call readNumber
    ld a,h
    or a
    jp nz,tooLarge
    ld a,l
    cp 10
    jp nc,tooLarge
    push af
    ; Do not drop domain constraints on nonconstant zero powers.
    or a
    jr nz,powNonzero
    call degree
    inc a
    jp z,badDiv
    jp syntaxError
powNonzero:
    push ix
    pop hl
    ld de,powers
    ld bc,psize
    ldir
    call initPoly
    ld (ix+0),1
    pop af
    ld b,a
powNext:
    push bc
    call pushPoly
    push ix
    pop de
    ld hl,powers
    ld bc,psize
    ldir
    call multiply
    pop bc
    djnz powNext
signEnd:
    pop bc
    bit 0,b
    ret z
    jp negPoly
atom:
    call initPoly
    call peek
    cp 'X'
    jr nz,notX
    ld (ix+2),1
    ld a,(special)
    cp 11
    jp nz,advance
    ld hl,(point)
    ld (ix+0),l
    ld (ix+1),h
    jp advance
notX:
    cp '('
    jr z,groupAtom
    cp 'A'
    jr c,literal
    ld a,(special)
    cp 11
    jp z,mathSlot+3
    jp syntaxError
groupAtom:
    ld hl,level
    inc (hl)
    ld a,(hl)
    cp 9
    jp nc,tooDeep
    call advance
    call sumExpr
    ld hl,level
    dec (hl)
    call peek
    cp ')'
    jp nz,syntaxError
    jp advance
literal:
    cp '.'
    ld hl,0
    jr z,decimalStart
    call readNumber
    ; isDigit leaves the first delimiter minus ASCII '0' in A.
    cp 254
    jr nz,storeLiteral
decimalStart:
    push hl
    call advance
    call isDigit
    jp nc,syntaxError
    pop hl
readDecimal:
    push af
    ld de,10
    call mul16
    pop af
    ld e,a
    ld d,0
    call add16
    push hl
    ld l,(ix+16)
    ld h,(ix+17)
    ld de,10
    call mul16
    ld (ix+16),l
    ld (ix+17),h
    call advance
    call isDigit
    pop hl
    jr c,readDecimal
storeLiteral:
    ld (ix+0),l
    ld (ix+1),h
    jp normalize
pushPoly:
    ld de,psize
    add ix,de
    push ix
    pop hl
    ld de,powers
    or a
    sbc hl,de
    jp nc,tooDeep
    ret
popPoly:
    ld de,-psize
    add ix,de
    ret
initPoly:
    push ix
    pop hl
    call zeroSlot
    ld (ix+16),1
    ret
zeroSlot:
    ld bc,psize-1
fillZero:
    ld d,h
    ld e,l
    inc de
    ld (hl),0
    ldir
    ret
; Degree or 255 for the zero polynomial.
degree:
    push ix
    pop hl
    ld de,15
    add hl,de
    ld a,7
degreeLoop:
    ld b,(hl)
    dec hl
    ld c,(hl)
    dec hl
    inc b
    dec b
    ret nz
    inc c
    dec c
    ret nz
    dec a
    jp p,degreeLoop
    ret
negPoly:
    push ix
    ld b,8
negMore:
    ld l,(ix+0)
    ld h,(ix+1)
    call negative
    ld (ix+0),l
    ld (ix+1),h
    inc ix
    inc ix
    djnz negMore
    pop ix
    ret
invertConstant:
    ld a,(special)
    cp 11
    jr nz,invertTest
    call degree
    or a
    jr z,invertOrdinary
    pop hl
    call mathSlot+6
    jp prodNext
invertTest:
    call degree
    cp $ff
    jp z,badDiv
    or a
    jp nz,cancel
invertOrdinary:
    ld l,(ix+0)
    ld h,(ix+1)
    ld e,(ix+16)
    ld d,(ix+17)
    bit 7,h
    jr z,invPositive
    call negative
    ex de,hl
    call negative
    ex de,hl
invPositive:
    ld (ix+0),e
    ld (ix+1),d
    ld (ix+16),l
    ld (ix+17),h
    ret

; Divide all numerators and the common denominator by their GCD.
normalize:
    ld e,(ix+16)
    ld d,(ix+17)
    push ix
    ld b,8
normFind:
    ld a,d
    or a
    jr nz,normTest
    ld a,e
    dec a
    jr z,normDone
normTest:
    push bc
    ld l,(ix+0)
    ld h,(ix+1)
    call absolute
    call gcd
    ex de,hl
    inc ix
    inc ix
    pop bc
    djnz normFind
    pop ix
    push ix
    ld b,9
normApply:
    ld l,(ix+0)
    ld h,(ix+1)
    call quot
    ld (ix+0),l
    ld (ix+1),h
    inc ix
    inc ix
    djnz normApply
normDone:
    pop ix
    ret
addPoly:
    ; Least common denominator, not the unrestricted product.
    ld l,(ix+16)
    ld h,(ix+17)
    ld e,(ix-2)
    ld d,(ix-1)
    call reduce
    ld (leftmul),hl
    ld (rightmul),de
    ld e,(ix-2)
    ld d,(ix-1)
    call mul16
    ld (ix-2),l
    ld (ix-1),h
    push ix
    ld b,8
addMore:
    ld l,(ix-18)
    ld h,(ix-17)
    ld de,(leftmul)
    call mul16
    push hl
    ld l,(ix+0)
    ld h,(ix+1)
    ld de,(rightmul)
    call mul16
    pop de
    call add16
    ld (ix-18),l
    ld (ix-17),h
    inc ix
    inc ix
    djnz addMore
    pop ix
    call popPoly
    jp normalize

; Convolution, reject any nonzero term above X^7.
multiply:
    ld hl,temp
    call zeroSlot
    ld l,(ix+16)
    ld h,(ix+17)
    ld e,(ix-2)
    ld d,(ix-1)
    call mul16
    ld (temp+16),hl
    push ix
    pop hl
    ld (rhs),hl
    call popPoly
    push ix
    xor a
mulOuter:
    ld (outer),a
    ld l,(ix+0)
    ld h,(ix+1)
    ld (saved),hl
    ld a,h
    or l
    jr z,mulAdvance
    ld hl,(rhs)
    xor a
mulInner:
    ld (inner),a
    ld e,(hl)
    inc hl
    ld d,(hl)
    inc hl
    push hl
    ld a,d
    or e
    jr z,mulZero
    ld a,(inner)
    ld hl,outer
    add a,(hl)
    ld c,a
    ld a,(special)
    cp 11
    jr nz,mulStrict
    ld a,(precision)
    cp c
    jr c,mulZero
    ld a,c
    jr mulStore
mulStrict:
    ld a,c
    cp 8
    jp nc,tooLarge
mulStore:
    add a,a
    ld c,a
    ld b,0
    ld hl,(saved)
    call mul16
    ex de,hl
    ld hl,temp
    add hl,bc
    push hl
    ld c,(hl)
    inc hl
    ld b,(hl)
    ld h,b
    ld l,c
    call add16
    ex de,hl
    pop hl
    ld (hl),e
    inc hl
    ld (hl),d
mulZero:
    pop hl
    ld a,(inner)
    inc a
    cp 8
    jr nz,mulInner
mulAdvance:
    inc ix
    inc ix
    ld a,(outer)
    inc a
    cp 8
    jr nz,mulOuter
    pop ix
    push ix
    pop de
    ld hl,temp
    ld bc,psize
    ldir
    jp normalize
