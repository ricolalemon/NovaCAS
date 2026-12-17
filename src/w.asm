; Real inversion of a chain of functions. The fast tree pass already
; handled its polynomial and product cases. Rebuild the result cards
; only when that pass could not isolate X. All changes are local to X=.
#include "shared.inc"
.org mathSlot
    jp wMain
    jp tNo
    jp wExtra
#include "inverse.inc"
wMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld a,(special)
    cp 51
    ld hl,wResumeQuadratic
    jr z,wTestSolve
    call clearRows
    ld a,(tMark)
    ld (tCount),a
    ld a,'Y'
    call tag
    ld hl,tValue
    call card
    ld a,'X'
    call tag
    ld hl,wSolve
wTestSolve:
    call protect
    jr nc,wNewline
    ld de,unknown
    or a
    sbc hl,de
    add hl,de
    jr nz,wShowError
    ld a,37
    ld (nextBank),a
    jp doneEngine
wShowError:
    call puts
wNewline:
    call newline
    ld a,(tMark)
    ld (tCount),a
    ld a,'D'
    call tag
    ld hl,tDerivative
    call card
    ld a,4
    ld (base+62),a ; begin ordinary integration after the inverse pass
    ld a,23
    ld (nextBank),a
    jp doneEngine
; A top-level nonconstant product gives a union of independent solution
; families. Suppress the entire union on an unsupported branch.
wSolve:
    xor a
    ld (wVerified),a
    ld (wAny),a
    ld (wSmall),a
    ld (wGuest),a
    ld a,(tRoot)
    call wSplit
wSolved:
    ld a,(wAny)
    or a
    ret nz
    jp noRoots
; Follow every zero-bearing branch. Siblings contribute a domain,
; divisors contribute nonzero tests, exponents contribute positive
; tests. Conditions are evaluated at the proposed root, never at a
; sample point. A failed branch aborts the union via tNo.
wSplit:
    call tSafe
    push af
    call tGet
    jr z,wSplitConst
    pop de
    cp '*'
    jr z,wSplitTimes
    cp '/'
    jr z,wSplitDen
    cp '^'
    jr z,wSplitPower
    ld a,d
    jr wOne
wSplitDen:
    ld d,3
    jr wSplitFirst
wSplitPower:
    ld d,1
    jr wSplitFirst
wSplitConst:
    pop af
    or a
    ret nz
    jr wOne
wSplitTimes:
    ld a,b
    cp c
    jr z,wSplit
    or a
    jr z,wSame
    ld a,c
    or a
    jr z,wSkipFirst
    push bc
    ld d,0
    call wSplitFirst
    pop bc
wSkipFirst:
    ld a,b
    ld b,c
    ld c,a
wSame:
    ld d,0
wSplitFirst:
    ld hl,wGuest
    ld a,(hl)
    cp 24
    jp nc,tNo
    inc (hl)
    add a,a
    ld l,a
    ld h,0
    push de
    ld de,wContext
    add hl,de
    pop de
    ld (hl),c
    inc hl
    ld (hl),d
    ld a,b
    call wSplit
    ld hl,wGuest
    dec (hl)
    ret
wOne:
    ld (wHome),sp
    ld (wNode),a
    ld a,(tMark)
    ld (tCount),a
    xor a
    ld (wExponentGuard),a
    ld (wDenX),a
    ld (wCount),a
    ld (wRhs),a
    ld a,'K'
    ld (wWave),a
    ld a,'S'
    ld (wSign),a
    ld a,(wNode)
    or a
    jp z,wZeroBase
    ld a,36
    ld (wDepth),a
wLoop:
    ld hl,wDepth
    dec (hl)
    jp z,tNo
    ld a,(wNode)
    cp 4
    jp z,wResult
    call tGet
    jp z,tNo
    push af
    ld a,b
    ld (wNode),a
    ld a,c
    ld (wOther),a
    pop af
    cp 4
    jp c,wTrig
    jp z,wLog
    cp 5
    jp z,wExp
    cp 6
    jp z,wSqrt
    cp 7
    jp z,wInv
    ld (wSide),a
    cp '^'
    jp z,wMaybePower
wOrdinary:
    ; Strip a constant operand on either side, retaining the order
    ; for subtraction, division and exponentiation.
    ld a,c
    call wOperand
    jr nz,wLeft
    ld a,(wSide)
    cp '^'
    jp z,wPower
    cp '*'
    jr nz,wNotMul
    ld a,(wOther)
    or a
    jp z,tNo
    ld a,'/'
    jr wByRight
