#include "shared.inc"
.org mathSlot
treeMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld a,(special)
    cp 91
    jp z,tdCompact
    cp 112
    jr nz,tParsed
    ld hl,tParse
    call protect
    jr c,tExtended
    jr tParsed
tExtended:
    ld a,41
    ld (nextBank),a
    jp doneEngine
tParsed:
    ; At parse time a zero power must preserve its base domain;
    ; a nonliteral exponent may simplify to zero in the symbolic VM.
    ld a,(special)
    cp 87
    jr z,tUsual
    ld a,(tCount)
tPowerCheck:
    dec a
    cp 5
    jr c,tUsual
    push af
    call tGet
    cp '^'
    jr nz,tPowerNext
    ld a,c
    or a
    jr z,tDomain
    call tGet
    cp '/'
    jr z,tPowerProd
    cp '*'
    jr z,tPowerProd
    cp '+'
    jr z,tPowerSum
    cp '-'
    jr nz,tPowerNext
tPowerSum:
    ; A difference/sum of two nonliteral terms may cancel, including
    ; after normalization. Leave ordinary affine exponents on the
    ; branch-aware fast path when one term is a nonzero integer.
    ld a,b
    cp c
    jr z,tDomain
    push bc
    call tGet
    pop bc
    jr z,tPowerNext
    ld a,c
    call tGet
    jr nz,tDomain
    jr tPowerNext
tPowerProd:
    ld a,b
    or a
    jr z,tDomain
    ld a,c
    or a
    jr z,tDomain
tPowerNext:
    pop af
    jr tPowerCheck
tDomain:
    pop af
    jp thGo
tUsual:
    ld a,(special)
    cp 10
    jr z,tExtended
    ; Basic transcendental constants benefit from the same exact
    ; endpoint algebra as PI and the inverse functions.
    ld a,(tRoot)
    cp 4
    jr z,tHasX
    ld a,(tCount)
tHasNext:
    dec a
    cp 5
    jr c,tPure
    push af
    call tGet
    jr z,tSkipLook
    ld a,b
    cp 4
    jr z,tFoundX
    ld a,c
    cp 4
    jr z,tFoundX
tSkipLook:
    pop af
    jr tHasNext
tPure:
    ld a,47
    ld (nextBank),a
    jp doneEngine
tFoundX:
    pop af
tHasX:
    ld a,(special)
    cp 87
    jr nz,tCheckLogs
    ; Only retry EQ, never SOLVE or INT handed off from the VM.
    ld a,(input+1)
    cp 'Q'
    jr nz,tLegacy
tCheckLogs:
    ; Seek an additive pair of real logs with nonliteral arguments.
    ; Keep elementary one-log inversions on their original path.
    ld a,(tCount)
tLogNext:
    dec a
    cp 5
    jr c,tLegacy
    push af
    call tGet
    cp '+'
    jr z,tLogPair
    cp '-'
    jr nz,tLogSkip
tLogPair:
    push bc
    ld a,b
    call tNonliteralLog
    pop bc
    jr nz,tLogSkip
    ld a,c
    call tNonliteralLog
    jp z,tDomain
tLogSkip:
    pop af
    jr tLogNext
tLegacy:
    ld a,(special)
    cp 87
    call nz,tHarmonic
    ld a,(special)
    cp 87
    jr nz,tCanDivide
    ; INT(...) can still try Q[X] once, independently of EQ recovery.
    ld a,(input)
    cp 'I'
    jr nz,tNoDivide
    ld a,(input+2)
    cp 'T'
    jr nz,tNoDivide
tCanDivide:
    call rTry
tNoDivide:
    ld a,8
    ld (special),a
    call vSimplify
    ; Check the mapped powers again after integer and trig folding.
    ld a,(tCount)
tFoldPower:
    dec a
    cp 5
    jr c,tFoldDone
    push af
    call tGet
    cp '^'
    jr nz,tFoldNext
    ld a,c
    or a
    jp z,tDomain
tFoldNext:
    pop af
    jr tFoldPower
tFoldDone:
    ld a,21
    ld (nextBank),a
    ld hl,treeSet
    ld de,treeTags
    jp eachCard
treeTags: .db "YXD",0

tNonliteralLog:
    call tGet
    cp 4
    ret nz
    ld a,b
    call tGet
    sub 1
    sbc a,a
    ret

