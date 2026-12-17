; Search for a nonconstant subexpression U of a term F. Compute dU/dX
; using the same DAG as the derivative card. Factor F/(dU/dX), collect
; numeric scales, then reject if any original X is still free. A successful
; trial calls the regular integrator using X as a *bound* dummy variable.
#include "shared.inc"
#include "change.inc"
.org mathSlot
    ld (oldsp),sp
    ld sp,stacktop
    ld a,(uState)
    or a
    jp z,uSearch
    cp 2
    jr z,uPop
    ld a,(uTerm)
    call tGet
    cp '+'
    jr z,uSplit
    cp '-'
    jp nz,uFirst
uSplit:
    ld d,a
    ld a,(uStack)
    cp 8
    jp nc,uUnsolved
    ld a,b
    ld (uTerm),a
    ld a,(uMinus)
    ld b,a
    ld a,d
    cp '-'
    jr nz,uSame
    ld a,b
    xor 1
    ld b,a
uSame:
    ld a,(uStack)
    call uSlot
    ld (hl),c
    inc hl
    ld (hl),b
    ld hl,uStack
    inc (hl)
    jr uSplitLeft
uSlot:
    add a,a
    ld l,a
    ld h,0
    ld de,uPending
    add hl,de
    ret
uPop:
    ld hl,uStack
    dec (hl)
    ld a,(hl)
    call uSlot
    ld a,(hl)
    ld (uTerm),a
    inc hl
    ld a,(hl)
    ld (uMinus),a
uSplitLeft:
    ld a,(uTerm)
    call tGet
    cp '+'
    jr z,uSplit
    cp '-'
    jr z,uSplit
uDirect:
    xor a
    ld (uLate),a
    ; Collapse adjacent copies on the pending stack before dispatch.
    ; Both the DAG handle and the sign must agree.
    ld a,(uMark)
    ld (tCount),a
    ld hl,uGroupCopies
    call protect
    jp c,uUnsolved
    jr uSend
uGroupCopies:
    ld a,1
    ld (uCopies),a
uDuplicate:
    ld a,(uStack)
    or a
    ret z
    dec a
    call uSlot
    ld a,(uTerm)
    cp (hl)
    ret nz
    inc hl
    ld a,(uMinus)
    cp (hl)
    ret nz
    ld hl,uStack
    dec (hl)
    ld a,(uCopies)
    call tGet
    inc bc
    call tConst
    ld (uCopies),a
    ld a,(tCount)
    ld (uMark),a
    jr uDuplicate
uSend:
    xor a
    ld (uVar),a
    ld a,(uTerm)
    ld (uExpr),a
    ld (uOriginal),a
    ld a,(uMark)
    ld (uOrigMark),a
    ld (tCount),a
    jp uDispatch
uFirst:
    xor a
    ld (uPass),a
uRestart:
    ld a,(uTerm)
    ld (uNext),a
uSearch:
    ld hl,uNext
    ld a,(hl)
    cp 5
    jp c,uRetryForm
    dec (hl)
    ld a,(hl)
    ld (uVar),a
    call tGet
    jr z,uSearch
    ld hl,uAttempts
    dec (hl)
    jp m,uUnsolved
    ld a,(uMark)
    ld (tCount),a
    xor a
    ld (uInnerKind),a
    ld (uNorm),a
    ld hl,uTry
    call protect
    jr nc,uDispatch
    ; Preserve the cheap structural match as the first choice. Only
    ; re-enter on a miss after seeing an additive factor. The retry
    ; never mutates nodes of the original DAG or earlier output cards.
    ld hl,uNorm
    ld a,(hl)
    or a
    jr z,uInnerRetry
    inc (hl)
    ld a,(uMark)
    ld (tCount),a
    ld hl,uTryDiff
    call protect
    jr nc,uDispatch
    xor a
    ld (uNorm),a
uInnerRetry:
    ; If V in LN(V) is a product, retry with its factors exposed.
    ; In particular V'/V can have a constant common factor with F.
    ld a,(uInnerKind)
    cp 4
    jr nz,uSearch
    ld a,(uInner)
    call tGet
    cp '*'
    jr z,uRetry
    cp '/'
    jr z,uRetry
    cp '^'
    jr nz,uSearch
uRetry:
    ld a,(uMark)
    ld (tCount),a
    ld a,255
    ld (uInner),a
    ld hl,uTryDiff
    call protect
    jr c,uSearch
