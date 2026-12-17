kFixed:
    push af
    ld hl,kMap
    ld de,kMap+1
    ld (hl),255
    ld bc,95
    ldir
    pop af
kSubst:
    call tSafe
    ld l,a
    ld h,0
    ld de,kMap
    add hl,de
    ld a,(hl)
    cp 255
    ret nz
    push hl
    or a
    sbc hl,de
    ld a,l
    call kNode
    pop hl
    ld (hl),a
    ret
kNode:
#ifdef HD_ENGINE
    ld hl,hdTarget
    cp (hl)
#else
    cp 4
#endif
    jr nz,kNonX
    ld a,(kAt)
    ret
kNonX:
    push af
    call tGet
    jr z,kLeaf
    cp 'n'
    jr z,kLeaf
    cp 'i'
    jr z,kLeaf
#ifdef HD_ENGINE
    cp 'X'
    jr z,kLeaf
    cp 'Y'
    jr z,kLeaf
    cp 'A'
    jr z,kLeaf
#else
    cp 's'
    jp z,dfUnsupported
#endif
    pop hl
    push af
    push bc
    ld a,b
    call kSubst
    pop bc
    push af
    ld a,c
    call kSubst
    pop bc
    ld c,a
    pop af
#ifdef HD_ENGINE
    jp hdBuild
#else
    jr kBuild
#endif
kLeaf:
    pop af
    ret
kBuild:
    cp 9
    jp c,kFunction
    cp '^'
    jr z,kPower
    cp 'a'
    jp nc,kSpecial
    cp '-'
    jr nz,kPlus
    ld a,b
    or a
    ld a,c
    jp z,mkNegate
    push bc
    call tGet
    cp '-'
    jr nz,kSub
    inc b
    dec b
    jr nz,kSub
    ld a,c
    pop bc
    ld c,a
    ld a,'+'
    jp kPlus
kSub:
    pop bc
    ld a,'-'
kPlus:
    call qCollect
    ret
kFold:
    push af
    call moGet
    jr c,kKeep
    pop bc
    jp mkMono
kKeep:
    pop af
    ret
kPower:
    ld a,b
    dec a
    jr z,kOne
    inc a
    jr nz,kNonzero
    ld a,c
    call moGet
    jp c,tNo
    bit 7,h
    jp nz,badDiv
    ld a,h
    or l
    jp z,badDiv
    xor a
    ret
kNonzero:
    push bc
    ld a,c
    cp 2
    jr nz,kCheckHalf
    ld a,b
    call tGet
    cp 6
    ld a,b
    pop bc
    ret z
    jr kPowOld
kCheckHalf:
    call tGet
    cp '/'
    jr nz,kNotHalf
    dec b
    jr nz,kNotHalf
    dec c
    dec c
    jr nz,kNotHalf
    pop bc
    ld c,0
    ld a,6
    jp kSquareRoot
kNotHalf:
    pop bc
kPowOld:
    ld a,b
    push bc
    call moGet
    jr c,kPowRawPop
    or a
    jr nz,kPowRawPop
    call fKeep
    pop bc
    push bc
    ld a,c
    call tGet
    jr nz,kPowRawPop
    ld a,b
    or a
    jr nz,kPowRawPop
    ld a,c
    cp 16
    jr nc,kPowRawPop
    pop hl
    ld hl,1
    ld de,1
    or a
    ret z
    ld b,a
kMulMore:
    push bc
    call fTimes
    pop bc
    djnz kMulMore
    jp mkRational
kPowRawPop:
    pop bc
    ld a,'^'
    jp tMake
kOne:
    ld a,1
    ret
kZero:
    xor a
    ret
kFunction:
    cp 4
    jp c,kTrigonometry
    cp 7
    jr z,kReciprocal
    cp 6
    jp z,kSquareRoot
    cp 5
    jr z,kExp
    cp 4
    jr nz,kAbsLog
    push af
    push bc
    ld a,b
    call tGet
    cp 5
    ld a,b
    pop bc
    jr nz,kNoExp
    pop hl
    ret
kNoExp:
    pop af
