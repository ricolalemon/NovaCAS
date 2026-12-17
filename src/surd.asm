; Exact multiquadratic numbers. A term is (d, numerator, denominator)
; for q*sqrt(d), where d is signed and squarefree. Negative d denotes
; the principal imaginary root. Each vector stores up to eight distinct
; terms followed by a zero radicand. Vectors occupy unused result rows.
#include "shared.inc"
.org mathSlot
    jp suMain
    jp tNo
    jp tNo
suSize = 50
suTop = base+28
suX = base+30
suY = base+32
suA = base+34
suB = base+36
suPrime = base+38
suFactor = base+40
suN = base+42
suD = base+44
suDen = base+46
suPass = base+53
suSum = base+54
suWork = lcd+288
suConj = lcd+338
suMain:
    ld (oldsp),sp
    ld sp,stacktop
    call clearRows
    ld hl,suCompute
    call protect
    jr nc,suReady
    ld de,errDiv
    or a
    sbc hl,de
    add hl,de
    jp z,parseError
    ; A nonalgebraic expression or a capacity limit leaves the original
    ; DAG untouched. Allow the full elementary function pass to try it.
    ld a,(tMark)
    ld (tCount),a
    ld a,44
    jr suNext
suReady:
    ld (tRoot),a
    or a
    ld a,1
    jr z,suCert
    inc a
suCert:
    ld (base+66),a
    ld a,(tCount)
    ld (tMark),a
    ld a,42
suNext:
    ld (nextBank),a
    jp doneEngine
suCompute:
    ld ix,result
    ld (suTop),ix
    ld a,(tRoot)
    call suEval
    jp suOutput

suEval:
    call tSafe
    call tGet
    jr nz,suNode
    ld h,b
    ld l,c
    ld de,1
    ld bc,1
    jp suUnitTerm
suNode:
    cp 'i'
    jr nz,suRecur
    ld hl,1
    ld de,1
    ld bc,-1
    jp suUnitTerm
suRecur:
    push af
    push bc
    ld a,b
    call suEval
    pop bc
    pop af
    cp 6
    jp z,suRoot
    cp $81
    jp z,suMagnitude
    cp $88
    jp z,suReal
    cp $89
    jp z,suImag
    cp $8a
    jp z,suStar
    cp 7
    jp z,suReciprocal
    cp '+'
    jr z,suChildren
    cp '-'
    jr z,suChildren
    cp '*'
    jr z,suChildren
    cp '/'
    jr z,suChildren
    cp '^'
    jp nz,tNo
suChildren:
    push af
    push ix
    ld hl,(suTop)
    ld de,result+(suSize*10)+1
    or a
    sbc hl,de
    jp nc,tNo
    ld de,suSize
    add ix,de
    ld (suTop),ix
    ld a,c
    call suEval
    ld (suY),ix
    pop ix
    ld (suX),ix
    ld (suTop),ix
    pop af
    cp '^'
    jp z,suPower
    cp '/'
    jp z,suDiv
    cp '*'
    jp z,suProduct
    ld ix,(suY)
suAdd:
    push af
    call suRead
    jp z,suReturnAF
    pop af
    push af
    cp '-'
    call z,negative
    push ix
    ld ix,(suX)
    call suInsert
    pop ix
    pop af
    call suAdvance
    jr suAdd
suReturnAF:
    pop af
suReturn:
    ld ix,(suTop)
    ret

suAdvance:
    ld de,6
    add ix,de
    ret
suErase:
    xor a
    ld (ix+0),a
    ld (ix+1),a
    ret
suOne:
    ld bc,1
    ld hl,1
    ld de,1
suUnitTerm:
    ld a,h
    or l
    jr z,suErase
    ld (ix+6),0
    ld (ix+7),0
suStore:
    ld (ix+0),c
    ld (ix+1),b
    ld (ix+2),l
    ld (ix+3),h
    ld (ix+4),e
    ld (ix+5),d
    ret
suRead:
    ld c,(ix+0)
    ld b,(ix+1)
    ld a,b
    or c
    ret z
    ld l,(ix+2)
    ld h,(ix+3)
    ld e,(ix+4)
    ld d,(ix+5)
    ret