wNotMul:
    cp '/'
    jr nz,wAddSub
    ld a,(wOther)
    or a
    jp z,tNo
    ld a,'*'
    jr wByRight
wAddSub:
    xor 6 ; '+' and '-' differ by bits 1 and 2
wByRight:
    push af
    ld a,(wOther)
    ld c,a
    ld a,(wRhs)
    ld b,a
    pop af
    jp wBinary
wLeft:
    ld a,(wNode)
    call wOperand
    jr nz,wTwo
    ld a,(wNode)
    ld b,a
    ld a,(wOther)
    ld (wNode),a
    ld a,b
    ld (wOther),a
    ld a,(wSide)
    cp '+'
    jr z,wAddSub
    cp '*'
    jr z,wMulLeft
    cp '^'
    jp z,wBase
    cp '/'
    jr nz,wFlip
    ld a,b
    or a
    jp z,tNo
    call wNonzero
    ld a,(wOther)
    ld b,a
    ld a,'/'
wFlip:
    push af
    ld a,(wRhs)
    ld c,a
    pop af
wBinary:
    call tMake
    jp wSave
wMulLeft:
    ld a,b
    or a
    jp z,tNo
    ld a,'/'
    jr wByRight
wTwo:
    ld a,(wSide)
    cp '*'
    jp z,wProduct
    cp '/'
    jp nz,wPolyTry
    ld a,(wRhs)
    or a
    jp nz,wMobius
    ld a,(wDenX)
    or a
    jr z,wDenGuard
    ld b,a
    ld a,3
    call wKeep
wDenGuard:
    ld a,(wOther)
    ld (wDenX),a
    jp wLoop
wProduct:
    ld a,(wRhs)
    or a
    jp nz,wPolyTry
    ld a,(wOther)
    call wNeverZero
    jp z,wLoop
    ld a,(wNode)
    call wNeverZero
    jp nz,tNo
    ld a,(wOther)
    ld (wNode),a
    jp wLoop
wNeverZero:
    call tGet
    cp 5
    ret z
    cp 7
    ret

; Constant leaves, signed leaves and ratios of nonzero literal denominators.
; Never cancel a symbolic multiplier merely because it looks constant.
wOperand:
    ld hl,wSide
    ld d,a
    ld a,(hl)
    cp '+'
    jr z,wTryExpr
    cp '-'
    ld a,d
    jr nz,wConst
wTryExpr:
    ld a,d
wExprConst:
    call tSafe
    call tGet
    ret z
    cp 'X'
    jr z,wNotC
    push bc
    ld a,b
    call wExprConst
    pop bc
    ret nz
    ld a,c
    jr wExprConst
wConst:
    call tSafe
    call tGet
    ret z
    cp '-'
    jr nz,wFraction
    ld a,b
    or a
    ret nz
    ld a,c
    jr wConst
wFraction:
    cp '/'
    ret nz
    ld a,c
    or a
    jr z,wNotC
    push bc
    call tGet
    pop bc
    ret nz
    ld a,b
    jr wConst
wNotC:
    or 1
    ret
wLog:
    ld a,(wRhs)
    or a
    ld a,1
    jp z,wSave
    ld a,(wRhs)
    call tGet
    cp 4
    ld a,b
    jp z,wSave
    ld a,5
    jr wUnary
wExp:
    call wPositive
    ld a,(wRhs)
    dec a
    jp z,wSave
    inc a
    call tGet
    cp 5
    ld a,b
    jp z,wSave
    ld a,4
    jr wUnary
wSqrt:
    call wNonneg
    ld a,(wRhs)
    or a
    jp z,wSave
    cp 1
    jp z,wSave
    ld b,a
    ld c,2
    ld a,'^'
    jp wBinary
wInv:
    call wNonzero
    ld a,7
wUnary:
    ld d,a
    ld a,(wRhs)
    ld b,a
    ld c,0
    ld a,d
    call tMake
    jr wSave
; On the zero fibre of U^V, invert U and retain V>0. Test it
; only after X is known, including the domain of V itself. No
; logarithm may be taken before the U=0 boundary has been checked.
wMaybePower:
    ld a,(wRhs)
    or a
    jr z,wPowerZero
    cp 1
    jp nz,wOrdinary
    ld a,b
    cp c
    jp nz,wOrdinary
    ; For real u^u=1, u=1. u=0 is excluded and (-1)^(-1)=-1.
    jp wLoop