uDispatch:
    ld hl,uCalls
    dec (hl)
    jp m,uUnsolved
    xor a
    ld (uState),a
    ld a,23
    ld (nextBank),a
    jp doneEngine
uUnsolved:
    ld a,(uLate)
    or a
    jr nz,uSeries
    inc a
    ld (uLate),a
    ld hl,(uOriginal)
    ld (uTerm),hl
    ld a,l
    call tGet
    cp '^'
    jr z,uTryMore
    cp '*'
    jr z,uTryMore
    cp '/'
    jr z,uTryMore
    cp 7
    jr z,uTryMore
    cp 5
    jr nz,uSeries
    ld a,34
    jr uLateBank
uTryMore:
    ld a,33
uLateBank:
    ld (nextBank),a
    jp doneEngine
uSeries:
    ; No partial sum on a miss. Construct the local coefficient system
    ; for the whole original expression at a symbolic regular centre.
    ld a,26
    ld (nextBank),a
    jp doneEngine

uTry:
    ld a,(uTerm)
    call uContains
    jp nz,tNo
    ld a,(uVar)
    call tGet
    cp 4
    jr z,uHasInner
    cp 6
    jr z,uHasInner
    xor a
    ld b,255
uHasInner:
    ld (uInnerKind),a
    ld a,b
    ld (uInner),a
uTryDiff:
    ld a,(uVar)
    call tDiff
    or a
    jp z,tNo
    push af
    xor a
    ld (uSign),a
    ld hl,uFactors
    ld de,uFactors+1
    ld bc,95
    ld (hl),a
    ldir
    ld a,(uTerm)
    ld d,1
    call uTake
    pop af
    ld d,-1
    call uTake
    ld a,1
    ld (uNum),a
    ld (uDen),a
    ld (uScaleN),a
    ld (uScaleD),a
    ld a,(tCount)
    ld (uMax),a
    xor a
uNextFactor:
    ld (uIndex),a
    ld hl,uMax
    cp (hl)
    jp nc,uReady
    call uAt
    ld a,(hl)
    or a
    call nz,uBuildFactor
    ld a,(uIndex)
    inc a
    jr uNextFactor
uReady:
    ld a,(uNum)
    ld b,a
    ld a,(uDen)
    ld c,a
    ld a,'/'
    call tMake
    ld (uExpr),a
    ; A final pass with U=X collects constants in products/quotients.
    ; Refuse an identity retry with no change in the integrand.
    ld hl,uVar
    ld b,a
    ld a,(hl)
    cp 4
    jr nz,uReduced
    ld a,(uTerm)
    cp b
    jp z,tNo
uReduced:
    ; Cancel integer constants before presenting the answer.
    ld a,(uScaleN)
    call tGet
    ret nz
    push bc
    ld a,(uScaleD)
    call tGet
    pop hl
    ret nz
    ld d,b
    ld e,c
    call reduce
    push de
    ld b,h
    ld c,l
    call tConst
    ld (uScaleN),a
    pop bc
    call tConst
    ld (uScaleD),a
    ret

; Only use actual subexpressions. The optional left and right children
; always have smaller handles than their parents.
uContains:
    call tSafe
    ld hl,uVar
    cp (hl)
    ret z
    ret c
    call tGet
    jr z,uNoChild
    push bc
    ld a,b
    call uContains
    pop bc
    ret z
    ld a,c
    jr uContains
uNoChild:
    or 1
    ret

; Signed exponent multiset, indexed by the canonical DAG handle. Do
; not distribute through sums or assume unrelated factors are equal.
uAt:
    ld l,a
    ld h,0
    ld bc,uFactors
    add hl,bc
    ret
uTake:
    call tSafe
    ld hl,uVar
    cp (hl)
    jr z,uStore
    ld hl,uInner
    cp (hl)
    jr z,uStore
    push af
    push de
    call tGet
    pop de
    cp '*'
    jr z,uPair
    cp '/'
    jr z,uPair
    cp 7
    jr z,uRecip
    cp '-'
    jr z,uNeg
    cp '+'
    jp z,uSumAtom
    cp '^'
    jr z,uPower
uAtom:
    pop af
uStore:
    or a
    jp z,tNo
    cp 1
    ret z
    call uAt
    ld a,(hl)
    add a,d
    jp pe,tNo
    cp 128
    jp z,tNo
    ld (hl),a
    ret