suRational:
    call suRead
    jr z,suZero
    dec bc
    ld a,b
    or c
    or (ix+6)
    or (ix+7)
    jp nz,tNo
    ret
suZero:
    ld hl,0
    ld de,1
    ret

; Merge like radicals. On cancellation move the final live term into
; the newly vacated slot. Do not write the bytes beyond the sentinel.
suInsert:
    ld a,h
    or l
    ret z
    push de
    push hl
    ld e,8
suFind:
    ld a,(ix+0)
    or (ix+1)
    jr z,suAppend
    ld a,(ix+0)
    cp c
    jr nz,suOther
    ld a,(ix+1)
    cp b
    jr z,suSame
suOther:
    dec e
    jp z,tNo
    push de
    ld de,6
    add ix,de
    pop de
    jr suFind
suAppend:
    pop hl
    pop de
    jr suUnitTerm
suSame:
    pop hl
    pop de
    call fKeep
    call suRead
    push bc
    call fPlus
    pop bc
    ld a,h
    or l
    jr nz,suStore
suDrop:
    push ix
suLast:
    ld a,(ix+6)
    or (ix+7)
    jr z,suRemove
    call suAdvance
    jr suLast
suRemove:
    push ix
    pop hl
    pop de
    ld bc,6
    ldir
    jp suErase

; Product in the field. sqrt(a)*sqrt(b) = s*g*sqrt((a/g)(b/g)),
; with g=gcd(|a|,|b|) and s=-1 only for two imaginary factors.
suProduct:
    ld hl,(suX)
    ld de,(suY)
suTimes:
    ld (suA),hl
    ld (suB),de
    ld ix,suWork
    call suErase
    ld ix,(suA)
suOuter:
    call suRead
    jr z,suSave
    ld (suFactor),bc
    ld (suN),hl
    ld (suD),de
    push ix
    ld ix,(suB)
suInner:
    call suRead
    jr z,suRowEnd
    push ix
    push bc
    ld bc,(suN)
    ld (fLeft),bc
    ld bc,(suD)
    ld (fBelow),bc
    call fTimes
    call fKeep
    pop de
    ld hl,(suFactor)
    call suRadProduct
    ld ix,suWork
    call suInsert
    pop ix
    call suAdvance
    jr suInner
suRowEnd:
    pop ix
    call suAdvance
    jr suOuter
suSave:
    ld hl,suWork
    ld de,(suA)
    ld ix,(suA)
suCopy:
    ld bc,suSize
    ldir
    ret
suRadProduct:
    push hl
    push de
    call absolute
    ex de,hl
    call absolute
    call gcd
    ex de,hl
    pop hl
    push hl
    call quot
    pop bc
    ex (sp),hl
    ld a,h
    and b
    push af
    call quot
    pop af
    ex (sp),hl
    push de
    pop bc
    pop de
    push bc
    push af
    call mul16
    pop af
    pop bc
    ld d,h
    ld e,l
    ld h,b
    ld l,c
    ld b,d
    ld c,e
    call m,negative
    ld de,1
    push bc
    call fTimes
    pop bc
    ret

; Conjugate one independent square root at a time. A negative d
; contains i. For positive d>1 use its least prime factor. The norm
; eliminates that generator, even in a sum of unlike radicals.
suReciprocal:
    ld (suX),ix
    push ix
    pop hl
    ld de,result+(suSize*11)
    ld (suY),de
    call suCopy
    call suOne
suDiv:
    ld a,12
    ld (suPass),a
suNorm:
    ld ix,(suY)
    call suRead
    jp z,badDiv
suLook:
    dec bc
    ld a,b
    or c
    jr nz,suSelect
    call suAdvance
    call suRead
    jr nz,suLook
    ld ix,(suY)
    call suRead
    bit 7,h
    jr z,suPositive
    call negative
    ex de,hl
    call negative
    ex de,hl
suPositive:
    ld (suN),de
    ld (suD),hl
    ld ix,(suX)
suQuot:
    call suRead
    jp z,suReturn
    push bc
    ld bc,(suN)
    ld (fLeft),bc
    ld bc,(suD)
    ld (fBelow),bc
    call fTimes
    pop bc
    call suStore
    call suAdvance
    jr suQuot
