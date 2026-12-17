; Real sign sets for F=N/D. Track N and D independently so that
; their product never needs to fit the word-sized coefficient field.
; Always exclude the original denominator's zeros, even those shared
; by N. Four polynomials S=N0/gcd(N0,D0), D0, N, D determine the
; events, exclusions and change of sign. N0,D0 are square-free parts.
; All isolating intervals have rational endpoints. The root count,
; multiplicity parity and every comparison use integer arithmetic.
#include "shared.inc"
#include "opstate.inc"
#include "rpstate.inc"
#include "cxstate.inc"
#include "rfstate.inc"
#define NORMALIZE_GCD 1
sgWidth = 12
sgS = result
sgP = result+192
sgD = result+384
sgE = qFence-192
sgCache = qFence-256
sgCacheD = qFence-320
; Reuse the input tree as three Q[X] vectors, then as 20 ordered
; root records, each (left endpoint, right endpoint, attributes).
sgSimple = lcd
sgNumer = lcd+64
sgDen = lcd+128
sgDegree = lcd+192
sgInclude = lcd+193
sgPass = lcd+194
sgZeroNum = lcd+195
sgSingle = lcd+196
sgExactValue = lcd+197
sgDepth = lcd+201
sgNodes = lcd+202
sgTargetDepth = lcd+203
sgTotal = lcd+204
sgFlags = lcd+205
sgTail = lcd+206
sgSource = lcd+208
sgTarget = lcd+210
sgScale = lcd+212
sgIndex = lcd+214
sgLeft = lcd+216
sgRight = lcd+220
sgDelta = lcd+224
sgFirst = lcd+226
sgUnresolved = lcd+228
sgAction = lcd+230
sgPrinted = lcd+231
sgKeep = lcd+232
sgAfter = lcd+233
sgNumber = lcd+234
sgRationalFn = lcd+235
sgRad = lcd+236
sgCenter = lcd+240
sgWanted = lcd+244
sgMainSign = lcd+245
sgVar = lcd+246
sgFlip = lcd+247
.org fullSlot
    ld (oldsp),sp
    ld sp,stacktop
    ld hl,endout
    ld (outptr),hl
    ld hl,0
    ld (attempt),hl
    ld (firsterr),hl
    ld hl,sgPrepare
    call protect
    jp c,sgBad
    ld hl,sgNumer
    ld de,sgSimple
    call sgSquareFree
    ld hl,sgDen
    ld de,sgCacheD
    call sgSquareFree
    ld a,(sgRationalFn)
    or a
    call nz,sgRemoveCommon
    xor a
    ld (sgSingle),a
    ld hl,sgLinear
    call protect
    ld hl,sgSimple
    ld de,sgCache
    call rpMove
    ld hl,sgSolve
    call protect
    jr c,sgBad
    ; Optional exact rational/surd display. An overflow here leaves
    ; the proven intervals intact, without dropping any roots.
    xor a
    ld (sgWanted),a
    ld hl,sgRefine
    call protect
    ld a,2
    ld (sgWanted),a
    ld hl,sgRefine
    call protect
    ld hl,sgPrint
    call protect
    jp nc,doneEngine
sgBad:
    call clearRows
    ld hl,sgLimit
    call puts
    call newline
    jp doneEngine
sgLimit: .db "ISOLATION LIMIT",0

sgPrepare:
    ; Strict/non-strict inequalities change truth across odd events.
    ; Equality and its complement are constant on every open cell.
    ld a,(opID)
    cp opEq
    ld b,1
    jr c,sgBySign
    dec b
    xor 1
sgBySign:
    ld hl,sgFlip
    ld (hl),b
    and 1
    ld (sgInclude),a
    ld hl,rpD
    call rpDegree
    jp m,badDiv
    ld (sgRationalFn),a
    ld (sgDegree),a
    ld b,a
    ld hl,rpD
    call rpFetch
    ld a,h
    rlca
    ld hl,sgDegree
    xor (hl)
    ld (sgMainSign),a
    ld hl,rpD
    ld de,sgDen
    call rpMove
    ld hl,rpN
    call rpDegree
    jp m,sgIdentical
    ld hl,sgDegree
    cp (hl)
    jr c,sgSmaller
    ld (hl),a
