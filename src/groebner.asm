; Buchberger's algorithm over Q[X,Y,A], lex X>Y>A. Exact field
; arithmetic throughout. The basis is append-only until all critical
; pairs have been processed. Every appended polynomial is monic.
; RED computes the canonical normal form w.r.t. that ideal.
#include "shared.inc"
#include "spstate.inc"
#include "opstate.inc"
#define GB_MODE 1
spWork = qFence-2660
spCeil = qFence
gbMax = 20
gbBases = lcd+380
gbCount = lcd+288
gbArg = lcd+289
gbLimit = lcd+290
gbStop = lcd+292
gbQuery = lcd+293
gbArgs = lcd+294
gbSkip = lcd+298
gbI = lcd+299
gbJ = lcd+300
gbRetries = lcd+301
gbTerm = lcd+302
gbDiv = lcd+304
gbMirror = lcd+306
gbChain = lcd+307
gbScore = lcd+308
gbScanI = lcd+309
gbScanJ = lcd+375
gbRow = lcd+377
gbEligible = lcd+379
gbLcm = lcd+372
gbSaved = spWork-288
gbEnd = lcd+310
gbCurrent = lcd+312
gbFactor = lcd+314
gbTop = lcd+316
gbChoice = lcd+318
gbUsed = lcd
gbPosition = lcd+20
gbBest = lcd+21
gbNumber = lcd+23
svCount = lcd+24
svDegree = lcd+25
svSeen = lcd+27
.org fullSlot
    ld (oldsp),sp
    ld sp,stacktop
    ld hl,endout
    ld (outptr),hl
    ld hl,0
    ld (firsterr),hl
    ld (attempt),hl
    ld hl,lcd
    ld de,gbSaved
    ld bc,288
    ldir
    ld hl,opArgs
    ld de,gbArgs
    ld bc,4
    ldir
    ld a,(opID)
    sub opGB
    ld (gbQuery),a
    ld b,a
    ld a,(opCount)
    ld (gbStop),a
    sub b
    ld (gbRetries),a
    xor a
    ld (gbMirror),a
    ld hl,2600
    ld (gbLimit),hl
gbAttempt:
    ld hl,gbCompute
    call protect
    jp nc,doneEngine
    ; Rational intermediates depend on generator order. The reduced
    ; lexicographic basis and normal form do not. Try each cyclic
    ; ordering once if intermediate coefficients or term counts grow.
    ld de,errRange
    or a
    sbc hl,de
    add hl,de
    jr z,gbRetry
    ld de,gbTooMany
    or a
    sbc hl,de
    add hl,de
    jr z,gbRetry
    ld de,result
    or a
    sbc hl,de
    add hl,de
    jr nz,gbError
gbRetry:
    ld bc,(gbLimit)
    ld a,b
    or c
    jr z,gbError
    ld a,(gbRetries)
    dec a
    ld (gbRetries),a
    jr nz,gbNextTry
    ld a,(gbMirror)
    or a
    jr nz,gbError
    ld a,(gbQuery)
    ld b,a
    ld a,(gbStop)
    sub b
    cp 3
    jr c,gbError
    ld (gbRetries),a
    ld (gbMirror),a
    ld a,b
    ld e,a
    ld d,0
    ld hl,gbArgs
    add hl,de
    ld a,(hl)
    inc hl
    ld b,(hl)
    ld (hl),a
    dec hl
    ld (hl),b
    jr gbRestore
gbNextTry:
    ld a,(gbQuery)
    ld e,a
    ld d,0
    ld hl,gbArgs
    add hl,de
    ld a,(hl)
    push af
    ld a,(gbQuery)
    ld b,a
    ld a,(gbStop)
    sub b
    dec a
    ld b,a
gbRotate:
    inc hl
    ld a,(hl)
    dec hl
    ld (hl),a
    inc hl
    djnz gbRotate
    pop af
    ld (hl),a
gbRestore:
    ld hl,gbSaved
    ld de,lcd
    ld bc,288
    ldir
    jp gbAttempt
gbError:
    ld de,errSyntax
    or a
    sbc hl,de
    add hl,de
    jr nz,gbDiagnose
    ld hl,gbMessage
gbDiagnose:
    ld de,result
    or a
    sbc hl,de
    add hl,de
    jr nz,gbReport
    ld hl,gbTooMany
gbReport:
    push hl
    call clearRows
    pop hl
    call puts
    call newline
    jp doneEngine
gbMessage: .db "USE POLYNOMIALS",0
gbTooMany: .db "BASIS LIMIT",0
gbLarge:
    ld hl,gbTooMany
    jp problem

gbCompute:
    ld a,(gbQuery)
    ld (gbArg),a
    xor a
    ld (gbCount),a
    dec a
    ld (gbSkip),a
    ld hl,spWork
    ld (gbBases),hl
    ld (gbTop),hl
    ld hl,spCeil-spStep
    ld (spStop),hl