kAbsLog:
    ; LN, LN(ABS). Check the sign before replacing |q| by q.
    push bc
    push af
    ld a,b
    call moGet
    jp c,kRestore
    or a
    jp nz,kRestore
    ld a,h
    or l
    jp z,badDiv
    pop af
    pop bc
    bit 7,h
    jr z,kLog
    cp 8
    jp nz,badDiv
    call negative
kLog:
    or a
    sbc hl,de
    jr z,kZero
    add hl,de
    call mkRational
    ld b,a
    ld c,0
    ld a,4
    jp tMake
kExp:
    inc b
    dec b
    jr z,kOne
    jp tMake
kReciprocal:
    ld c,b
    ld b,1
    ld a,'/'
    jp kPlus
kRestore:
    pop af
    pop bc
    jp tMake
kSquareRoot:
    inc b
    dec b
    jr z,kZero
    push bc
    push af
    ld a,b
    call moGet
    jp c,kRestore
    or a
    jp nz,kRestore
    bit 7,h
    jp nz,badDiv
    pop af
    pop bc
    ; sqrt(n/d) = sqrt(n*d)/d. Factor square parts of n and d
    ; separately to avoid avoidable overflow on fractional arguments.
    push de
#ifdef HD_ENGINE
    call hdSplit
#else
    call splitSquare
#endif
    ld hl,(rad)
    ex de,hl
    ld bc,(outside)
    pop hl
    push bc
    push de
#ifdef HD_ENGINE
    call hdSplit
#else
    call splitSquare
#endif
    ld hl,(rad)
    pop de
    call mul16
    call mkInteger
    cp 1
    call nz,mkRoot
    ld hl,(outside)
    ld de,(rad)
    push af
    call mul16
    ex de,hl
    pop af
    pop hl
    jp kScale
kSpecial:
    push af
    push bc
    call kDomain
    pop bc
    pop af
    cp $86
    jr nz,kNotCoshInv
    dec b
    jp z,kZero
    inc b
    jp kRaw
kNotCoshInv:
    cp $80
    jp z,kAcos
    cp $81
    jp z,kAbsolute
    cp 'u'
    jp z,kAbsolute
    cp $83
    jr nz,kNewOdd
    inc b
    dec b
    jp z,kOne
    jp kRaw
kNewOdd:
    cp 'x'
    jr z,kOdd
    cp $82
    jr z,kOdd
    cp $84
    jr z,kOdd
    cp $85
    jr z,kOdd
    cp $87
    jr z,kOdd
    cp 'a'
    jr z,kArc
    cp 'b'
    jr z,kArc
    cp 'd'
    jr z,kOdd
    cp 'j'
    jr z,kOdd
    cp 'k'
    jr z,kOdd
    cp 'l'
    jr z,kOdd
    cp 'm'
    jr z,kOdd
    cp 'o'
    jr z,kOdd
    cp 'p'
    jr z,kOdd
    cp 't'
    jr z,kOdd
    cp 'w'
    jr nz,kRaw
kOdd:
    inc b
    dec b
    jp z,kZero
kRaw:
    jp tIntern
kArc:
    inc b
    dec b
    jp z,kZero
    push bc
    push af
    ld a,b
    call moGet
    jp c,kRestore
    or a
    jp nz,kRestore
    push hl
    call absolute
    or a
    sbc hl,de
    pop hl
    jr nz,kHalf
    pop af
    pop bc
    ld de,4
    cp 'a'
    jp z,mkPiFraction
    ld e,2
    jp mkPiFraction
kHalf:
    ld a,e
    cp 2
    jp nz,kRestore
    ld a,d
    or a
    jp nz,kRestore
    pop af
    pop bc
    cp 'b'
    jr nz,kRaw
    push hl
    call absolute
    dec hl
    ld a,h
    or l
    pop hl
    ld a,'b'
    jr nz,kRaw
    ld e,6
    jp mkPiFraction