suSelect:
    ld hl,suPass
    dec (hl)
    jp z,tNo
    inc bc
    ld de,0
    bit 7,b
    jr nz,suChosen
    ld h,b
    ld l,c
    ld de,2
suTrial:
    push hl
    call divide
    ld a,b
    or c
    jr z,suSelectDone
    or a
    sbc hl,de
    pop hl
    jr c,suPrimeItself
    inc de
    jr suTrial
suPrimeItself:
    ex de,hl
    jr suChosen
suSelectDone:
    pop hl
suChosen:
    ld (suPrime),de
    ld hl,(suY)
    ld de,suConj
    call suCopy
    ld ix,suConj
    call suConjugate
    ld hl,(suX)
    ld de,suConj
    call suTimes
    ld hl,(suY)
    ld de,suConj
    call suTimes
    jp suNorm

suStar:
    call suComplex
    jp suReturn
suComplex:
    ld hl,0
    ld (suPrime),hl
suConjugate:
    call suRead
    ret z
    ld de,(suPrime)
    ld a,d
    or e
    jr nz,suPrimeTest
    bit 7,b
    jr z,suConjNext
    jr suChange
suPrimeTest:
    ld h,b
    ld l,c
    call absolute
    call divide
    ld a,b
    or c
    jr nz,suConjNext
suChange:
    ld l,(ix+2)
    ld h,(ix+3)
    call negative
    ld (ix+2),l
    ld (ix+3),h
suConjNext:
    call suAdvance
    jr suConjugate
suMagnitude:
    ld hl,(suTop)
    ld de,suConj
    call suCopy
    ld ix,suConj
    call suComplex
    ld hl,(suTop)
    ld de,suConj
    call suTimes
    jp suRoot
suReal:
    xor a
    jr suFilter
suImag:
    ld a,$80
suFilter:
    push af
    ld ix,suWork
    call suErase
    ld ix,(suTop)
suFilterMore:
    call suRead
    jr z,suFiltered
    pop af
    push af
    xor b
    jp m,suSkip
    push ix
    push hl
    ld h,b
    ld l,c
    call absolute
    ld b,h
    ld c,l
    pop hl
    ld ix,suWork
    call suInsert
    pop ix
suSkip:
    call suAdvance
    jr suFilterMore
suFiltered:
    pop af
    ld hl,suWork
    ld de,(suTop)
    ld ix,(suTop)
    jp suCopy

suPower:
    ld ix,(suY)
    call suRational
    ld ix,(suX)
    dec de
    ld a,d
    or e
    jr z,suInteger
    dec de
    ld a,d
    or e
    jp nz,tNo
    push hl
    call suRoot
    pop hl
suInteger:
    ld a,h
    or l
    jr nz,suSigned
    call suRead
    jp z,badDiv
    jp suOne
suSigned:
    push hl
    ld hl,(suX)
    ld de,(suY)
    call suCopy
    call suOne
    pop hl
    ld a,h
    or a
    push af
    call absolute
suBits:
    srl h
    rr l
    push hl
    call c,suProduct
    pop hl
    ld a,h
    or l
    jr z,suRaised
    push hl
    ld hl,(suY)
    ld de,(suY)
    call suTimes
    pop hl
    jr suBits
suRaised:
    pop af
    ld ix,(suTop)
    ret p
    jp suReciprocal

suRoot:
    call suRead
    ret z
    dec bc
    ld a,b
    or c
    or (ix+6)
    or (ix+7)
    jp nz,suNested
suRootTerm:
    ld a,h
    or l
    jp z,suErase
    push hl
    push de
    call absolute
    call splitSquare
    ld hl,(rad)
    ld de,(outside)
    pop bc
    push de
    push hl
    ld h,b
    ld l,c
    call splitSquare
    ld hl,(rad)
    pop de
    call mul16
    pop de
    pop bc
    bit 7,b
    call nz,negative
    push hl
    push de
    ld hl,(outside)
    ld de,(rad)
    call mul16
    ex de,hl
    pop hl
    pop bc
    jp suUnitTerm