uPair:
    pop hl
    push de
    push bc
    push af
    ld a,b
    call uTake
    pop af
    pop bc
    pop de
    ld b,c
    cp '/'
    jr z,uInvert
    ld a,b
    jr uTake
uRecip:
    pop hl
uInvert:
    ld a,d
    neg
    ld d,a
    ld a,b
    jr uTake
uNeg:
    inc b
    dec b
    jp nz,uSumAtom
    pop hl
    ld a,d
    and 1
    ld hl,uSign
    xor (hl)
    ld (hl),a
    ld a,c
    jr uTake
uPower:
    push de
    push bc
    ld a,c
    call tGet
    jr z,uExpLit
    cp '-'
    jr nz,uOpq
    inc b
    dec b
    jr nz,uOpq
    ld a,c
    call tGet
    jr nz,uOpq
    ld a,b
    or a
    jp nz,tNo
    ld a,c
    cp 32
    jp nc,tNo
    or a
    jp z,tNo
    pop hl
    pop de
    ld a,d
    neg
    ld d,a
    push de
    push hl
uExpLit:
    inc b
    dec b
    jr nz,uOpq
    ld a,c
    cp 32
    jr nc,uOpq
    or a
    jr z,uOpq
    ld b,a
    pop hl
    pop de
    xor a
uMulExp:
    add a,d
    jp pe,tNo
    cp 128
    jp z,tNo
    djnz uMulExp
    ld d,a
    pop af
    ld a,h
    jp uTake
uOpq:
    pop bc
    pop de
    jp uAtom

; Re-express the remaining factors. When U=LN(V), powers of V become
; EXP(n*U), including the Jacobian V. Likewise U=SQRT(V) implies V=U².
uBuildFactor:
    ld d,a
    ld a,(uInnerKind)
    cp 4
    jr nz,uOrdinary
    ld a,(uIndex)
    ld hl,uInner
    cp (hl)
    jr nz,uOrdinary
    ld a,d
    push af
    call uMagnitude
    ld b,a
    ld c,4
    ld a,'*'
    call tMake
    pop de
    bit 7,d
    jr z,uExpPos
    ld b,0
    ld c,a
    ld a,'-'
    call tMake
uExpPos:
    ld b,a
    ld c,0
    ld a,5
    call tMake
    ld hl,uNum
    jr uAppend
uOrdinary:
    push de
    ld a,(uIndex)
    call tGet
    jr z,uConstant
    ld a,(uIndex)
    pop de
    push de
    ld h,a
    ld a,d
    cp 2
    ld a,h
    jr nz,uCommon
    call uComplement
    jr nc,uCommon
    pop de
    ld hl,uNum
    jr uAppend
uCommon:
    call uRewrite
    ld hl,uNum
    jr uGroup
uConstant:
    ld a,(uIndex)
    ld hl,uScaleN
uGroup:
    pop de
    bit 7,d
    jr z,uTopFactor
    inc hl
uTopFactor:
    push hl
    push af
    ld a,d
    call uMagnitude
    pop bc
    ld c,a
    ld a,'^'
    call tMake
    pop hl
uAppend:
    push hl
    ld b,(hl)
    ld c,a
    ld a,'*'
    call uMultiply
    pop hl
    ld (hl),a
    ret
uMagnitude:
    or a
    jp p,uAbs
    neg
uAbs:
    ld b,0
    ld c,a
    jp tConst
uRewrite:
    call tSafe
    ld hl,uVar
    cp (hl)
    jr nz,uNotBound
    ld a,4
    ret
uNotBound:
    ld hl,uInner
    cp (hl)
    jr nz,uUnbound
    ld a,(uInnerKind)
    cp 4
    ld bc,$0400
    ld a,5
    jp z,tMake
    ld c,2
    ld a,'^'
    jp tMake
uUnbound:
    cp 4
    jp z,tNo
    push af
    call tGet
    jr nz,uChildren
    pop af
    ret
uChildren:
    pop de
    push af
    push bc
    ld a,b
    call uRewrite
    pop bc
    push af
    ld a,c
    call uRewrite
    pop bc
    ld c,a
    pop af
    jp tMake
#define MAKE_ONLY
#define NUMBERS_ONLY
#include "simplify.inc"

