; Partial evaluator for constant arithmetic on inverse targets.
; Carry means symbolic: keep the expression and print its condition.
wEval:
    call tSafe
    call tGet
    jr nz,wENode
    ld h,b
    ld l,c
    ld de,1
    ret
wENode:
    cp 'X'
    jr nz,wRealNode
    ld a,(wRhs)
#ifdef NEW_INTEGRAL
    cp 4
    jp z,tNo  ; demand an X-free constant
#endif
#ifdef INVERTER
    cp 4
    jr z,wNotNum
#endif
    jr wEval
wRealNode:
    cp '+'
    jr z,wEOp
    cp '-'
    jr z,wEOp
    cp '*'
    jr z,wEOp
    cp '/'
    jr z,wEOp
    cp '^'
    jr nz,wNotNum
    ld a,c
    cp 2
    jr nz,wNotNum
    ld c,b
    ld a,'*'
wEOp:
    push af
    push bc
    ld a,b
    call wEval
    pop bc
    jr c,wNoLeft
    push hl
    push de
    ld a,c
    call wEval
    pop bc
    ld (fBelow),bc
    pop bc
    ld (fLeft),bc
    jr c,wNoLeft
    pop af
    cp '+'
    jr z,wEP
    cp '-'
    jr z,wEM
    cp '/'
    jr nz,wET
    ld a,h
    or l
    jp z,tNo
    bit 7,h
    jr z,wSwap
    call negative
    ex de,hl
    call negative
    ex de,hl
wSwap:
    ex de,hl
wET:
    call fTimes
    or a
    ret
wEM:
    call negative
wEP:
    call fPlus
    or a
    ret
wNoLeft:
    pop af
wNotNum:
    scf
    ret
wFold:
    push af
    call wEval
    pop bc
    ld a,b
    ret c
    push de
    ld a,h
    push af
    call absolute
    ld b,h
    ld c,l
    call tConst
    pop de
    bit 7,d
    jr z,wDen
    ld c,a
    ld b,0
    ld a,'-'
    call tMake
wDen:
    pop bc
    push af
    call tConst
    pop bc
    ld c,a
    ld a,'/'
    jp tMake
#include "fractions.inc"