; Principal square roots of a+b*sqrt(d). A rational square norm
; g^2=a^2-d*b^2 gives (a+g)/2 and (a-g)/2 as the two radicands.
; Keep the sign of b when the argument is complex. For a negative
; real argument take the root with positive imaginary part.
suAN = base+59
suAD = base+61
suGN = base+63
suGD = base+65
suSigns = base+67
suOffset = base+68
suAux = result+(suSize*11)
suNested:
    ld hl,(suTop)
    ld de,suConj
    call suCopy
    ld hl,0
    ld (suAN),hl
    inc hl
    ld (suAD),hl
    xor a
    ld (suOffset),a
    ld ix,suConj
suInspect:
    call suRead
    jr z,suNormed
    dec bc
    ld a,b
    or c
    jr nz,suNonReal
    ld (suAN),hl
    ld (suAD),de
    jr suInspectNext
suNonReal:
    ld a,(suOffset)
    or a
    jp nz,tNo
    inc bc
    ; bit 0: b<0, bit 1: d<0, bit 2: a radical was seen
    ld a,4
    bit 7,h
    jr z,suPosTerm
    inc a
suPosTerm:
    bit 7,b
    jr z,suDPos
    or 2
suDPos:
    ld (suOffset),a
    call negative
    call suStore
suInspectNext:
    call suAdvance
    jr suInspect
suNormed:
    ld hl,(suTop)
    ld de,suConj
    call suTimes
    call suRational
    bit 7,h
    jp nz,tNo
    call suRootTerm
    call suRational
    ld (suGN),hl
    ld (suGD),de
    ld a,(suOffset)
    ld b,a
    and 1
    add a,a
    bit 1,b
    jr nz,suBranchReady
    ld hl,(suAN)
    bit 7,h
    jr z,suBranchReady
    ; Both roots imaginary. Negate the smaller one iff b>0.
    xor 2
    srl a
suBranchReady:
    ld (suSigns),a
    call suParts
    ld ix,suAux
    call suParts
    call suRead
    jp z,suReturn
    ld ix,(suTop)
    call suInsert
    jp suReturn
suParts:
    ld hl,(suAN)
    ld de,(suAD)
    call fKeep
    ld hl,(suGN)
    ld de,(suGD)
    ld a,(suSigns)
    bit 7,a
    call nz,negative
    call fPlus
    call fKeep
    ld hl,1
    ld de,2
    call fTimes
    call suRootTerm
    ld hl,suSigns
    srl (hl)
    set 7,(hl)
    ret nc
    call suRead
    ret z
    call negative
    jp suStore

; Recombine the exact terms in a single expression over a common
; denominator. Rational terms precede radicals, then imaginary terms.
suOutput:
    ld hl,1
    ld (suDen),hl
    xor a
    ld (suSum),a
suLcm:
    call suRead
    jr z,suOrdered
    push de
    ld hl,(suDen)
    call reduce
    pop de
    call mul16
    ld (suDen),hl
    call suAdvance
    jr suLcm
suOrdered:
    ld ix,(suTop)
    call suRead
    jp z,suDone
    ld (suA),ix
    ld (suFactor),bc
suLeast:
    call suAdvance
    call suRead
    jr z,suEmit
    ld hl,(suFactor)
    or a
    sbc hl,bc
    jr c,suLeast
    ld (suA),ix
    ld (suFactor),bc
    jr suLeast
suEmit:
    ld ix,(suA)
    call suRead
    push hl
    ld hl,(suDen)
    call quot
    pop de
    call mul16
    ld a,h
    push af
    call absolute
    call mkInteger
    push af
    ld hl,(suFactor)
    call absolute
    call mkInteger
    cp 1
    call nz,mkRoot
    pop bc
    call mkTimes
    ld hl,(suFactor)
    bit 7,h
    jr z,suJoin
    push af
    ld bc,0
    ld a,'i'
    call tIntern
    pop bc
    call mkTimes
suJoin:
    ld c,a
    ld a,(suSum)
    ld b,a
    pop af
    bit 7,a
    ld a,'+'
    jr z,suPlus
    ld a,'-'
suPlus:
    call tMake
    ld (suSum),a
    ld ix,(suA)
    call suDrop
    jp suOrdered
suDone:
    ld hl,(suDen)
    call mkInteger
    ld c,a
    ld a,(suSum)
    ld b,a
    ld a,'/'
    jp tMake
#include "construct.inc"
#include "fractions.inc"