wPowerZero:
    ld a,(wExponentGuard)
    or a
    jr z,wSinglePower
    ld a,c
    call tGet
    jp nz,tNo
    jp wLoop
wSinglePower:
    ld a,c
    ld (wExponentGuard),a
    ld a,b
    or a
    jr z,wZeroBase
    call tGet
    jp z,wImpossible
    jp wLoop
wZeroBase:
    ld a,4
    ld (wRhs),a
    jp wResult
wBase:
    ; Constant positive integer base other than 1.
    ld a,b
    cp 2
    jp c,tNo
    call tGet
    jp nz,tNo
    call wPositive
    ld a,(wRhs)
    dec a
    jr z,wSave
    ld a,(wOther)
    ld b,a
    ld a,(wRhs)
    ld c,a
    ld hl,wLogRatio
    call tRun
wSave:
    call wFold
    ld (wRhs),a
    jp wLoop
wLogRatio: .db "v",4,"u",4,"/",0
wPower:
    ld a,(wOther)
    call tGet
    jr z,wExponent
    cp '-'
    jp nz,tNo
    inc b
    dec b
    jp nz,tNo
    ld a,c
    ld (wOther),a
    call wNonzero
    ld a,(wRhs)
    ld b,a
    ld c,0
    ld a,7
    call tMake
    ld (wRhs),a
    ld a,(wOther)
    call tGet
    jp nz,tNo
wExponent:
    ld a,b
    or c
    jp z,tNo
    ld a,(wRhs)
    or a
    jp z,wLoop
    bit 0,c
    jr nz,wOdd
    call wNonneg
    ld a,(wRhs)
    cp 1
    jr z,wWithSign
    ld a,(wOther)
    cp 2
    jr nz,wEven
    ld a,(wRhs)
    ld b,a
    ld c,0
    ld a,6
    call tMake
    jr wWithSign
wEven:
    call wRadical
wWithSign:
    call wSigned
    jr wSave
wOdd:
    call wRadical
    jr wSave
wRadical:
    ld a,(wOther)
    ld b,a
    ld a,(wRhs)
    ld c,a
    ld a,'e'
    jp tIntern
; Multiplying by a named independent sign avoids ambiguous nested ±.
wSigned:
    push af
    ld hl,wSign
    ld a,(hl)
    cp 'W'
    jp nc,tNo
    inc (hl)
    ld bc,0
    call tIntern
    ld b,a
    pop de
    ld c,d
    ld a,'*'
    jp tMake
wTrig:
    ld (wSide),a
    cp 3
    call nz,wUnit
    ld hl,wWave
    ld a,(hl)
    cp 'F'
    jp c,tNo
    dec (hl)
    ld bc,0
    call tIntern
    push af
    ld bc,0
    ld a,'a'
    call tIntern
    pop bc
    ld c,a                 ; B=K, C=PI
    ld a,(wRhs)
    or a
    jr nz,wTrigFull
    ld a,(wSide)
    cp 2
    ld hl,wZeroS
    jr nz,wRecipe
    ld hl,wZeroC
wRecipe:
    call tRun
    jp wSave
wTrigFull:
    push bc
    ld b,a
    ld c,0
    ld a,(wSide)
    add a,'a'
    call tIntern
    push af
    ld a,(wSide)
    cp 2
    jr z,wCosFull
    cp 3
    jr z,wTanFull
    ; z = K*pi + (-1)^K * asin(r)
    pop de
    pop bc
    push bc
    ld c,b
    ld b,d
    ld hl,wParity
    call tRun
    push af
wTanFull:
    pop de
    pop bc
    push de
    ld a,'*'
    call tMake
    jr wOffset
wCosFull:
    pop af
    call wSigned
    pop bc
    push af
    ld hl,wCosPeriod
    call tRun
wOffset:
    ld b,a
    pop de
    ld c,d
    ld a,'+'
    call tMake
    jp wSave
wZeroS: .db "uv*",0
wZeroC: .db "mu*l+v*m/",0
wCosPeriod: .db "mu*v*",0
wParity: .db "kl-v^u*",0

; Save a predicate on the RHS before replacing it with its inverse.
; Reject impossible constants immediately. Unknown symbolic signs stay
; as explicit conditions on the corresponding integer/sign parameters.
wPositive:
    ld a,1
    jr wGuard
wNonneg:
    ld a,2
    jr wGuard
