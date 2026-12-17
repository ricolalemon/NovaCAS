; Chain rule and substitution for one elementary function of any
; nonconstant affine expression u=(aX+b)/d. Angles are radians.
matchFunction:
    ; Each editor token contains the opening parenthesis.
    ld b,1
tryName:
    ld a,b
    call tToken
    ex de,hl
    ld hl,(readptr)
tryLetter:
    ld a,(de)
    or a
    jr z,nameOK
    cp (hl)
    jr nz,tryOther
    inc hl
    inc de
    jr tryLetter
tryOther:
    inc b
    ld a,b
    cp 8
    jr c,tryName
    ret
nameOK:
    dec hl
    scf
    ret
tryFunction:
    call matchFunction
    jr c,nameParsed
tryInverse:
    ; Also accept 1/X or 1/(...) as reciprocal spelling, but leave
    ; 1/(constant) to the ordinary polynomial evaluator.
    ld hl,input
    ld a,(hl)
    cp '1'
    ret nz
    inc hl
    ld a,(hl)
    cp '/'
    ret nz
    inc hl
    ld a,(hl)
    cp 'X'
    ret nz
    inc hl
    ld a,(hl)
    or a
    ret nz
    dec hl
invSpecial:
    ld b,7
nameParsed:
    ld (readptr),hl
    ld a,b
    ld (special),a
    ; Parse precisely one atom. Do not swallow extra terms or powers.
    call atom
    call peek
    or a
    jp nz,syntaxError
    call degree
    cp 1
    ret z
    jr c,funConst
    inc a                   ; degree 255 means the zero polynomial
    jp nz,syntaxError
funConst:
    ld a,(special)
    cp 6
    ret z
    jp syntaxError

tToken:
    ld e,a
    ld d,0
    ld hl,tokens-1
    add hl,de
    ld e,(hl)
    add hl,de
    ret
lnAbs: .db "LN(ABS(",0
; Each one-byte displacement is relative to its own address.
tokens:
    .db fSin-$
    .db fCos-$
    .db fTan-$
    .db fLn-$
    .db fExp-$
    .db fSqrt-$
    .db fInv-$
    .db fSquare-$
    .db fPi-$
    .db fInfinity-$
fSin: .db "SIN(",0
fCos: .db "COS(",0
fTan: .db "TAN(",0
fLn: .db "LN(",0
fExp: .db "EXP(",0
fSqrt: .db "SQRT(",0
fInv: .db "INV(",0
fSquare: .db "^2",0
fPi: .db "PI",0
fInfinity: .db "INF",0