; Once per term, expose further candidates by rewriting identities in
; the original variable. No expansion of non-integral powers or changes
; of log branches. Never retry a rewritten expression indefinitely.
uPass = base+64
uRetryForm:
    ld a,(uPass)
    or a
    jp nz,uUnsolved
    inc a
    ld (uPass),a
    ld a,(uMark)
    ld (tCount),a
    ld hl,uAlt
    call protect
    jp c,uUnsolved
    jp uRestart
uAlt:
    ld a,(uTerm)
    call uExpose
    ld hl,uTerm
    cp (hl)
    jp z,tNo
    ld (hl),a
    ld a,(tCount)
    ld (uMark),a
    ret
uExpose:
    call tSafe
    push af
    call tGet
    jr z,uAsIs
    cp 'X'
    jr z,uAsIs
    pop de
    push af
    push bc
    ld a,b
    call uExpose
    pop bc
    push af
    ld a,c
    call uExpose
    pop bc
    ld c,a
    pop af
    cp 3
    jr z,uTangent
    cp 5
    jr z,uExpArg
    cp '^'
    jp nz,tMake
    push bc
    ld a,c
    call tGet
    jr nz,uKeepPower
    ld a,b
    or a
    jr nz,uKeepPower
    ld a,c
    cp 4
    jr c,uKeepPower
    srl a
    jr c,uKeepPower
    ld c,a
    call tConst
    pop bc
    ld c,a
    ld a,'^'
    call tMake
    ld b,a
    ld c,2
    ld a,'^'
    jp tMake
uKeepPower:
    pop bc
    ld a,'^'
    jp tMake
uAsIs:
    pop af
    ret
uTangent:
    ; A constant tangent cannot supply a Jacobian. Expanding it would
    ; repeat the entire search with an equivalent constant coefficient.
    push bc
    ld a,b
    call tDiff
    pop bc
    or a
    ld a,3
    jp z,tMake
    ld hl,uTangentRule
    jp tRun
uTangentRule: .db "u",1,"u",2,"/",0
uExpArg:
    push bc
    ld a,b
    call tGet
    cp '*'
    jr nz,uKeepExp
    push bc
    ld a,b
    call tGet
    pop bc
    jr z,uHasCoef
    push bc
    ld a,c
    call tGet
    pop bc
    jr nz,uKeepExp
    ld a,c
    ld c,b
    ld b,a
uHasCoef:
    pop de
    ld hl,uExpRule
    jp tRun
uKeepExp:
    pop bc
    ld a,5
    jp tMake
uExpRule: .db "v",5,"u^",0

; If U=sin(V), then each *pair* of cos(V) factors can be replaced
; by 1-U^2 and conversely. Single cosines never lose their sign.
uComplement:
    push af
    call tGet
    cp 1
    jr z,uWave
    cp 2
    jr nz,uNotWave
uWave:
    xor 3
    push af
    push bc
    ld a,(uVar)
    call tGet
    pop de
    ld c,a
    pop af
    cp c
    jr nz,uNotWave
    ld a,b
    cp d
    jr nz,uNotWave
    pop af
    ld hl,uPythag
    call tRun
    scf
    ret
uNotWave:
    pop af
    or a
    ret
uPythag: .db "lom^-",0

; Distribute a single complementary square over a monomial X^n.
uMultiply:
    push bc
    ld a,b
    call uIsComplement
    pop bc
    jr z,uMonomial
    push bc
    ld a,c
    call uIsComplement
    pop bc
    jr nz,uPlain
    ld a,b
    ld b,c
    ld c,a
uMonomial:
    ld a,c
    cp 4
    jr z,uMonoX
    push bc
    call tGet
    cp '^'
    jr nz,uBadMono
    ld a,b
    cp 4
    jr nz,uBadMono
    ld a,c
    call tGet
    jr nz,uBadMono
    ld a,b
    or a
    jr nz,uBadMono
    ld a,c
    pop bc
    jr uDegree
uMonoX:
    ld a,1
uDegree:
    cp 128
    jr nc,uPlain
    push bc
    add a,2
    ld b,0
    ld c,a
    call tConst
    pop bc
    ld b,c
    ld c,a
    ld hl,uMonomialRule
    jp tRun
uMonomialRule: .db "uov^-",0
uBadMono:
    pop bc
uPlain:
    ld a,'*'
    jp vNumbers
uIsComplement:
    call tGet
    cp '-'
    ret nz
    dec b
    ret nz
    ld a,c
    call tGet
    cp '^'
    ret nz
    ld a,b
    cp 4
    ret nz
    ld a,c
    cp 2
    ret

#include "ucoeff.inc"