wNonzero:
    ld a,3
    jr wGuard
wUnit:
    ld a,4
wGuard:
    ; A preceding quadratic reduction may have compared *both*
    ; algebraic targets with the exact range of this outer function.
    ld hl,wVerified
    bit 0,(hl)
    res 0,(hl)
    ret nz
    ld hl,wRhs
    ld b,(hl)
wGuardAt:
    cp 3
    jr nz,wCheckAt
    push bc
    ld a,b
    call tGet
    cp '^'
    jr z,wCheckBase
    pop bc
    jr wCheckNonzero
wCheckBase:
    pop hl
wCheckNonzero:
    ld a,b
    cp 4
    jr nz,wCheckArg
    ld a,(wRhs)
    ld b,a
wCheckArg:
    ld a,3
wCheckAt:
    ld (wTest),a
    ld a,b
    ld (wCheck),a
    call wEval
    jr c,wUnknown
    ld a,(wTest)
    cp 4
    jr z,wMagnitude
    cp 3
    jr z,wNeZero
    bit 7,h
    jr nz,wImpossible
    cp 2
    ret z
wNeZero:
    ld a,h
    or l
    ret nz
    jr wImpossible
wMagnitude:
    call absolute
    or a
    sbc hl,de
    ret c
    ret z
wImpossible:
    ld sp,(wHome)
    ret
wUnknown:
    ld a,(wCheck)
    call tGet
    cp 6
    jr z,wTestSqrt
    cp 4
    jr z,wTestLog
    cp 1
    jr z,wTrigTest
    cp 2
    jr z,wTrigTest
    cp 5
    jp nz,wRecord
    ld a,(wTest)
    cp 4
    ret nz
    ld a,b
    call wEval
    jp c,wRecord
    ; |exp(z)|<=1 iff z<=0.
    bit 7,h
    ret nz
    ld a,h
    or l
    ret z
    jr wImpossible
; On its domain sqrt(U) is positive exactly when U>0.
; For ln(U), compare U to 1, never approximate the logarithm.
wTestSqrt:
    ld a,(wTest)
    cp 2
    ret z
    cp 4
    jp z,wRecord
    jp wPositiveAt
wTestLog:
    ld a,(wTest)
    cp 4
    jp z,wRecord
    ld a,b
    call wEval
    jp c,wRecord
    or a
    sbc hl,de
    jp z,wSignZero
    jp c,wSignNegative
    ret
; Prove sine/cosine signs from a rational argument. The strict
; bounds 3 < pi < 22/7 suffice on the first few half periods.
wTrigTest:
    ld c,a
    ld a,(wTest)
    cp 4
    ret z
    push bc
    ld a,b
    call wEval
    pop bc
    jp c,wRecord
    ld a,h
    ld (wCandidate),a
    call absolute
    dec c
    jr nz,wCosTest
    ld a,h
    or l
    jr z,wSignZero
    ; Compare to 3d without overflowing for large denominators.
    or a
    sbc hl,de
    jr c,wSinInside
    sbc hl,de
    jr c,wSinInside
    sbc hl,de
    jr c,wSinInside
    jp nz,wRecord
wSinInside:
    ld a,(wCandidate)
    or a
    ret p
    jr wSignNegative
wCosTest:
    or a
    sbc hl,de
    ret c
    ret z
    sbc hl,de
    jp c,wRecord
    sbc hl,de
    jr c,wSignNegative
    sbc hl,de
    jr c,wSignNegative
    jp nz,wRecord
wSignNegative:
    ld a,(wTest)
    cp 3
    ret z
    jp wImpossible
wSignZero:
    ld a,(wTest)
    cp 2
    ret z
    jp wImpossible
wRecord:
    ld a,(wCheck)
    ld b,a
    ld a,(wTest)
wKeep:
    ld c,a
    ld a,(wCount)
    ld hl,wList
    ld d,a
    or a
    jr z,wNewTest
wPriorTest:
    ld a,(hl)
    inc hl
    cp b
    jr nz,wSkipTest
    ld a,(hl)
    cp c
    ret z
wSkipTest:
    inc hl
    dec d
    jr nz,wPriorTest
wNewTest:
    ld a,(wCount)
    cp 12
    jp nc,tNo
    inc a
    ld (wCount),a
    ld (hl),b
    inc hl
    ld (hl),c
    ret
wResult:
    ld a,(wExponentGuard)
    or a
    jr z,wGuestCheck
    push af
    call wDomain
    pop bc
    call wPositiveAt
