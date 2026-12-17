; Domain certificate for ordinary definite integrals. The interval
; enclosure is outward at both ends. An enclosure containing 0 is NOT
; evidence of a pole: it requests the separate improper-integral pass.
#include "shared.inc"
#include "change.inc"
#define NEW_INTEGRAL 1
.org mathSlot
    jp iMain
    jp tNo
    jp tNo
#include "definite.inc"
#include "limstate.inc"
iL = base+40
iH = base+44
iA = base+48
iB = base+52
iTemp = base+56
iPowerN = base+61
iStartX = lcd+288
iProducts = lcd+296
iMain:
    ld (oldsp),sp
    ld sp,stacktop
    ld a,(special)
    cp liRegular
    jp z,iRegularPoint
    ld hl,iTest
    call protect
    jp c,iIssue
    ld a,(dfChecked)
    cp 2
    ld a,48
    jp z,dfNext
    ld a,1
    ld (dfChecked),a
    ld a,(dfRaw)
    call tGet
    cp '/'
    jr z,iExtended
    cp 7
    jp nz,dfIntegrate
iExtended:
    ld a,dfImproperBank
    jp dfNext
iIssue:
    ld a,(special)
    cp liRegular
    ld a,liResume
    jp z,dfNext
    ld a,(dfChecked)
    cp 2
    ld a,49
    jp z,dfNext
    ld a,dfSpecialBank
    jp dfNext
iTest:
    ld a,(dfLoTag)
    ld hl,dfHiTag
    or (hl)
    cp 2
    jr nc,iIssue
    ld a,(dfLoTag)
    ld hl,(dfLoN)
    ld de,(dfLoD)
    call iConvert
    ld hl,iL
    ld de,iA
    ld bc,8
    ldir
    ld a,(dfHiTag)
    ld hl,(dfHiN)
    ld de,(dfHiD)
    call iConvert
    call iGetA
    call iLower
    call iGetB
    call iHigher
    ld hl,iL
    ld de,iStartX
    ld bc,8
    ldir
    ld a,(dfRaw)
iVisit:
    call tSafe
    call tGet
    ret z
    cp 'X'
    ret z
    push af
    push bc
    ld a,b
    call iVisit
    pop bc
    pop af
    cp 3
    jp z,iTan
    cp 4
    jp z,iPositive
    cp 6
    jp z,iNonnegative
    cp 7
    jp z,iExcludes
    cp 8
    jp z,iExcludes
    cp 'a'
    jp nc,iExtendedDomain
    cp 9
    ret c
    push af
    push bc
    ld a,c
    call iVisit
    pop bc
    pop af
    cp '/'
    jr nz,iRaised
    ld b,c
    jr iExcludes
iRaised:
    cp '^'
    ret nz
    push bc
    ld a,c
    call moGet
    pop bc
    jr c,iPositive
    or a
    jr nz,iPositive
    bit 7,h
    jr nz,iNegPower
    ld a,h
    or l
    jr z,iExcludes
    bit 0,e
    ret nz
    jr iNonnegative
iNegPower:
    bit 0,e
    jr nz,iExcludes
iPositive:
    ld a,b
    push bc
    call tGet
    pop bc
    cp 5
    ret z
    ld a,b
    call iRange
    call iGetL
    bit 7,h
    jp nz,iIssue
    ld a,h
    or l
    ret nz
    jp iIssue
iNonnegative:
    ld a,(special)
    cp liRegular
    jp z,iPositive
    ld a,b
    call iRange
    ld a,(iL+1)
    or a
    ret p
    jp iIssue
iExcludes:
    ld a,b
    push bc
    call tGet
    pop bc
    cp 5
    ret z
    ld a,b
    call iRange
iAway:
    ld a,(iH+1)
    or a
    ret m
    call iGetL
    bit 7,h
    jp nz,iIssue
    ld a,h
    or l
    ret nz
    jp iIssue
iTan:
    ld a,b
    call iRange
    call iGetL
    call iTanSide
    call iGetH
iTanSide:
    ; 3/2 < pi/2. A sufficient condition on the central branch.
    call absolute
    call fKeep
    ld hl,3
    ld de,2
    call fMinus
    bit 7,h
    ret nz
    jp iIssue
iConvert:
    or a
    jr z,iSame
    ; 3 < pi < 22/7. Reverse the bounds for a negative scale.
    call fKeep
    ld hl,3
    ld de,1
    call fTimes
    call iSetL
    ld hl,22
    ld de,7
    call fTimes
    call iSetH
    bit 7,h
    ret z
    jp iSwap
iSame:
    call iSetL
    jp iSetH

; Compute ranges only where they are needed by a restriction. Arithmetic
; is exact unless it raises the checked word-size exception.
iRange:
    call tSafe
    call tGet
    jr nz,iNotLiteral
    ld h,b
    ld l,c
    ld de,1
    jr iSame