gbMoreInputs:
    call gbBegin
    ld a,(gbArg)
    ld e,a
    ld d,0
    ld hl,gbArgs
    add hl,de
    ld a,(hl)
    call spNode
    ld hl,(gbTop)
    ld (spOut),hl
    call gbReduce
    call gbAppend
    ld hl,gbArg
    inc (hl)
    ld a,(gbStop)
    cp (hl)
    jr nz,gbMoreInputs
    ; Select pairs in order of increasing total degree of the
    ; leading-monomial LCM. Mark product and chain skips as complete.
    xor a
    ld hl,result
    ld de,result+1
    ld (hl),a
    ld bc,399
    ldir
gbSelectPair:
    ld a,255
    ld (gbScore),a
    ld hl,result+20
    ld (gbRow),hl
    ld a,1
gbOuter:
    ld (gbScanI),a
    ld hl,gbCount
    cp (hl)
    jp nc,gbChosen
    xor a
gbPair:
    ld (gbScanJ),a
    ld l,a
    ld h,0
    ld de,(gbRow)
    add hl,de
    ld a,(hl)
    or a
    jr nz,gbAdvancePair
    ld a,(gbScanI)
    call gbFetch
    push hl
    ld a,(gbScanJ)
    call gbFetch
    pop de
    ld b,3
    ld c,0
    xor a
    ld (gbEligible),a
gbCost:
    ld a,(de)
    or a
    jr z,gbZero
    ld a,(hl)
    or a
    jr z,gbZero
    ld (gbEligible),a
gbZero:
    ld a,(de)
    cp (hl)
    jr nc,gbGotMax
    ld a,(hl)
gbGotMax:
    add a,c
    jr nc,gbNoCarry
    ld a,254
gbNoCarry:
    cp 255
    jr nz,gbSetCost
    dec a
gbSetCost:
    ld c,a
    inc hl
    inc de
    djnz gbCost
    ld a,(gbEligible)
    or a
    jr nz,gbCandidate
    ld a,(gbScanJ)
    ld l,a
    ld h,0
    ld de,(gbRow)
    add hl,de
    ld (hl),1
    jr gbAdvancePair
gbCandidate:
    ld a,(gbScore)
    cp c
    jr c,gbAdvancePair
    ld a,c
    ld (gbScore),a
    ld a,(gbScanI)
    ld (gbI),a
    ld a,(gbScanJ)
    ld (gbJ),a
gbAdvancePair:
    ld a,(gbScanJ)
    inc a
    ld hl,gbScanI
    cp (hl)
    jr c,gbPair
    ld hl,(gbRow)
    ld de,20
    add hl,de
    ld (gbRow),hl
    ld a,(gbScanI)
    inc a
    jp gbOuter
gbChosen:
    ld a,(gbScore)
    inc a
    jr z,gbCompleted
    ld a,(gbJ)
    ld b,a
    ld a,(gbI)
    call gbDoneIndex
    ld (hl),1
    call gbS
    jp gbSelectPair
gbDoneIndex:
    ld l,a
    ld h,0
    add hl,hl
    add hl,hl
    ld d,h
    ld e,l
    add hl,hl
    add hl,hl
    add hl,de
    ld de,result
    add hl,de
    ld e,b
    ld d,0
    add hl,de
    ret
gbCompleted:
    ld a,(gbQuery)
    or a
    jp z,gbDisplayBasis
    call gbBegin
    ld a,(gbArgs)
    call spNode
    ld hl,(gbTop)
    ld (spOut),hl
    call gbReduce
    call clearRows
    ld a,'R'
    call tag
    call gbShow
    jp gbCapacity
gbBegin:
    ld ix,(gbTop)
    ld (spOut),ix
    ret
; A=polynomial index, HL=first term, DE=past the last term.
gbFetch:
    add a,a
    ld e,a
    ld d,0
    ld hl,gbBases
    add hl,de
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
gbAppend:
    ld hl,(gbTop)
    push ix
    pop de
    or a
    sbc hl,de
    ret z
    ld a,(gbCount)
    cp gbMax
    jp nc,gbLarge
    inc a
    ld (gbCount),a
    add a,a
    ld l,a
    ld h,0
    ld bc,gbBases
    add hl,bc
    ld (hl),e
    inc hl
    ld (hl),d
    ld hl,(gbTop)
    ld (gbTop),de
    ld (gbCurrent),hl
    ld de,3
    add hl,de
    call spPair
    ex de,hl
    call fNormalize
    ld (gbFactor),hl
    ld (spQuot+5),de
gbMonic:
    ld hl,(gbFactor)
    ld de,(spQuot+5)
    call fKeep
    ld hl,(gbCurrent)
    ld de,3
    add hl,de
    push hl
    call spPair
    call fTimes
    pop bc
    call gbWriteQ
    ld (gbCurrent),bc
    ld hl,(gbTop)
    or a
    sbc hl,bc
    jr nz,gbMonic
    ret