wGuestCheck:
    ld a,(wGuest)
    or a
    jr z,wGuestDone
    ld b,a
    ld hl,wContext
wNextGuest:
    push bc
    ld b,(hl)
    inc hl
    ld c,(hl)
    inc hl
    push hl
    push bc
    ld a,b
    call wDomain
    pop bc
    ld a,c
    or a
    call nz,wGuardAt
    pop hl
    pop bc
    djnz wNextGuest
wGuestDone:
    ld a,(wDenX)
    or a
    jr z,wAccepted
    call wDomain
    ld a,(wDenX)
    cp 4
    jr nz,wDenExpr
    ld a,(wRhs)
wDenExpr:
    ld b,a
    ld a,3
    call wGuardAt
wAccepted:
    ld a,(wCount)
    or a
    jr nz,wAppend
    ld a,(wRhs)
    cp 4
    jr nc,wAppend
    ld b,a
    inc b
    xor a
    scf
wMakeBit:
    rla
    djnz wMakeBit
    ld hl,wSmall
    ld b,a
    and (hl)
    ret nz
    ld a,b
    or (hl)
    ld (hl),a
wAppend:
    ld a,(wAny)
    or a
    ld hl,wOr
    call nz,puts
    ld a,1
    ld (wAny),a
    ld a,(wRhs)
    cp 4
    jr nz,wConcrete
    ld hl,wAllReal
    call puts
    jr wPred
wConcrete:
    call tOutput
    ld a,(wSign)
    sub 'S'
    jr z,wPred
    ld b,a
    ld c,'S'
wSigns:
    ld a,' '
    call put
    ld a,c
    call put
    ld hl,wPlusMinus
    call puts
    inc c
    djnz wSigns
wPred:
    ld a,(wCount)
    or a
    ret z
    ld b,a
    ld hl,wList
wPredNext:
    push bc
    ld b,(hl)
    inc hl
    ld c,(hl)
    inc hl
    push hl
    push bc
    ld hl,wIf
    call puts
    ld a,c
    cp 4
    jr nz,wOrd
    ld hl,wAbs
    call puts
wOrd:
    ld a,b
    call tOutput
    pop bc
    ld a,c
    dec a
    ld hl,wConditions
    call wString
    pop hl
    pop bc
    djnz wPredNext
    ret
wAllReal: .db "ALL",0
wConditions: .dw wGt,wGe,wNe,wLe
wOr: .db " OR ",0
wIf: .db " IF ",0
wAbs: .db "ABS(",0
wGt: .db ">0",0
wGe: .db ">=0",0
wNe: .db "!=0",0
wLe: .db ")<=1",0
wPlusMinus: .db "=#1",0
wExtra:
    sub 'a'
    ld hl,wNames
    push af
    push bc
    call wString
    pop bc
    pop af
    or a
    ret z
    cp 4
    jr nz,wSingle
    push bc
    ld a,b
    call tOutput
    ld a,','
    call put
    pop bc
    ld b,c
wSingle:
    ld a,b
    call tOutput
    jp endBracket
wString:
    add a,a
    ld e,a
    ld d,0
    add hl,de
    ld e,(hl)
    inc hl
    ld d,(hl)
    ex de,hl
    jp puts
wNames: .dw wPi,wAs,wAc,wAt,wRad
wPi: .db "PI",0
wAs: .db "ASIN(",0
wAc: .db "ACOS(",0
wAt: .db "ATAN(",0
wRad: .db "ROOT(",0
#define INVERTER
#include "eval.inc"
; Invert (a*U+b)/(c*U+d)=r for a shared subtree U. Require a nonzero
; determinant before dividing, so the excluded pole cannot become a root.
wMobius:
    ld a,(wNode)
    call wAffine
    ld (wCore),a
    ld (wA),bc
    ld a,(wOther)
    call wAffine
    ld hl,wCore
    cp (hl)
    jp nz,tNo
    ld (wNode),a
    ld (wC),bc
    ld a,(wA)
    ld b,a
    ld a,(wD)
    ld c,a
    ld a,'*'
    call tMake
    push af
    ld a,(wB)
    ld b,a
    ld a,(wC)
    ld c,a
    ld a,'*'
    call tMake
    pop bc
    ld c,a
    ld a,'-'
    call tMake
    call wEval
    jp c,tNo
    ld a,h
    or l
    jp z,tNo
    ld a,(wD)
    ld b,a
    ld a,(wRhs)
    ld c,a
    ld a,'*'
    call tMake
    ld b,a
    ld a,(wB)
    ld c,a
    ld a,'-'
    call tMake
    push af
    ld a,(wC)
    ld b,a
    ld a,(wRhs)
    ld c,a
    ld a,'*'
    call tMake
    ld c,a
    ld a,(wA)
    ld b,a
    ld a,'-'
    call tMake
    call wFold
    ld (wRhs),a
    call wNonzero
    pop bc
    ld a,(wRhs)
    ld c,a
    ld a,'/'
    call tMake
    jp wSave
