; Expand selected functions into equivalent local expressions. Appending
; nodes leaves the first input DAG intact for exact evaluation at a
; regular point. Every child has a smaller handle than its parent.
#include "shared.inc"
#include "limstate.inc"
.org mathSlot
    jp ltMain
    jp syntaxError
    jp syntaxError
ltMap = result+300
ltVar = result+400
ltCur = base+65
ltMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld a,(liFun)
    ld (liOrigin),a
    ld hl,endout
    ld (outptr),hl
    ld hl,ltRewrite
    call protect
    jr c,ltOriginal
    ld (liFun),a
ltOriginal:
    ld hl,lcd
    ld de,result
    ld bc,288
    ldir
    ld a,liEngine
    ld (nextBank),a
    jp doneEngine
ltRewrite:
    xor a
ltLoop:
    ld (ltCur),a
    call tGet
    ld d,0
    jr z,ltPlain
    inc d
    cp 'X'
    jr z,ltPlain
    push af
    ld l,b
    ld h,0
    ld de,ltVar
    add hl,de
    ld a,(hl)
    ld l,c
    ld h,0
    add hl,de
    or (hl)
    ld d,a
    pop af
    inc d
    dec d
    jr z,ltPlainV
    push de
    push af
    ld l,b
    ld h,0
    ld de,ltMap
    add hl,de
    ld b,(hl)
    ld l,c
    ld h,0
    add hl,de
    ld c,(hl)
    pop af
    call ltNode
    pop de
    jr ltContinue
ltPlainV:
    ld d,0
ltPlain:
    ld a,(ltCur)
ltContinue:
    push af
    ld a,(ltCur)
    ld l,a
    ld h,0
    ld bc,ltVar
    add hl,bc
    ld (hl),d
    ld l,a
    ld h,0
    ld bc,ltMap
    add hl,bc
    pop bc
    ld (hl),b
    ld hl,liOrigin
    cp (hl)
    ld a,b
    ret z
    ld a,(ltCur)
    inc a
    jr ltLoop

ltNode:
    cp '^'
    jp z,ltPower
    cp $82
    jr z,ltHyper
    cp $83
    jr z,ltHyper
    cp $84
    jp z,ltTanhNew
    cp $85
    jp z,ltAsinh
    cp $86
    jp z,ltAcosh
    cp $87
    jp z,ltAtanh
    cp 'b'
    jr z,ltAsin
    cp $80
    jr z,ltAcos
    jp tIntern
ltHyper:
    push af
    ld a,b
    push af
    ld a,5
    call ltFunction
    pop de
    ; exp(u) and exp(-u) share the original argument.
    push af
    ld a,d
    call mkNegate
    ld b,a
    ld a,5
    call ltFunction
    pop bc
    ld c,a
    pop af
    cp $82
    ld a,'+'
    jr nz,ltHyperSum
    ld a,'-'
ltHyperSum:
    call tIntern
    ld b,a
    ld a,2
    jp mkOver
ltUnitCircle:
    ld c,2
    ld a,'^'
    call tIntern
    ld c,a
    ld b,1
    ld a,'-'
    call tIntern
    jp mkRoot
ltAsin:
    ; asin(u)=atan(u/sqrt(1-u^2)). Endpoint constants are
    ; evaluated from the original expression on a regular interval.
    push bc
    call ltUnitCircle
    pop bc
    call mkOver
    ld b,a
    ld a,'a'
    jr ltFunction
ltAcos:
    ; acos(u)=2 atan(sqrt(1-u^2)/(1+u)).
    push bc
    call ltUnitCircle
    pop bc
    push af
    ld c,1
    ld a,'+'
    call tIntern
    pop bc
    call mkOver
    ld b,a
    ld a,'a'
    call ltFunction
    ld b,2
    jp mkTimes
ltFunction:
    ld c,0
    jp tIntern
ltAsinh:
    ld a,'+'
    jr ltLogRoot
ltAcosh:
    ; acosh(u)=2 asinh(sqrt((u-1)/2)) has no subtraction of
    ; comparable divergent terms, and preserves the boundary at one.
    ld c,1
    ld a,'-'
    call tIntern
    ld b,a
    ld a,2
    call mkOver
    call mkRoot
    ld b,a
    ld a,$92
    call ltFunction
    ld b,2
    jp mkTimes
ltTanhNew:
    ld a,2
    call mkTimes
    ld b,a
    ld a,5
    call ltFunction
    ld b,a
    ld c,1
    ld a,'+'
    call tIntern
    ld b,2
    call mkOver
    ld c,a
    ld b,1
    ld a,'-'
    jp tIntern
ltLogRoot:
    push bc
    push af
    ld a,'^'
    ld c,2
    call tIntern
    ld b,a
    ld c,1
    pop af
    call tIntern
    call mkRoot
    pop bc
    ld c,a
    ld a,'+'
    call tIntern
    ld b,a
    ld a,4
    jr ltFunction
ltAtanh:
    push bc
    ld c,1
    ld a,'+'
    call tIntern
    pop bc
    push af
    ld c,b
    ld b,1
    ld a,'-'
    call tIntern
    pop bc
    call mkOver
    ld b,a
    ld a,4
    call ltFunction
    ld b,a
    ld a,2
    jp mkOver
ltPower:
    ; A rational exponent is m/n in lowest terms. For even n require
    ; a nonnegative base. An odd n uses its real root on both sides.
    push bc
    ld a,c
    call moGet
    pop bc
    jr c,ltVariable
    or a
    jr nz,ltVariable
    ld a,d
    or a
    jr nz,ltTooLarge
    ld a,e
    cp 64
    jr nc,ltTooLarge
    push hl
    call absolute
    ld de,64
    or a
    sbc hl,de
    pop hl
    jr nc,ltTooLarge
    push hl
    push bc
    ld a,c
    call moGet
    pop bc
    ld a,e
    cp 1
    jr z,ltIntegerPower
    cp 2
    ld c,e
    ld a,$90
    jr nz,ltNewRoot
    ld a,6
    ld c,0
ltNewRoot:
    call tIntern
    ld b,a
ltIntegerPower:
    pop hl
    push bc
    ld de,1
    call mkRational
    pop bc
    ld c,a
    cp 1
    ld a,b
    ret z
ltVariable:
    ld a,'^'
    jp tIntern
ltTooLarge:
    ld a,$91
    jp tIntern
#include "construct.inc"
#include "mono.inc"
#include "fractions.inc"