iNotLiteral:
    cp 'X'
    jr nz,iNotVariable
    ld hl,iStartX
    ld de,iL
    jp iCopy
iNotVariable:
    cp 'n'
    jp z,iPiRange
    cp $81
    jp z,iAbsRange
    cp 3
    jr nc,iNotWave
    ld hl,-1
    ld de,1
    call iSetL
    ld hl,1
    jp iSetH
iNotWave:
    cp 6
    jp z,iRootRange
    cp 7
    jp z,iInverse
    cp 9
    jp c,iIssue
    cp 'a'
    jp nc,iIssue
    cp '^'
    jp z,iPower
    cp '*'
    jr nz,iBinary
    ld a,b
    cp c
    ld a,'*'
    jr nz,iBinary
    ld c,2
    jp iPower
iBinary:
    push af
    push bc
    ld a,b
    call iRange
    pop bc
    ld a,c
    ld hl,(iL)
    push hl
    ld hl,(iL+2)
    push hl
    ld hl,(iH)
    push hl
    ld hl,(iH+2)
    push hl
    call iRange
    pop hl
    ld (iB+2),hl
    pop hl
    ld (iB),hl
    pop hl
    ld (iA+2),hl
    pop hl
    ld (iA),hl
    pop af
    cp '/'
    jr z,iQuotient
    cp '*'
    jp z,iMultiply
    cp '-'
    call z,iFlipRight
    call iGetA
    call fKeep
    call iGetL
    call fPlus
    call iSetL
    call iGetB
    call fKeep
    call iGetH
    call fPlus
    jp iSetH
iFlipRight:
    call iGetL
    call negative
    call iSetL
    call iGetH
    call negative
    call iSetH
    jr iSwap
iQuotient:
    call iInvert
    jp iMultiply
iInverse:
    ld a,b
    call iRange
iInvert:
    call iAway
    call iGetL
    ex de,hl
    call fNormalize
    call iSetL
    call iGetH
    ex de,hl
    call fNormalize
    call iSetH
iSwap:
    call iGetL
    push hl
    push de
    call iGetH
    call iSetL
    pop de
    pop hl
    jp iSetH
iCopy:
    ld bc,8
    ldir
    ret
iRootRange:
    ld a,b
    call iRange
    call iGetL
    bit 7,h
    jp nz,iIssue
    ld hl,1
    ld de,1
    call iLower
    ld hl,1
    ld de,1
    jp iHigher
iPower:
    push bc
    ld a,b
    call iRange
    pop bc
    ld a,c
    call tGet
    jp nz,iIssue
    ld a,b
    or a
    jp nz,iIssue
    ld a,c
    cp 16
    jp nc,iIssue
    ld (iPowerN),a
    ld hl,(iL)
    ld de,(iH)
    ld a,h
    and $80
    ld b,a
    ld a,d
    and $80
    rrca
    or b
    push af
    call iGetL
    call iIntPower
    call iSetL
    call iGetH
    call iIntPower
    call iSetH
    pop bc
    ld a,(iPowerN)
    bit 0,a
    ret nz
    bit 7,b
    ret z
    bit 6,b
    jp nz,iSwap
    call iGetL
    call iHigher
    ld hl,0
    ld de,1
    jp iSetL
iIntPower:
    call fKeep
    ld a,(iPowerN)
    ld b,a
    ld hl,1
    ld de,1
    or a
    ret z
iAgain:
    push bc
    call fTimes
    pop bc
    djnz iAgain
    ret

; For two intervals use all four endpoint products. The membership
; proof for a divisor is made before entering this operation.
iMultiply:
    ld ix,iProducts
    call iGetA
    call iTimesRow
    call iGetB
    call iTimesRow
    ld hl,iProducts
    ld de,iL
    ld bc,4
    ldir
    call iGetL
    call iSetH
    ld ix,iProducts+4
    ld b,3
iMore:
    push bc
    call iReadProduct
    call iLower
    call iReadProduct
    call iHigher
    ld de,4
    add ix,de
    pop bc
    djnz iMore
    ret
iTimesRow:
    call fKeep
    call iGetL
    call iProduct
    call iGetH
iProduct:
    call fTimes
    ld (ix+0),l
    ld (ix+1),h
    ld (ix+2),e
    ld (ix+3),d
    ld de,4
    add ix,de
    ret
iReadProduct:
    ld l,(ix+0)
    ld h,(ix+1)
    ld e,(ix+2)
    ld d,(ix+3)
    ret
iLower:
    call fKeep
    call iGetL
    call iLess
    ret nc
    call fRecall
    jr iSetL
iHigher:
    call fKeep
    call iGetH
    call iLess
    ret c
    call fRecall
    jr iSetH
