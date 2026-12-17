; Separate exact multiplicities before approximating roots. For gcd G
; of P and P', P/G contains each distinct root once. Recurse on G.
; If intermediate rational coefficients overflow, keep the original
; polynomial and require the ordinary numerical convergence checks.
cxPrepare:
    ld hl,cxData
    ld (cxDest),hl
    xor a
    ld (cxValid),a
    ret
cxDecompose:
    ld hl,rpN
    call rpDegree
    cp 2
    jr c,cxOriginal
    xor a
    ld (cxReady),a
    ld hl,cxGcd
    call protect
    jr nc,cxHaveGcd
    ld a,(cxReady)
    or a
    jr z,cxOriginal
    ld hl,qmGcd
    call protect
    jr c,cxOriginal
cxHaveGcd:
    ld hl,rpG
    call rpDegree
    or a
    jr z,cxOriginal
    ld hl,rpQ
    call cxAppend
    ld hl,rpG
    ld de,rpN
    call rpMove
    jr cxDecompose
cxOriginal:
    ld hl,rpN
cxAppend:
    push hl
    call rpDegree
    pop hl
    ld de,(cxDest)
    ld (de),a
    inc de
    add a,a
    add a,a
    ld c,a
    ld b,0
    ldir
    ld (cxDest),de
    xor a
    ld (de),a
    ret
cxGcd:
    ld hl,rpD
    call rpClear
    ld a,1
cxDifferentiate:
    ld (cxPos),a
    ld hl,rpN
    call rpFetch
    call fKeep
    ld a,(cxPos)
    ld l,a
    ld h,0
    ld de,1
    call fTimes
    push hl
    push de
    ld a,(cxPos)
    dec a
    ld hl,rpD
    call rpAddr
    ld b,h
    ld c,l
    pop de
    pop hl
    call rpPut
    ld a,(cxPos)
    inc a
    cp rpCount
    jr c,cxDifferentiate
    ld a,1
    ld (cxReady),a
    ld hl,rpN
    ld de,rpD
    call rpGCD
    ld hl,rpN
    ld de,rpG
    jp rpDivide

cxReady = lcd+358
#include "qmodgcd.inc"
