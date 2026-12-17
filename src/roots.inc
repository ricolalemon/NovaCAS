; Work on a private numerator copy. Each exact zero removes a factor.
; Repeated roots are intentionally repeated in the display.
roots:
    xor a
    ld (factoring),a
rootsStart:
    ld hl,poly
    ld de,poly+psize
    ld bc,psize
    ldir
rootsWork:
    ld ix,poly+psize
    xor a
    ld (nroots),a
    ld hl,480
    ld (budget),hl
rootLoop:
    call checkStop
    call degree
    ld (deg),a
    cp $ff
    jp z,allRoots
    or a
    jp z,noRoots
    add a,a
    ld e,a
    ld d,0
    push ix
    pop hl
    add hl,de
    inc hl
    bit 7,(hl)
    call nz,negPoly
    ld a,(deg)
    cp 2
    jr c,linear
    jr nz,rootNonlinear
    ld a,(factoring)
    or a
    jp z,quadratic
rootNonlinear:
    ld l,(ix+0)
    ld h,(ix+1)
    ld a,h
    or l
    jr nz,searchRoot
    ld de,1
    call rootFrac
    push ix
    pop de
    ld h,d
    ld l,e
    inc hl
    inc hl
    ld bc,14
    ldir
    xor a
    ld (de),a
    inc de
    ld (de),a
    jr rootLoop
linear:
    ld l,(ix+0)
    ld h,(ix+1)
    call negative
    ld e,(ix+2)
    ld d,(ix+3)
    jr rootFrac
rootComma:
    ld a,(nroots)
    inc a
    ld (nroots),a
    dec a
    ret z
    ld a,','
    jp put
rootFrac:
    ld a,(factoring)
    or a
    jp nz,factorRoot
    call rootComma
    jp frac

; Rational root theorem: enumerate +/-p/q, p|a0, q|an. Limit each
; divisor to 128 and all trials to 480 to keep the keyboard responsive.
searchRoot:
    call absolute
    ld (cc),hl
    call capDivisor
    ld (limitP),hl
    ld a,(deg)
    add a,a
    ld e,a
    ld d,0
    push ix
    pop hl
    add hl,de
    ld e,(hl)
    inc hl
    ld d,(hl)
    ex de,hl
    ld (aa),hl
    call capDivisor
    ld (limitQ),hl
    ld hl,1
    ld (divisor),hl
qNext:
    call checkStop
    ld de,(divisor)
    ld hl,(aa)
    call divide
    ld a,b
    or c
    jr nz,qAdvance
    ld hl,1
    ld (num),hl
pNext:
    ld hl,(cc)
    ld de,(num)
    call divide
    ld a,b
    or c
    jr nz,pAdvance
    ld hl,(budget)
    dec hl
    ld (budget),hl
    ld a,h
    or l
    jr z,remaining
    call testRoot
    jr z,found
    ld hl,(num)
    call negative
    ld (num),hl
    call testRoot
    jr z,found
    ld hl,(num)
    call negative
    ld (num),hl
pAdvance:
    ld hl,(num)
    ld de,(limitP)
    ld a,l
    cp e
    jr z,qAdvance
    inc hl
    ld (num),hl
    jr pNext
qAdvance:
    ld hl,(divisor)
    ld de,(limitQ)
    ld a,l
    cp e
    jr z,remaining
    inc hl
    ld (divisor),hl
    jr qNext
found:
    ld hl,(num)
    ld de,(divisor)
    call rootFrac
    ld hl,temp
    ld de,poly+psize
    ld bc,16
    ldir
    jp rootLoop
remaining:
    ld a,(factoring)
    or a
    jp nz,leftover
    jp binomial
capDivisor:
    ld a,h
    or a
    jr nz,cap128
    bit 7,l
    ret z
cap128:
    ld hl,128
    ret

; Exact synthetic division by qX-p with integer quotient coefficients.
; Z signals success. For large non-root candidates, skip overflow safely.
testRoot:
    ld (attempt),sp
    ld hl,temp
    call zeroSlot
    ld hl,0
    ld a,(deg)