sgSmaller:
    push af
    ld hl,rpN
    call rpFetch
    ld a,h
    rlca
    ld b,a
    pop af
    xor b
    ld hl,sgMainSign
    xor (hl)
    ld b,a
    ld a,(opID)
    cp opEq
    jr nc,sgOpenTruth
    sub opGt
    rrca
    xor b
    cpl
sgOpenTruth:
    and 1
    ld (sgPass),a
    xor a
    ld (sgZeroNum),a
    ld hl,rpN
    ld de,sgNumer
    jp rpMove
sgIdentical:
    ld a,1
    ld (sgZeroNum),a
    ld a,(sgInclude)
    ld (sgPass),a
    ld hl,sgNumer
    call rpClear
    ld hl,sgNumer
    inc (hl)
    ret

; Remove any numerator roots already represented by D0. On an
; inconclusive gcd, continue with both polynomials and never accept
; two variation counts for the same open interval as an isolation.
sgRemoveCommon:
    ld hl,sgSimple
    call rpDegree
    or a
    ret z
    ld hl,sgSimple
    ld de,rpN
    call rpMove
    ld hl,sgCacheD
    ld de,rpD
    call rpMove
    ld hl,sgDivideCommon
    call protect
    jr nc,sgRemoved
    ld hl,qmGcd
    call protect
    ret c
sgRemoved:
    ld hl,rpQ
    ld de,sgSimple
    jp rpMove
sgDivideCommon:
    ld hl,rpN
    ld de,rpD
    call rpGCD
    ld hl,rpN
    ld de,rpG
    jp rpDivide