gbWriteQ:
    ld a,l
    ld (bc),a
    inc bc
    ld a,h
    ld (bc),a
    inc bc
    ld a,e
    ld (bc),a
    inc bc
    ld a,d
    ld (bc),a
    inc bc
    ret

; S = lcm(LM_i,LM_j)/LM_i * G_i - lcm/LM_j * G_j.
; Relatively prime leading monomials have a zero normal form.
gbS:
    ; For k<j<i both pairs must have been processed before a
    ; chain skip is legal, irrespective of selection order.
    ld a,(gbJ)
    or a
    jr z,gbFresh
    call gbFetch
    push hl
    ld a,(gbI)
    call gbFetch
    pop de
    ld bc,gbLcm
    call gbMaxTerm
    call gbMaxTerm
    call gbMaxTerm
    xor a
gbRelated:
    ld (gbChain),a
    ld b,a
    ld a,(gbI)
    call gbDoneIndex
    ld a,(hl)
    or a
    jr z,gbOther
    ld a,(gbJ)
    call gbDoneIndex
    ld a,(hl)
    or a
    jr z,gbOther
    ld a,(gbChain)
    call gbFetch
    ex de,hl
    ld hl,gbLcm
    ld bc,spQuot
    call spDiff
    jr c,gbOther
    call spDiff
    jr c,gbOther
    call spDiff
    ret nc
gbOther:
    ld a,(gbChain)
    inc a
    ld hl,gbJ
    cp (hl)
    jr c,gbRelated
gbFresh:
    call gbBegin
    ld a,(gbI)
    ld b,a
    ld a,(gbJ)
    ld de,1
    call gbLift
    ld a,(gbJ)
    ld b,a
    ld a,(gbI)
    ld de,-1
    call gbLift
    call gbReduce
    jp gbAppend
; Lift G_b by the positive part of LM_a - LM_b.
gbLift:
    ld (spQuot+3),de
    ld de,1
    ld (spQuot+5),de
    push bc
    call gbFetch
    pop bc
    push hl
    ld a,b
    ld (gbDiv),a
    call gbFetch
    ex de,hl
    pop hl
    ld bc,spQuot
    call gbExponent
    call gbExponent
    call gbExponent
    jp gbAccumulate
gbMaxTerm:
    ld a,(de)
    cp (hl)
    jr nc,gbLarger
    ld a,(hl)
gbLarger:
    ld (bc),a
    inc hl
    inc de
    inc bc
    ret
gbExponent:
    call spDiff
    ret nc
    dec bc
    xor a
    ld (bc),a
    inc bc
    ret

; Reduce terms in descending order. Everything before gbTerm is
; irreducible and cannot change under later reductions.
gbReduce:
    ld hl,(spOut)
gbTermLoop:
    call checkStop
    ld (gbTerm),hl
    push ix
    pop de
    or a
    sbc hl,de
    ret z
    call gbFind
    jr nc,gbNoDiv
    ld hl,(gbTerm)
    ld de,3
    add hl,de
    call spPair
    call negative
    ld (spQuot+3),hl
    ld (spQuot+5),de
    call gbAccumulate
    ld hl,(gbTerm)
    jr gbTermLoop
gbNoDiv:
    ld hl,(gbTerm)
    ld de,7
    add hl,de
    jr gbTermLoop
gbFind:
    ld a,(gbCount)
gbFindNext:
    or a
    ret z
    dec a
    ld (gbDiv),a
    ld hl,gbSkip
    cp (hl)
    jr z,gbFindNext
    call gbFetch
    ex de,hl
    ld hl,(gbTerm)
    ld bc,spQuot
    call spDiff
    jr c,gbMiss
    call spDiff
    jr c,gbMiss
    call spDiff
    jr c,gbMiss
    scf
    ret
gbMiss:
    ld a,(gbDiv)
    jr gbFindNext
gbAccumulate:
    ld a,(gbDiv)
    call gbFetch
    ld (gbEnd),de
gbAddTerm:
    ld (gbCurrent),hl
    ld hl,(gbLimit)
    ld a,h
    or l
    jp z,gbLarge
    dec hl
    ld (gbLimit),hl
    ld hl,(gbCurrent)
    ld de,spQuot
    call spTermMul
    call spAcc
    ld hl,(gbCurrent)
    ld de,7
    add hl,de
    ld de,(gbEnd)
    or a
    sbc hl,de
    add hl,de
    jr nz,gbAddTerm
    ret

; Division for a polynomial input is allowed only by a nonzero
; rational constant. Replace the divisor with its inverse in place.
spOver:
    ld hl,(spR)
    ld de,(spE)
    or a
    sbc hl,de
    jp z,badDiv
    ld hl,(spR)
    ld a,(hl)
    inc hl
    or (hl)
    inc hl
    or (hl)
    jp nz,syntaxError
    inc hl
    push hl
    call spPair
    ex de,hl
    call fNormalize
    pop bc
    call gbWriteQ
    jp spProduct

#include "gbview.inc"
#include "spnode.inc"
#include "spops.inc"
#include "spwrite.inc"
#include "fractions.inc"