testStep:
    ld (inner),a
    ld de,(num)
    call mul16
    ex de,hl
    ld a,(inner)
    add a,a
    ld c,a
    ld b,0
    ld hl,poly+psize
    add hl,bc
    ld a,(hl)
    inc hl
    ld h,(hl)
    ld l,a
    call add16
    ld a,(inner)
    or a
    jr z,testRest
    ld de,(divisor)
    ld a,h
    or a
    push af
    call absolute
    call divide
    ld a,b
    or c
    jr nz,testMiss
    pop af
    call m,negative
    push hl
    ld a,(inner)
    dec a
    add a,a
    ld c,a
    ld b,0
    ld hl,temp
    add hl,bc
    pop de
    ld (hl),e
    inc hl
    ld (hl),d
    ex de,hl
    ld a,(inner)
    dec a
    jr testStep
testMiss:
    pop af
testFail:
    ld a,1
    or a
    jr testEnd
testRest:
    ld a,h
    or l
testEnd:
    ld hl,0
    ld (attempt),hl
    ret

; Normalize a quadratic to primitive integer coefficients before computing
; its discriminant. The leading coefficient is already positive.
quadratic:
    ld l,(ix+4)
    ld h,(ix+5)
    ld (aa),hl
    ld e,(ix+2)
    ld d,(ix+3)
    ld (bb),de
    ex de,hl
    call absolute
    call gcd
    ex de,hl
    ld l,(ix+0)
    ld h,(ix+1)
    ld (cc),hl
    call absolute
    call gcd
    ex de,hl
    ld hl,(aa)
    call quot
    ld (aa),hl
    ld hl,(bb)
    call quot
    call negative
    ld (bb),hl
    ld hl,(cc)
    call quot
    ld (cc),hl
    ld de,(aa)
    call mul16
    ld de,4
    call mul16
    call negative
    push hl
    ld hl,(bb)
    ld d,h
    ld e,l
    call mul16
    pop de
    call add16
    ld a,h
    and $80
    ld (complexF),a
    call absolute
    ld (dd),hl
    ld hl,(aa)
    ld de,2
    call mul16
    ld (den),hl
    ld hl,(dd)
    ld a,h
    or l
    jr nz,quadSquare
    ld hl,(bb)
    ld de,(den)
    call rootFrac
    ld hl,(bb)
    ld de,(den)
    jp rootFrac
quadSquare:
    call splitSquare
    jr quadReduced
splitSquare:
#include "splitsquare.inc"
quadReduced:
    ld hl,(rad)
    dec hl
    ld a,(complexF)
    or h
    or l
    jr nz,quadSurd
    ld hl,(outside)
    call negative
    ld de,(bb)
    call add16
    ld de,(den)
    call rootFrac
    ld hl,(outside)
    ld de,(bb)
    call add16
    ld de,(den)
    jp rootFrac
quadSurd:
    ; Cancel factors common to -b, sqrt part and 2a.
    ld hl,(bb)
    call absolute
    ld de,(outside)
    call gcd
    ld de,(den)
    call gcd
    ex de,hl
    ld hl,(den)
    call quot
    ld (den),hl
    ld hl,(outside)
    call quot
    ld (outside),hl
    ld hl,(bb)
    call quot
    call rootComma
    ld a,h
    or l
    push af
    jr z,quadPM
    push hl
    ld hl,(den)
    dec hl
    ld a,h
    or l
    call nz,bracket
    pop hl
    call signedNum
quadPM:
    ld a,'#'              ; +/- on LCD
    call put
    ld hl,(outside)
    call magnitude
    ld a,(complexF)
    or a
    jr z,quadRad
    ld a,'&'              ; lowercase i on LCD
    call put
quadRad:
    ld hl,(rad)
    dec hl
    ld a,h
    or l
    jr z,quadFinish
    inc hl
    ld a,'$'              ; square root on LCD
    call put
    call number
quadFinish:
    pop af
    ld de,(den)
    jr z,quadDivide
    ld hl,(den)
    dec hl
    ld a,h
    or l
    call nz,endBracket
quadDivide:
    jp denom
strPending: .db " UNSOLVED",0