; Prefer the canonical harmonic form for c+d*sin(g)^2,
; c+d*cos(g)^2 and the affine trigonometric reciprocals.
; Leave polynomials in sin(g) that have a linear term to the
; substitution solver, which knows all their periodic branches.
tHarmonic:
    ld a,(tRoot)
    call tGet
    ; A trigonometric function of a log of a trigonometric wave
    ; needs both independent periods and the beta primitive. Dispatch
    ; on tree tags before the legacy power-series fallback. An INT
    ; retry (special=87) never re-enters this path.
    cp 1
    jr z,thLog
    cp 2
    jr nz,thCheck
thLog:
    ld a,b
    call tGet
    cp 4
    ret nz
    ld a,b
    call tGet
    jr thTrig
thCheck:
    cp '/'
    jr z,thRatio
    cp 7
    jr z,thInverse
    ld a,(tRoot)
    call thPair
    ret nc
    cp '^'
    ret nz
    ld a,c
    cp 2
    ret nz
    ld a,b
    call tGet
    jr thTrig
thRatio:
    push bc
    ld a,b
    call tGet
    pop bc
    ret nz
    ld b,c
thInverse:
    ld a,b
    call thPair
    ret nc
thTrig:
    cp 1
    jr z,thGo
    cp 2
    ret nz
thGo:
    ld a,115
    ld (nextBank),a
    jp doneEngine
thPair:
    call tGet
    cp '+'
    jr z,thPlus
    cp '-'
    jr z,thPlus
thFail:
    or a
    ret
thPlus:
    push bc
    ld a,b
    call tGet
    pop bc
    jr z,thRight
    push bc
    ld a,c
    call tGet
    pop bc
    jr nz,thFail
    ld c,b
thRight:
    ld a,c
    call tGet
    cp '*'
    jr nz,thOk
    push bc
    ld a,b
    call tGet
    pop bc
    jr z,thOther
    push bc
    ld a,c
    call tGet
    pop bc
    jr nz,thFail
    ld c,b
thOther:
    ld a,c
    call tGet
thOk:
    scf
    ret
treeSet: .dw tValue,tRoots,tDerivative
tRoots:
    ; cos of any real sine/cosine has magnitude at least cos(1).
    ; Further sine layers preserve nonvanishing on this bounded range.
    ld a,(tRoot)
    ld e,0
tOuter:
    push de
    call tGet
    pop de
    cp 1
    jr nz,tMaybeBound
    inc e
    ld a,b
    jr tOuter
tMaybeBound:
    cp 'X'
    jr nz,tMayCosine
    ld a,e
    cp 3
    jr c,tRegularRoot
    ; sin(u)=0 iff u=0 on [-1,1]. Collapse redundant inverse layers.
    ld hl,tSinRoots
    jp puts
tMayCosine:
    cp 2
    jr nz,tRegularRoot
    ld a,b
    cp 4
    jr nz,tCosBound
    ld a,e
    cp 2
    jr c,tRegularRoot
    ld hl,tCosRoots
    jp puts
tSinRoots: .db "K*PI",0
tCosRoots: .db "(2*K+1)*PI/2",0
tCosBound:
    call tGet
    cp 1
    jp z,noRoots
    cp 2
    jp z,noRoots
tRegularRoot:
    ld a,(tRoot)
tRootAt:
    call tSafe
    call tGet
    jr nz,vNonconstant
    ld a,b
    or c
    jp z,allRoots
    jp noRoots
vNonconstant:
    cp 'X'
    jp z,tZero
    cp 5
    jp z,noRoots
    cp 7
    jp z,noRoots
    cp 1
    jp z,tTrigSq
    cp 3
    jp z,tTrigSq
    cp '^'
    jp z,tRaised
    cp '+'
    jp z,tBi
    cp '-'
    jp z,tBi
    cp '*'
    jr z,vRootProduct
    cp '/'
    jp nz,tNo
    push bc
    ld a,c
    call tGet
    pop bc
    cp 5
    jp nz,tNo
    ld a,b
    jp tRootAt
vRootProduct:
    push bc
    ld a,b
    call vNeverZero
    pop bc
    ld a,c
    jp z,tRootAt
    push bc
    call vNeverZero
    pop bc
    ld a,b
    jp z,tRootAt
    jp tNo
vNeverZero:
    call tGet
    jr z,vConstRoot
    cp 5
    ret
vConstRoot:
    ld a,b
    or c
    jr z,vMayZero
    xor a
    ret
vMayZero:
    inc a
    ret
#include "extra.inc"
#include "simplify.inc"
#include "combine.inc"

#include "tdcompact.inc"