; Exact trigonometric values on multiples of pi/12. Fold to the
; first quadrant, retaining signs and never sampling a pole.
kTrigonometry:
    push bc
    push af
    ld a,b
    call moGet
    jp c,kRestore
    cp 1
    jr z,kAngle
    ld a,h
    or l
    jp nz,kRestore
    pop af
    pop bc
    cp 2
    jp z,kOne
    xor a
    ret
kAngle:
    push hl
    ex de,hl
    ld a,h
    or a
    jp nz,kRestoreArg
    ld a,l
    cp 13
    jp nc,kRestoreArg
    ex de,hl
    ld hl,12
    call divide
    ld a,b
    or c
    jp nz,kRestoreArg
    ld c,l
    pop hl
    ld a,h
    push af
    push bc
    call absolute
    ld de,24
    call divide
    ld h,b
    ld l,c
    pop de
    ld d,0
    call mul16
    ld de,24
    call divide
    pop af
    bit 7,a
    ld a,c
    jr z,kPhase
    neg
    add a,24
kPhase:
    ld e,a
    pop af
    pop bc
    push bc
    push af
    cp 3
    jp z,kTangent
    cp 2
    ld a,e
    jr nz,kSin
    add a,6
kSin:
    cp 24
    jr c,kCircle
    sub 24
kCircle:
    push af
    cp 12
    jr c,kPositive
    sub 12
kPositive:
    cp 7
    jr c,kQuadrant
    neg
    add a,12
kQuadrant:
    ld hl,kUnitSine
    call kUnit
    pop bc
    jp c,kRestoreLong
    pop hl
    pop hl
    ld c,a
    ld a,b
    cp 12
    ld a,c
    ret c
    jp mkNegate
kRestoreArg:
    pop hl
kRestoreLong:
    jp kRestore
kTangent:
    ld a,e
    cp 12
    jr c,kTanPhase
    sub 12
kTanPhase:
    cp 6
    jp z,badDiv
    push af
    jr c,kTanQuad
    neg
    add a,12
kTanQuad:
    ld hl,kUnitTan
    call kUnit
    pop bc
    jp c,kRestoreLong
    pop hl
    pop hl
    ld c,a
    ld a,b
    cp 7
    ld a,c
    ret c
    jp mkNegate
kUnitSine: .db 0,9,4,5,6,10,1
kUnitTan:  .db 0,11,7,1,8,12
kUnit:
    ld e,a
    ld d,0
    add hl,de
    ld a,(hl)
    cp 9
    jp nc,kTwelfth
    cp 2
    jr nc,kUnitHalf
    or a
    ret
kUnitHalf:
    sub 3
    cp 4
    jr c,kRadical
    ld c,a
    ld a,3
    push bc
    call mkRoot
    pop bc
    dec c
    dec c
    dec c
    dec c
    jr nz,kUnitOK
    ld b,a
    ld a,3
    jr kUnitDiv
kRadical:
    cp 1
    call nz,mkRoot
    ld b,a
    ld a,2
kUnitDiv:
    call mkOver
kUnitOK:
    or a
    ret
kScale:
    push af
    call reduce
    push de
    call mkInteger
    pop de
    pop bc
    push de
    call mkTimes
    pop hl
    push af
    call mkInteger
    pop bc
    jp mkOver
#include "mono.inc"
#include "construct.inc"
#include "fractions.inc"

#include "factorq.inc"

; Exact half-angle forms for 15 and 75 degrees. kUnit receives
; 9/10 for (sqrt(6) -/+ sqrt(2))/4 and 11/12 for 2 -/+ sqrt(3).
kTwelfth:
    push af
    cp 11
    jr nc,kTan12
    ld bc,6
    call tConst
    call mkRoot
    push af
    ld a,2
    call mkRoot
    pop bc
    ld c,a
    pop af
    call kSigned12
    push af
    ld bc,4
    call tConst
    pop bc
    call mkOver
    or a
    ret
kTan12:
    ld a,3
    call mkRoot
    ld c,a
    ld b,2
    pop af
kSigned12:
    bit 0,a
    ld a,'+'
    jr z,kBoth12
    ld a,'-'
kBoth12:
    call tMake
    or a
    ret