; P/gcd(P,P') contains every distinct root. A failed gcd is safe:
; full P still gives rigorous variation bounds, possibly inconclusive.
sgSquareFree:
    push de
    ld de,rpN
    call rpMove
    ld hl,rpN
    call rpDegree
    cp 2
    jr c,sgCopyFull
    xor a
    ld (cxReady),a
    ld hl,cxGcd
    call protect
    jr nc,sgCopyQuotient
    ld a,(cxReady)
    or a
    jr z,sgCopyFull
    ld hl,qmGcd
    call protect
    jr c,sgCopyFull
sgCopyQuotient:
    ld hl,rpQ
    jr sgCopy
sgCopyFull:
    ld hl,rpN
sgCopy:
    pop de
    jp rpMove
sgLinear:
    ld hl,sgSimple
    call rpDegree
    ld b,a
    ld hl,sgRationalFn
    or (hl)
    ret z
    ld a,(hl)
    or a
    ld hl,sgSimple
    jr z,sgOneSide
    ld a,b
    or a
    ret nz
    ld hl,sgCacheD
    push hl
    call rpDegree
    ld b,a
    pop hl
sgOneSide:
    dec b
    ret nz
    push hl
    ld de,4
    add hl,de
    call rpPair
    call rpRecip
    call fKeep
    pop hl
    call rpPair
    call negative
    call fTimes
    ld (sgExactValue),hl
    ld (sgExactValue+2),de
    ld a,1
    ld (sgSingle),a
    ret

sgSolve:
    xor a
    ld (sgTotal),a
    ld (sgNodes),a
    ld (sgDepth),a
    ld hl,lcd
    ld (sgTail),hl
    ld a,(sgDegree)
    or a
    ret z
    ld b,10
    cp 6
    jr c,sgSmall
    ld b,7
    cp 11
    jr c,sgSmall
    ld b,5
sgSmall:
    ld a,b
    ld (sgTargetDepth),a
    ld hl,sgSimple
    ld de,sgS
    call sgInteger
    ld hl,sgNumer
    ld de,sgP
    call sgInteger
    ld a,(sgRationalFn)
    or a
    jr z,sgStart
    ld hl,sgCacheD
    ld de,sgD
    call sgInteger
    ld hl,sgDen
    ld de,sgE
    call sgInteger
sgStart:
    ; x=-1/t takes (0,+infinity) to (-infinity,0).
    call sgNegateOdd
    call sgMirror
    ld hl,-1
    ld (sgLeft),hl
    ld hl,0
    ld (sgLeft+2),hl
    ld (sgRight),hl
    inc hl
    ld (sgRight+2),hl
    call sgVisit
    call sgMirror
    call sgNegateOdd
    ld hl,0
    ld (sgLeft),hl
    ld (sgRight+2),hl
    inc hl
    ld (sgRight),hl
    ld (sgLeft+2),hl
    call sgMid
    jp sgVisit

; Scale each polynomial by its own positive LCM, then homogenize
; to the common degree n. Sixteen signed 96-bit slots per polynomial.
sgInteger:
    ld (sgSource),hl
    ld (sgTarget),de
    ld hl,1
    ld (sgScale),hl
    xor a
sgLcm:
    ld (sgIndex),a
    ld hl,(sgSource)
    call rpFetch
    ld hl,(sgScale)
    push de
    push hl
    call gcd
    ex de,hl
    pop hl
    call divide
    pop de
    call mul16
    ld (sgScale),hl
    ld a,(sgIndex)
    ld hl,sgDegree
    cp (hl)
    inc a
    jr c,sgLcm
    xor a
sgLoad:
    ld (sgIndex),a
    ld hl,(sgSource)
    call rpFetch
    push hl
    ld hl,(sgScale)
    call divide
    ex de,hl
    pop hl
    ld a,h
    or a
    push af
    call absolute
    call lgProduct
    pop af
    call m,sgNegative32
    ex de,hl
    ld hl,(sgTarget)
    ld (hl),e
    inc hl
    ld (hl),d
    inc hl
    ld (hl),c
    inc hl
    ld (hl),b
    inc hl
    ld a,b
    rlca
    sbc a,a
    ld b,sgWidth-4
sgExtend:
    ld (hl),a
    inc hl
    djnz sgExtend
    ld (sgTarget),hl
    ld a,(sgIndex)
    ld hl,sgDegree
    cp (hl)
    inc a
    jr c,sgLoad
    ret
sgNegative32:
    call negative
    ex de,hl
    ld hl,0
    ld a,d
    or e
    jr z,sgNegativeHigh
    scf
sgNegativeHigh:
    sbc hl,bc
    ld b,h
    ld c,l
    ex de,hl
    ret

; V(S)+V(D0)=0 excludes a root, 1 proves exactly one.
; Use adjacent Farey fractions as endpoints. Both Pascal transforms
; below are reversed exactly.
sgVisit:
    call checkStop
    ld hl,sgNodes
    inc (hl)
    jp z,tooDeep
    ld hl,sgS
    call sgVariations
    ld (sgVar),a
    ld a,(sgRationalFn)
    or a
    jr z,sgPolynomial
    ld hl,sgD
    call sgVariations
sgPolynomial:
    ld b,a
    ld hl,sgVar
    add a,(hl)
    ret z
    dec a
    jr nz,sgSplit
    ld a,b
    add a,a
    ld (sgFlags),a
    ld a,(sgSingle)
    or a
    jr nz,sgUnique
    ld a,(sgDepth)
    ld hl,sgTargetDepth
    cp (hl)
    jr c,sgSplit
sgUnique:
    ld hl,sgP
    call sgVariations
    ld (sgVar),a
    ld a,(sgRationalFn)
    or a
    jr z,sgParity
    ld hl,sgE
    call sgVariations
sgParity:
    ld hl,sgVar
    xor (hl)
    and 1
    ld hl,sgFlags
    or (hl)
    ld (hl),a
    ld a,(sgSingle)
    or a
    jr nz,sgDirect
    set 2,(hl)
    ld hl,sgLeft
    ld de,(sgTail)
    ld bc,8
    ldir
    jp sgRecord
sgDirect:
    ld hl,sgExactValue
    jp sgRational
sgSplit:
    ld hl,sgDepth
    inc (hl)
    ld a,(hl)
    cp 37
    jp nc,tooDeep
    ld hl,(sgRight)
    ld de,(sgLeft)
    call add16
    ld (sgRight),hl
    ld hl,(sgRight+2)
    ld de,(sgLeft+2)
    call add16
    ld (sgRight+2),hl
    xor a
    call sgChange
    call sgVisit
    ld a,1
    call sgChange
    ld hl,(sgRight)
    ld de,(sgLeft)
    or a
    sbc hl,de
    ld (sgRight),hl
    ld hl,(sgRight+2)
    ld de,(sgLeft+2)
    or a
    sbc hl,de
    ld (sgRight+2),hl
    ld hl,(sgLeft)
    ld de,(sgRight)
    call add16
    ld (sgLeft),hl
    ld hl,(sgLeft+2)
    ld de,(sgRight+2)
    call add16
    ld (sgLeft+2),hl
    ld a,2
    call sgChange
    call sgMid
    call sgVisit
    ld a,3
    call sgChange
    ld hl,(sgLeft)
    ld de,(sgRight)
    or a
    sbc hl,de
    ld (sgLeft),hl
    ld hl,(sgLeft+2)
    ld de,(sgRight+2)
    or a
    sbc hl,de
    ld (sgLeft+2),hl
    ld hl,sgDepth
    dec (hl)
    ret
; At an exact boundary P vanishes to order k. The sign changes
; through the point iff k is odd. Do not count endpoints twice.
sgMid:
    ld a,(sgRationalFn)
    or a
    jr z,sgCheckNumer
    ld hl,sgD
    call sgSign
    or a
    ld a,2
    jr z,sgMidKnown
sgCheckNumer:
    ld hl,sgS
    call sgSign
    or a
    ret nz
sgMidKnown:
    ld (sgFlags),a
    ld hl,sgP
    call sgOrderCount
    ld (sgVar),a
    ld a,(sgRationalFn)
    or a
    jr z,sgOrderFinish
    ld hl,sgE
    call sgOrderCount
sgOrderFinish:
    ld hl,sgVar
    xor (hl)
    and 1
    ld hl,sgFlags
    or (hl)
    ld (hl),a
sgRootOnly:
    ld hl,sgLeft
sgRational:
    ld de,(sgTail)
    ld bc,4
    ldir
    ex de,hl
    ld de,4
    add hl,de
    ex de,hl
sgRecord:
    ld a,(sgZeroNum)
    or a
    ld a,(sgFlags)
    jr z,sgSave
    and 4
    or 2
sgSave:
    ld (de),a
    inc de
    ld (sgTail),de
    ld hl,sgTotal
    inc (hl)
    ld a,20
    cp (hl)
    jp c,tooBig
    ret
sgOrderCount:
    ld a,(sgDegree)
    inc a
    ld b,a
    ld c,0
sgOrder:
    call sgSign
    or a
    ld a,c
    ret nz
    inc c
    djnz sgOrder
    jp tooBig
sgVariations:
    ld a,(sgDegree)
    inc a
    ld b,a
    ld c,0
    ld d,c
sgSequence:
    call sgSign
    or a
    jr z,sgNext
    cp d
    jr z,sgNext
    ld e,a
    ld a,d
    or a
    ld d,e
    jr z,sgNext
    inc c
sgNext:
    djnz sgSequence
    ld a,c
    ret
; A=0,1,255 for zero, positive, negative. Advance HL one slot.
sgSign:
    push bc
    ld b,sgWidth-1
    xor a
sgNonzero:
    or (hl)
    inc hl
    djnz sgNonzero
    ld c,(hl)
    inc hl
    or c
    jr z,sgSignDone
    ld a,c
    rlca
    sbc a,a
    or 1
sgSignDone:
    pop bc
    ret
#include "sgshift.inc"
#include "sgview.inc"
#include "sgrefine.inc"
#include "rffind.inc"
#include "product.inc"
#include "rpbase.inc"
#include "rpops.inc"
#include "fractions.inc"
#include "cxfactors.inc"