; Return core A, offset B, slope C (little-endian pair in memory).
wAffine:
    push af
    call tGet
    cp '+'
    jr z,wSplitAdd
    cp '-'
    jr nz,wNoAdd
wSplitAdd:
    push af
    push bc
    ld a,c
    call wConst
    pop bc
    jr nz,wSkipAdd
    pop af
    pop hl
    push bc
    ld b,0
    call tMake
    pop bc
    ld (wOffsetC),a
    ld a,b
    jr wSlope
wSkipAdd:
    pop af
wNoAdd:
    xor a
    ld (wOffsetC),a
    pop af
wSlope:
    push af
    call tGet
    cp '*'
    jr nz,wNoSlope
    push bc
    ld a,b
    call wConst
    pop bc
    jr nz,wNoSlope
    pop hl
    ld a,c
    ld c,b
    jr wAffDone
wNoSlope:
    pop af
    ld c,1
wAffDone:
    ld hl,wOffsetC
    ld b,(hl)
    ret

; A root of one factor must be in the original domain of its partner.
; Evaluate simple arithmetic conditions at the proposed X when possible.
wDomain:
    call tSafe
    call tGet
    ret z
    cp 'X'
    ret z
    push bc
    push af
    ld a,b
    call wDomain
    pop af
    pop bc
    cp 4
    jp z,wPositiveAt
    cp 6
    jr z,wRadAt
    cp 7
    jr z,wRecAt
    cp 3
    jr z,wTanAt
    cp 9
    ret c
    push af
    push bc
    ld a,c
    call wDomain
    pop bc
    pop af
    cp '/'
    jr nz,wNotDivide
    ld b,c
    jr wRecAt
wNotDivide:
    cp '^'
    ret nz
    push bc
    ld a,c
    call wEval
    pop bc
    jr c,wRealPower
    bit 7,h
    jr nz,wNegPower
    ld a,h
    or l
    jr z,wRecAt
    bit 0,e
    ret nz
    jr wRadAt
wNegPower:
    bit 0,e
    jr z,wPositiveAt
    jr wRecAt
; Real variable power on U>0, extended by 0^v=0 for v>0.
; For exact integer exponents the ordinary signed rule above applies.
wRealPower:
    push bc
    ld a,b
    call wEval
    pop bc
    jr c,wPositiveAt
    bit 7,h
    jp nz,wImpossible
    ld a,h
    or l
    ret nz
    ld b,c
wPositiveAt:
    ld a,1
    jp wGuardAt
wRadAt:
    ld a,2
    jp wGuardAt
wTanAt:
    ld a,2
    ld c,0
    call tMake
    ld b,a
wRecAt:
    ld a,3
    jp wGuardAt

; A union of product branches has a live recursive continuation on
; the software stack. Only a single isolated branch can suspend it.
wPolyTry:
    ld a,(wGuest)
    or a
    jp nz,tNo
    ld a,50
    ld (nextBank),a
    jp doneEngine
wResumeQuadratic:
    ld a,(wTwin)
    inc a
    jr z,wSingleTarget
    ; Only one chain remains, with structurally certified univariate
    ; steps. Restore the inherited signs and guards before its sibling.
    ld hl,(wNode)
    push hl
    ld hl,(wSign)
    push hl
    ld hl,(wDepth)
    push hl
    ld a,(tCount)
    push af
    call wReenter
    pop af
    ld (tCount),a
    pop hl
    ld (wDepth),hl
    pop hl
    ld (wSign),hl
    pop hl
    ld (wNode),hl
    ld a,(wTwin)
    ld (wRhs),a
wSingleTarget:
    call wReenter
    jp wSolved
wReenter:
    ld (wHome),sp
    ld a,(wA)
    or a
    jp z,wLoop
    ld b,a
    ld a,2
    call wGuardAt
    jp wLoop
