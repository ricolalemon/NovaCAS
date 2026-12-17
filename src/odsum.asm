; A finite, exact representation of a long forced solution. In the
; exponential generating basis D shifts coefficients without multiplying.
; L(D+lambda) = T*D^r*(1-U*D-V*D^2). The first N+1 coefficients of
; 1/(1-U*z-V*z^2) suffice because the forcing polynomial has degree N.
; The same representation works for a first-order operator and for a
; repeated root. No rounding, factorial or complex norm is required.
#include "shared.inc"
#include "odstate.inc"
.org mathSlot
ofIndex = lcd+352
    ld (oldsp),sp
    ld sp,stacktop
    ld hl,ofRender
    call protect
    jr c,ofBad
    ld a,(lines)
    cp 25
    jr nc,ofLong
    ld a,(odStyle)
    or a
    ld a,odHomBank
    jr z,ofFinish
    ld a,odPointBank
ofFinish:
    ld (nextBank),a
    jp doneEngine
ofLong:
    call clearRows
    ld hl,ofLimit
ofBad:
    ld a,16
    ld (special),a
    call puts
    call newline
    jp doneEngine
ofRender:
    call ofConjugate
    ld hl,ofTop
    call ofLine
    ld hl,ofTail
    call ofLine
    ld a,'L'
    call tag
    ld hl,osRoot
    call ofComplex
    call ofSpace
    ld a,'R'
    call tag
    ld a,(osRes)
    call ofDigit
    call ofSpace
    ld a,'N'
    call tag
    ld a,(osMax)
    call ofDigit
    call newline
    ld hl,ofC
    call puts
    ld a,(osDouble)
    or a
    jr z,ofOne
    ld hl,ofTwice
    call puts
ofOne:
    ld hl,ofSeries
    call ofLine
    ld hl,ofFactor
    call ofLine
    ; Sparse forcing table. A conjugate pair contributes twice the real
    ; part of the positive-frequency solution. Its factor is in C(K).
    xor a
ofEach:
    ld (ofIndex),a
    call checkStop
    ld a,(ofIndex)
    add a,a
    add a,a
    add a,a
    ld e,a
    ld d,0
    ld hl,osTable
    add hl,de
    push hl
    call ofZero
    pop hl
    jr z,ofNext
    push hl
    ld a,(col)
    or a
    jr z,ofLabel
    cp 14
    jr nc,ofBreak
    call ofSpace
    jr ofLabel
ofBreak:
    call newline
ofLabel:
    ld a,'Z'
    call put
    call bracket
    ld a,(ofIndex)
    call ofDigit
    call endBracket
    call equals
    pop hl
    call ofComplex
ofNext:
    ld a,(ofIndex)
    ld hl,osMax
    cp (hl)
    inc a
    jr c,ofEach
    call newline
    ld hl,ofDefault
    call ofLine
    ld a,'T'
    call tag
    call ofDivisor
    call ofComplex
    call newline
    ld a,'U'
    call tag
    ld a,(osRes)
    cp 2
    jr z,ofNoU
    call ofDivisor
    ld de,8
    add hl,de
    call ofRatio
    jr ofV
ofNoU:
    call ofNull
ofV:
    ld a,(col)
    cp 13
    jr nc,ofGap
    call ofSpace
    jr ofPrintV
ofGap:
    call newline
ofPrintV:
    ld a,'V'
    call tag
    ld a,(osRes)
    or a
    jr nz,ofVZero
    ld hl,osL2
    call ofRatio
    jr ofWeights
ofVZero:
    call ofNull
ofWeights:
    call newline
    ld hl,ofW
    call ofLine
    ld hl,ofRecur
    call ofLine
    ld a,(odIV)
    or a
    ret z
    ld a,'A'
    call tag
    ld hl,odU
    ld a,(osRes)
    call ofIC
    ld hl,ofZeroIC
    call z,puts
    call newline
    ld hl,(odA)
    ld a,h
    or l
    ret z
    ld a,'B'
    call tag
    ld hl,odV
    ld a,(osRes)
    cp 2
    ld a,0
    jr nz,ofHasSlope
    inc a
ofHasSlope:
    call ofIC
    jp nz,newline
    ld a,(osRes)
    or a
    ld hl,ofOneIC
    jr nz,ofLine
    ld hl,ofBothIC
ofLine:
    call puts
    jp newline