iGetA:
    ld hl,(iA)
    ld de,(iA+2)
    ret
iGetB:
    ld hl,(iB)
    ld de,(iB+2)
    ret
iGetL:
    ld hl,(iL)
    ld de,(iL+2)
    ret
iGetH:
    ld hl,(iH)
    ld de,(iH+2)
    ret
iSetL:
    ld (iL),hl
    ld (iL+2),de
    ret
iSetH:
    ld (iH),hl
    ld (iH+2),de
    ret
#include "mono.inc"
#include "fractions.inc"

; Validate real principal branches over a conservative enclosure.
; Refuse to substitute endpoints when this proof is inconclusive.
iExtendedDomain:
    cp 'i'
    jr nz,iRealValue
    ; One-sided limits use the real domain. Constant i remains a
    ; valid coefficient in a definite integral along the real axis.
    ld a,(special)
    cp liRegular
    jp z,iIssue
    ret
iRealValue:
    cp 'u'
    jr nz,iDomainElse
    ld a,(special)
    cp liRegular
    ret nz
    jp iExcludes
iDomainElse:
    cp 'b'
    jr z,iInUnit
    cp $80
    jr z,iInUnit
    cp $87
    jr z,iInterior
    cp $86
    jr z,iAtLeastOne
    cp 'x'
    jr z,iLambert
    cp 'w'
    jr z,iDilog
    cp 'e'
    jp z,iPositive
    cp 'c'
    jp z,iExcludes
    cp $88
    jp nc,iIssue
    ret
iLambert:
    ld a,b
    call iRange
    call iGetL
    jp kCheckW
iAtLeastOne:
    ld a,b
    call iRange
    call iGetL
    bit 7,h
    jp nz,iIssue
    or a
    sbc hl,de
    jp c,iIssue
    ret nz
    ld a,(special)
    cp liRegular
    jp z,iIssue
    ret
iDilog:
    ld a,b
    call iRange
    call iGetH
    bit 7,h
    ret nz
    ; The usual primitive uses (1-u)*ln(1-u). Do not substitute
    ; at the indeterminate endpoint without computing a limit.
    or a
    sbc hl,de
    ret c
    jp iIssue
iInUnit:
    ld a,(special)
    cp liRegular
    jr z,iInterior
    xor a
    jr iUnit
iInterior:
    ld a,1
iUnit:
    push af
    ld a,b
    call iRange
    pop af
    push af
    call iGetL
    call iUnitBound
    pop af
    call iGetH
iUnitBound:
    push af
    call absolute
    or a
    sbc hl,de
    pop bc
    ret c
    jp nz,iIssue
    inc b
    dec b
    ret z
    jp iIssue
iPiRange:
    ld hl,1
    ld de,1
    ld a,1
    jp iConvert
iAbsRange:
    ld a,b
    call iRange
    ld a,(iL+1)
    bit 7,a
    ret z
    ld a,(iH+1)
    bit 7,a
    jp nz,iFlipRight
    call iGetL
    call negative
    call iHigher
    ld hl,0
    ld de,1
    jp iSetL
#include "wrange.inc"

; Carry iff the candidate fLeft/fBelow is smaller than HL/DE.
; Cross multiplication is exact in 31 bits even if serializing a
; common denominator as a signed 16-bit rational would overflow.
iLess:
    ld bc,(fLeft)
    ld a,b
    xor h
    jp m,iUnlike
    ld a,b
    push af
    push hl
    ld h,b
    ld l,c
    call absolute
    call lgProduct
    pop de
    push bc
    push hl
    ex de,hl
    call absolute
    ld de,(fBelow)
    call lgProduct
    ex de,hl
    pop hl
    or a
    sbc hl,de
    ex de,hl
    pop hl
    sbc hl,bc
    pop bc
    bit 7,b
    ret z
    ; For negatives, prefer the candidate on equality. It is the
    ; same rational as the current endpoint in that case.
    ccf
    ret
iUnlike:
    ld a,b
    rlca
    ret

; Test continuity before exact substitution. In this mode every
; boundary test is strict, including radicands and sign functions.
iRegularPoint:
    ld hl,result
    ld de,lcd
    ld bc,288
    ldir
    ld a,(liSize)
    ld (tCount),a
    ld (tMark),a
    ld a,(liAt)
    ld (dfLo),a
    ld a,(liFun)
    ld (dfRaw),a
    ld hl,(liNum)
    ld (dfLoN),hl
    ld (dfHiN),hl
    ld hl,(liDen)
    ld (dfLoD),hl
    ld (dfHiD),hl
    ld a,(liKind)
    ld (dfLoTag),a
    ld (dfHiTag),a
    ld a,255
    ld (dfResult),a
    ld hl,iTest
    call protect
    jp c,iIssue
    ld a,liEndpoint
    jp dfNext