; A nonzero flag means there will be no following subtraction.
ofIC:
    push af
    or a
    jr nz,ofHasIC
    ld a,(hl)
    inc hl
    or (hl)
    dec hl
    jr z,ofEndIC
ofHasIC:
    call ofReal
ofEndIC:
    pop af
    or a
    ret
ofDigit:
    ld l,a
    ld h,0
    jp number
ofSpace:
    ld a,' '
    jp put
ofDivisor:
    ld a,(osRes)
    add a,a
    add a,a
    add a,a
    ld e,a
    ld d,0
    ld hl,osL0
    add hl,de
    ret
ofNull:
    ld a,'0'
    jp put
ofRatio:
    push hl
    call ofZero
    pop hl
    jr z,ofNull
    ; Neither shifted coefficient is needed afterwards.
    push hl
    call ofFlip
    inc hl
    inc hl
    inc hl
    call ofFlip
    pop hl
    push hl
    ld de,4
    add hl,de
    ld a,(hl)
    inc hl
    or (hl)
    pop hl
    push af
    call nz,bracket
    call ofComplex
    pop af
    call nz,endBracket
    call slash
    ld a,'T'
    jp put
ofFlip:
    ld e,(hl)
    inc hl
    ld d,(hl)
    ex de,hl
    call negative
    ex de,hl
    ld (hl),d
    dec hl
    ld (hl),e
    inc hl
    ret
; Prefer Z(d) to 2*(Z(d)/2). First check all of the doubled rational
; components, then perform a second pass. Preserve a common 2 if needed.
ofConjugate:
    ld a,(osDouble)
    or a
    ret z
    ld hl,osTable
    ld b,2*(odDegree+1)
ofTry:
    ld e,(hl)
    inc hl
    ld d,(hl)
    inc hl
    bit 0,(hl)
    jr z,ofSafe
    ld a,d
    and $c0
    jr z,ofSafe
    cp $c0
    ret nz
    ld a,d
    and $3f
    or e
    ret z
ofSafe:
    inc hl
    inc hl
    djnz ofTry
    xor a
    ld (osDouble),a
    ld hl,osTable
    ld b,2*(odDegree+1)
ofIncrease:
    inc hl
    inc hl
    bit 0,(hl)
    jr z,ofEven
    dec hl
    dec hl
    sla (hl)
    inc hl
    rl (hl)
    inc hl
    jr ofAfter
ofEven:
    inc hl
    srl (hl)
    dec hl
    rr (hl)
ofAfter:
    inc hl
    inc hl
    djnz ofIncrease
    ret
ofZero:
    ld a,(hl)
    inc hl
    or (hl)
    inc hl
    inc hl
    inc hl
    or (hl)
    inc hl
    or (hl)
    ret
ofReal:
    call ofValue
    jp frac
ofValue:
    ld c,(hl)
    inc hl
    ld b,(hl)
    inc hl
    ld e,(hl)
    inc hl
    ld d,(hl)
    ld h,b
    ld l,c
    ret
ofComplex:
    push hl
    ld de,4
    add hl,de
    ld a,(hl)
    inc hl
    or (hl)
    pop hl
    jr z,ofReal
    push hl
    ld a,(hl)
    inc hl
    or (hl)
    dec hl
    push af
    call nz,ofReal
    pop af
    pop hl
    push af
    ld de,4
    add hl,de
    call ofValue
    pop af
    jr z,ofImag
    bit 7,h
    call z,plusSign
ofImag:
    bit 7,h
    jr z,ofAbs
    call minus
    call negative
ofAbs:
    or a
    sbc hl,de
    add hl,de
    jr z,ofUnit
    call frac
    ld a,'*'
    call put
ofUnit:
    ld a,'I'
    jp put
ofTop: .db "P=RE(EXP(L*X)*SUM(",0
ofTail: .db "K=R..N+R,C(K)*X^K))",0
ofC: .db "C(K)=",0
ofTwice: .db "2*",0
ofSeries: .db "SUM(D=K-R..N,Z(D)",0
ofFactor: .db "*D!*W(D+R-K))/(K!*T)",0
ofDefault: .db "ALL OTHER Z(D)=0",0
ofW: .db "W(0)=1 W(1)=U",0
ofRecur: .db "W(J)=U*W(J-1)+V*W(J-2)",0
ofZeroIC: .db "-RE(C(0))",0
ofOneIC: .db "-RE(C(1))",0
ofBothIC: .db "-RE(L*C(0)+C(1))",0
ofLimit: .db "ODE OUTPUT LIMIT",0
