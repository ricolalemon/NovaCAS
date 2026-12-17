; Wide signed integers. Each byte is a radix-100 digit. Length is
; a 16-bit word, and unused digits are never significant.
#include "shared.inc"
#ifdef BIG_FRACTION
.org fullSlot
bLimit = 160
bTmp = result+326
#else
.org fullSlot
bTablePage = (imageEnd>>8)-2
bTable = bTablePage*256
bLimit = 500
bTmp = lcd
#endif
bSize = bLimit+3
bPow = result
bBase = base+40
bRight = base+42
bArg = base+44
bCount = base+46
bHigh = base+48
bFactor = base+50
bFrac = base+52
bLoops = base+53
bMode = base+55
bFlip = base+56
bTotal = base+57
    ld (oldsp),sp
    ld sp,stacktop
    ld hl,0
    ld (attempt),hl
#ifdef BIG_FRACTION
    ld a,(special)
    cp 97
    jp z,bsMain
    cp 96
    jp z,bsMain
    cp 71
    jp z,bsMain
    cp 78
    jp z,bsMain
    cp 75
    jp z,bsMain
    ld a,14
    ld (special),a
#endif
    ld hl,bCompute
    call protect
    jp nc,doneEngine
    ; A literal exponent can itself be a fractional expression.
    ld de,errSyntax
    or a
    sbc hl,de
    add hl,de
    jr nz,bOriginalError
    ld hl,input
    ld a,(length)
    ld c,a
    ld b,0
    ld a,'^'
    cpir
    ld hl,errSyntax
    jr nz,bOriginalError
    ld a,46
    ld (nextBank),a
    jp doneEngine
bOriginalError:
    ld de,fullSlot
    or a
    sbc hl,de
    add hl,de
    jp c,parseError
    push hl
    call clearRows
    pop hl
    call puts
    call newline
    jp doneEngine
bCompute:
    xor a
    ld (level),a
    ld (bFrac),a
    ld (bMode),a
    ld hl,input
    ld (readptr),hl
    ; Reject malformed groups before a potentially long power or factorial.
    ld hl,input
    ld b,0
bValidate:
    ld a,(hl)
    inc hl
    or a
    jr z,bValidated
    cp '('
    jr nz,bClose
    inc b
    jr bValidate
bClose:
    cp ')'
    jr nz,bValidate
    dec b
    jp m,syntaxError
    jr bValidate
bValidated:
    inc b
    dec b
    jp nz,syntaxError
    ld hl,input
    ld (readptr),hl
    ld ix,bScratch
    call bExpr
#ifdef BIG_FRACTION
    ld hl,bScratch+bSize
    call brUnit
    jr z,brIntegral
    ld a,1
    ld (bFrac),a
brIntegral:
#endif
    call peek
    or a
    jp nz,syntaxError
    call clearRows
    call bLength
    ld a,(bFrac)
    or a
    jr z,bHasSize
    ld de,(bScratch+bSize+1)
    add hl,de
bHasSize:
    ld de,121
    or a
    sbc hl,de
    jp nc,bLong
    ld a,'Y'
    call tag
    call bShow
    call newline
    ld a,'X'
    call tag
    call bLength
    call z,allRoots
    call bLength
    call nz,noRoots
    call newline
    ld a,'D'
    call tag
    ld a,'0'
    call put
    call newline
    ld a,'I'
    call tag
    call bLength
    jr z,bIEnd
    call bShow
    ld a,'*'
    call put
    call symbolX
    call plusSign
bIEnd:
    ld a,'C'
    call put
    jp newline
; Long answers are retained as two decimal glyphs per byte. A
; terminating $ff marks the final analysis line in the LCD renderer.
bLong:
    ld de,455
    or a
    sbc hl,de
    jp nc,bOverflow
    ld a,21
    ld (special),a
    ld (bMode),a
    xor a
    ld (bFlip),a
    ld hl,result
    ld de,result+1
    ld bc,599
    ld (hl),$aa
    ldir
    ld hl,result
    ld (hl),$bc
    inc hl
    ld (outptr),hl
    call bShow
    ld hl,(outptr)
    ld a,(bFlip)
    or a
    jr z,bWhole
    ld a,(hl)
    or 10
    ld (hl),a
    inc hl
bWhole:
    ld de,result
    or a
    sbc hl,de
    ld de,12
    ld b,1
bLineLoop:
    inc b
    or a
    sbc hl,de
    jr c,bLinePartial
    ld a,h
    or l
    jr nz,bLineLoop
bLinePartial:
    add hl,de
    ld a,b
    ld (lines),a
    dec a
    ld hl,result
bMarker:
    add hl,de
    dec a
    jr nz,bMarker
    ld (hl),$ff
    ret
bShow:
    ld a,(ix+0)
    or a
    jr z,bUnsigned
    ld a,13
    call bEmit
bUnsigned:
    call bPrint
    ld a,(bFrac)
    or a
    ret z
    ld a,14
    call bEmit
    call bPush
    call bPrint
    jp bPop
bEmit:
    push hl
    ld hl,bMode
    bit 0,(hl)
    jr nz,bPacked
    pop hl
    cp 13
    jp z,minus
    cp 14
    jp z,slash
    add a,'0'
    jp put
bPacked:
    ld hl,(outptr)
    push af
    ld a,(bFlip)
    xor 1
    ld (bFlip),a
    pop bc
    ld a,b
    jr nz,bFirstNibble
    and 15
    or (hl)
    ld (hl),a
    inc hl
    ld (outptr),hl
    pop hl
    ret
bFirstNibble:
    rlca
    rlca
    rlca
    rlca
    ld (hl),a
    pop hl
    ret
bPrint:
    call bLength
    jp z,bEmit
    ld b,h
    ld c,l
    push ix
    pop de
    add hl,de
    inc hl
    inc hl
    ld a,1
bDigit:
    push bc
    ld c,a
    ld b,0
    ld a,(hl)
bTens:
    cp 10
    jr c,bUnits
    sub 10
    inc b
    jr bTens
bUnits:
    push af
    ld a,b
    or a
    jr nz,bTwo
    ld a,c
    or a
    jr nz,bSingle
    xor a
bTwo:
    call bEmit
bSingle:
    pop af
    call bEmit
    pop bc
    dec hl
    dec bc
    ld a,b
    or c
    ret z
    xor a
    jr bDigit
bLength:
    ld l,(ix+1)
    ld h,(ix+2)
    ld a,h
    or l
    ret
bSetLen:
    ld (ix+1),l
    ld (ix+2),h
    ret
bPush:
    ld de,bSize
    add ix,de
    push ix
    pop hl
#ifdef BIG_FRACTION
    ld de,imageEnd-(bSize*2)+1 ; reserve the denominator gcd
#else
    ld de,bTable-bSize+1 ; checked scratch ends below the tables
#endif
    or a
    sbc hl,de
    ret c
#ifdef BIG_FRACTION
    jp tooDeep
#else
    jp bNonInt
#endif
bPop:
    ld de,-bSize
    add ix,de
    ret
bExpr:
    call bProduct
bExprNext:
    call peek
    cp '+'
    jr z,bExprOp
    cp '-'
    ret nz
bExprOp:
    push af
    call advance
    call bPush
#ifdef BIG_FRACTION
    call bPush
#endif
    call bProduct
    pop af
    cp '-'
    call z,bNegate
#ifdef BIG_FRACTION
    call brAdd
    jr bExprNext
#else
    call bAdd
    jr bExprNext
#endif
bProduct:
    call bPower
bProductNext:
    call peek
    cp '*'
    jr z,bProductOp
    cp '/'
    jr z,bProductOp
    cp '('
    jr z,bImplicit
    call isDigit
    ret nc
bImplicit:
    ld a,'*'
    push af
    jr bProductRight
bProductOp:
    push af
    call advance
bProductRight:
    call bPush
#ifdef BIG_FRACTION
    call bPush
#endif
    call bPower
    pop af
#ifdef BIG_FRACTION
    cp '/'
    call z,brInvert
    call brTimes
    jr bProductNext
#else
    cp '/'
    jr z,bProductDivide
    call bMultiply
    jr bProductNext
bProductDivide:
    call bDivision
    jr bProductNext
#endif
bPower:
#ifdef BIG_FRACTION
    call bPush
    call bOne
    call bPop
#endif
    ld b,0
bSignNext:
    call peek
    cp '+'
    jr z,bSignGo
    cp '-'
    jr nz,bAtom
    inc b
bSignGo:
    call advance
    jr bSignNext
bAtom:
    push bc
    cp '('
    jr nz,bRead
    ld hl,level
    inc (hl)
    ld a,(hl)
    cp 9
    jp nc,tooDeep
    call advance
    call bExpr
    ld hl,level
    dec (hl)
    call peek
    cp ')'
    jp nz,syntaxError
    call advance
    jr bPost
bRead:
#ifdef BIG_FRACTION
    call brLiteral
#else
    cp '.'
    jp z,bNonInt
    call isDigit
    jp nc,syntaxError
    call bZero
    call peek
    ld b,0
bReadCount:
    call isDigit
    jr nc,bPairStart
    inc b
    inc hl
    ld a,(hl)
    jr bReadCount
bPairStart:
    bit 0,b
    jr z,bReadPair
    call peek
    sub '0'
    call bShiftDigit
    call advance
bReadPair:
    call peek
    call isDigit
    jr nc,bPost
    ld c,a
    add a,a
    add a,a
    add a,c
    add a,a
    ld c,a
    call advance
    sub '0'
    add a,c
    call bShiftDigit
    call advance
    jr bReadPair
#endif
bPost:
    call peek
#ifndef BIG_FRACTION
    cp '.'
    jp z,bNonInt
#endif
    cp '!'
    jr nz,bExponent
    call advance
    call isDigit
    jp c,syntaxError
#ifdef BIG_FRACTION
    call bPush
    push ix
    pop hl
    call brUnit
    jp nz,badDiv
    call bPop
#endif
    call bFactorial
bExponent:
    call peek
    cp '^'
    jr nz,bSignEnd
    call advance
    cp '('
    push af
    call z,advance
    cp '-'
#ifdef BIG_FRACTION
    push af
    jr z,brSigned
    cp '+'
    jr nz,brAbs
brSigned:
    call advance
brAbs:
    call readNumber
    pop af
    push hl
    call z,brInvert
    pop hl
#else
    jp z,bNonInt
    cp '+'
    call z,advance
    call readNumber
#endif
    pop af
    jr nz,bExpEnd
    push hl
    call peek
    cp ')'
    jp nz,syntaxError
    call advance
    pop hl
bExpEnd:
#ifdef BIG_FRACTION
    push hl
    call bRaise
    call bPush
    pop hl
    call bRaise
    call bPop
bSignEnd:
#else
    call bRaise
bSignEnd:
#endif
    pop bc
    bit 0,b
    ret z
bNegate:
    call bLength
    ret z
    ld a,(ix+0)
    xor 1
    ld (ix+0),a
    ret

bShiftDigit:
    ld (bArg),a
    call bLength
    jr nz,bShift
    ld a,(bArg)
    or a
    ret z
bShift:
    ld de,bLimit
    or a
    sbc hl,de
    jp nc,bOverflow
    add hl,de
    ld b,h
    ld c,l
    inc hl
    call bSetLen
    ld a,b
    or c
    jr z,bFirst
    push ix
    pop de
    add hl,de
    inc hl
    ld d,h
    ld e,l
    inc de
    lddr
bFirst:
    ld a,(bArg)
    ld (ix+3),a
    ret
bOverflow:
    ld hl,bLimitMsg
    jp problem
#ifdef BIG_FRACTION
bLimitMsg: .db "FRACTION >320 DIGITS",0
#else
bLimitMsg: .db "MAX 1000 DIGITS",0
#endif
bOne:
    ld hl,1
    ld (ix+0),0
    ld (ix+3),1
    jp bSetLen
bRaise:
    ld a,h
    or l
    jr nz,bStartPow
    call bLength
    jp z,badDiv
    jp bOne
bStartPow:
    ; Even the smallest nontrivial magnitude 2 exceeds 1000 digits
    ; at exponent 3322. Reject it before doing any squaring.
    ld de,3322
    or a
    sbc hl,de
    add hl,de
    jr c,bPowerFits
    push hl
    call bLength
    pop hl
    ret z
    ld a,(ix+2)
    or a
    jp nz,bOverflow
    ld a,(ix+1)
    cp 1
    jp nz,bOverflow
    ld a,(ix+3)
    cp 1
    jp nz,bOverflow
    bit 0,l
    ret nz
    jp bOne
bPowerFits:
    ; Every full base-100 digit except the highest gives a guaranteed
    ; lower bound on the size of the result.
    push hl
    ex de,hl
    call bLength
    jr z,bEstimateOK
    dec hl
    ld a,h
    or l
    jr z,bEstimateOK
    call mul16
    ld de,bLimit
    or a
    sbc hl,de
    jp nc,bOverflow
bEstimateOK:
    pop hl
    push hl
    push ix
    pop hl
    ld de,bPow
    call bCopy
    call bOne
    pop hl
bBit:
    srl h
    rr l
    push hl
    jr nc,bSquare
    ld (bBase),ix
    ld hl,bPow
    ld (bRight),hl
    call bStartMul
bSquare:
    pop hl
    ld a,h
    or l
    ret z
    push hl
    push ix
    ld ix,bPow
    ld hl,bPow
    ld (bBase),hl
    ld (bRight),hl
    call bStartMul
    pop ix
    pop hl
    jr bBit
bFactorial:
    ld a,(ix+0)
    or a
    jp nz,badDiv
    call bLength
    jp z,bOne
    ld a,h
    or a
    jp nz,bOverflow
    ld a,l
    cp 3
    jp nc,bOverflow
    ld l,(ix+3)
    dec a
    jr z,bFactReady
    ld a,(ix+4)
    cp 5
    jp nc,bOverflow
    ld de,100
bFactHundred:
    add hl,de
    dec a
    jr nz,bFactHundred
bFactReady:
    ld (bFactor),hl
    ld de,450
    or a
    sbc hl,de
    jp nc,bOverflow
    call bOne
#ifndef BIG_FRACTION
    jp bLargeFact
#include "bfast.inc"
#else
bFactMore:
    call checkStop
    ld hl,(bFactor)
    dec hl
    ld a,h
    or l
    ret z
    ld (bFactor),hl
    inc hl
    ld de,100
    call divide
    ld a,l
    or a
    jr z,bFactShort
    ld a,2
    ld (bPow+4),hl
    jr bFactSet
bFactShort:
    ld a,1
bFactSet:
    ld (bPow+1),a
    ld a,c
    ld (bPow+3),a
    xor a
    ld (bPow+2),a
    ld (bPow),a
    ld (bBase),ix
    ld hl,bPow
    ld (bRight),hl
    call bStartMul
    jr bFactMore
#endif
bStore:
    push ix
    pop de
bCopy:
    ld bc,bSize
    ldir
    ret
bCompare:
    inc hl
    ld e,(hl)
    inc hl
    ld d,(hl)
    ld a,(ix+2)
    cp d
    ret nz
    ld a,(ix+1)
    cp e
    ret nz
    or d
    ret z
    ld b,d
    ld c,e
    add hl,de
    push hl
    push ix
    pop hl
    add hl,de
    inc hl
    inc hl
    ex de,hl
    pop hl
bCmpNext:
    ld a,(de)
    cp (hl)
    ret nz
    dec de
    dec hl
    dec bc
    ld a,b
    or c
    jr nz,bCmpNext
    ret
bTrim:
    call bLength
    jr z,bZero
    ld b,h
    ld c,l
    push ix
    pop de
    add hl,de
    inc hl
    inc hl
bTrimMore:
    ld a,(hl)
    or a
    jr nz,bTrimEnd
    dec hl
    dec bc
    ld a,b
    or c
    jr nz,bTrimMore
bZero:
    ld (ix+0),0
    ld hl,0
    jr bTrimSet
bTrimEnd:
    ld h,b
    ld l,c
bTrimSet:
    jp bSetLen
#ifndef BIG_FRACTION
bPair:
    ld (bRight),ix
    call bPop
    ld (bBase),ix
    ld hl,(bRight)
    ret
bAdd:
    call bPair
#endif
brSumPair:
    ld a,(ix+0)
    xor (hl)
    ld (bArg),a
    call bCompare
    jr nc,bOrdered
    push ix
    pop hl
    ld ix,(bRight)
    ld (bRight),hl
bOrdered:
    ld a,(ix+0)
    ld (bTmp),a
    call bLength
    ld (bTmp+1),hl
    jp z,bCopyResult
    ld (bCount),hl
    ld hl,(bRight)
    inc hl
    ld c,(hl)
    inc hl
    ld b,(hl)
    inc hl
    ld de,bTmp+3
    xor a
bAddNext:
    push af
    ld a,b
    or c
    jr z,bPad
    ld a,(hl)
    inc hl
    dec bc
bPad:
    ex (sp),hl
    add a,h
    ld h,a
    ld a,(bArg)
    or a
    ld a,(ix+3)
    jr nz,bMinus
    add a,h
    cp 100
    jr c,bNoCarry
    sub 100
    jr bCarry
bMinus:
    sub h
    jr nc,bNoCarry
    add a,100
bCarry:
    ld (de),a
    ld a,1
    jr bAdvance
bNoCarry:
    ld (de),a
    xor a
bAdvance:
    inc de
    inc ix
    ld hl,(bCount)
    dec hl
    ld (bCount),hl
    ld h,a
    ld a,(bCount)
    push hl
    ld hl,bCount+1
    or (hl)
    pop hl
    ld a,h
    pop hl
    jr nz,bAddNext
    or a
    jr z,bCopyResult
    ld hl,(bTmp+1)
    ld bc,-bLimit
    add hl,bc
    jp c,bOverflow
    ld hl,(bTmp+1)
    inc hl
    ld (bTmp+1),hl
    ld a,1
    ld (de),a
bCopyResult:
    ld ix,(bBase)
    ld hl,bTmp
    call bStore
    jp bTrim

#ifndef BIG_FRACTION
bMultiply:
    call bPair
#endif
bStartMul:
    inc hl
    ld e,(hl)
    inc hl
    ld d,(hl)
    ld a,d
    or e
    jp z,bZero
    call bLength
    jp z,bZero
    ld (bCount),hl
    add hl,de
    ld (bHigh),hl
#ifndef BIG_FRACTION
    ; With fewer rows, each generated table serves more columns.
    ld hl,(bCount)
    or a
    sbc hl,de
    jr c,bShortLeft
    ld (bCount),de
    push ix
    ld ix,(bRight)
    pop hl
    ld (bRight),hl
bShortLeft:
    ld hl,(bHigh)
#endif
    ld de,bLimit+2
    or a
    sbc hl,de
    jp nc,bOverflow
    ld hl,bTmp+3
    ld de,bTmp+4
    ld bc,bLimit-1
    ld (hl),0
    ldir
    ld hl,(bRight)
    ld a,(ix+0)
    xor (hl)
    ld (bTmp),a
    ld de,bTmp+3
bMulRow:
    call checkStop
    ld a,(ix+3)
    or a
    jp z,bMulSkip
    push de
#ifndef BIG_FRACTION
    ld c,a
    ld hl,(bRight)
    inc hl
    ld a,(hl)
    cp 11
    jp nc,bTableRow
    inc hl
    ld a,(hl)
    or a
    jp nz,bTableRow
    ld a,c
#endif
    add a,a
    ld (bArg),a
    ld hl,(bRight)
    inc hl
    ld c,(hl)
    inc hl
    ld b,(hl)
    inc hl
    ld (bLoops),bc
    ld c,0
bMulDigit:
    ld a,(de)
    add a,c
    push de
    ld e,(hl)
    inc hl
    push hl
    ld d,0
    push af
    ld a,(bArg)
    ld h,a
    ld l,d
    ld b,7
bMulBits:
    add hl,hl
    jr nc,bMulSh
    add hl,de
bMulSh:
    djnz bMulBits
    pop af
    ld e,a
    add hl,de
    ; Divide 0..9999 by 100 using seven shifted subtractions.
    ld de,-6400
    xor a
    ld b,7
bMulTen:
    add hl,de
    jr c,bMulIn
    or a
    sbc hl,de
    or a
bMulIn:
    rla
    sra d
    rr e
    djnz bMulTen
    ld c,a
    ld a,l
    pop hl
    pop de
    ld (de),a
    inc de
    push hl
    ld hl,(bLoops)
    dec hl
    ld (bLoops),hl
    ld a,h
    or l
    pop hl
    jr nz,bMulDigit
bEndDigits:
    ld a,c
    or a
    jr z,bNoHigh
    ld hl,bTmp+bSize
    or a
    sbc hl,de
    jp z,bOverflow
    ld (de),a
bNoHigh:
    pop de
bMulSkip:
    inc de
    inc ix
    ld hl,(bCount)
    dec hl
    ld (bCount),hl
    ld a,h
    or l
    jp nz,bMulRow
    ld hl,(bHigh)
    ld de,-(bLimit+1)
    add hl,de
    ld hl,(bHigh)
    jr nc,bMulLen
    dec hl
bMulLen:
    ld (bTmp+1),hl
    jp bCopyResult

; Exact long division. The dividend is saved for a final fractional
; answer. Nonintegral intermediate values never pass as integers.
#ifndef BIG_FRACTION
bDivision:
    call bPair
    inc hl
    ld a,(hl)
    inc hl
    or (hl)
    jp z,badDiv
    call bLength
    ret z
    push ix
    pop hl
    ld de,bPow
    call bCopy
    call bUnsignedDiv
    jp z,bDivSign
    jp bRemainder
#endif

; IX is the nonzero dividend, bRight the nonzero divisor. Return
; IX=quotient (not trimmed), bTmp=remainder and Z iff exact.
; Shorten the numerator in place. Up to length(divisor)-1 leading
; digits can be preloaded into the remainder without any compares.
bUnsignedDiv:
    ld (bBase),ix
#ifdef BIG_FRACTION
    ld hl,(bRight)
    inc hl
    ld a,(hl)
    cp 3
    jr nc,brStandard
    inc hl
    inc hl
    ld e,(hl)
    ld d,0
    dec a
    jp z,brSmall
    inc hl
    ld a,(hl)
    cp 7
    jr nc,brStandard
    ld hl,0
    ld bc,100
brHundreds:
    add hl,bc
    dec a
    jr nz,brHundreds
    add hl,de
    ld de,656
    or a
    sbc hl,de
    jr nc,brStandard
    add hl,de
    ex de,hl
    jp brSmall
brStandard:
#endif
    call bLength
    push hl
    ld hl,(bRight)
    inc hl
    ld e,(hl)
    inc hl
    ld d,(hl)
    dec de
    pop hl
    or a
    sbc hl,de
    jr c,bShort
    ld a,h
    or l
    jr nz,bBody
bShort:
    call bLength
    ld de,0
bBody:
    call bSetLen
    ld (bCount),hl
    push de
    push ix
    pop de
    add hl,de
    inc hl
    inc hl
    ld (bLoops),hl
    inc hl
    pop bc
    ld ix,bTmp
    ld (ix+0),0
    ld (bTmp+1),bc
    ld a,b
    or c
    jr z,bDivideDigit
    ld de,bTmp+3
    ldir
bDivideDigit:
    call checkStop
    ld hl,(bLoops)
    ld a,(hl)
    ld (hl),0
    call bShiftDigit
bDivStep:
    ld hl,(bRight)
    call bCompare
    jr c,bDivNext
    ld hl,(bLoops)
    inc (hl)
    ld hl,(bRight)
    inc hl
    ld c,(hl)
    inc hl
    ld b,(hl)
    inc hl
    ld de,bTmp+3
    or a
bDivSub:
    ld a,(de)
    sbc a,(hl)
    jr nc,bNoBorrow
    add a,100
    scf
bNoBorrow:
    ld (de),a
    inc de
    inc hl
    dec bc
    push af
    ld a,b
    or c
    jr z,bDivCheck
    pop af
    jr bDivSub
bDivCheck:
    pop af
    jr nc,bDivTrim
bDivBorrow:
    ld a,(de)
    sub 1
    jr nc,bDivWrite
    ld a,99
    ld (de),a
    inc de
    jr bDivBorrow
bDivWrite:
    ld (de),a
bDivTrim:
    call bTrim
    jr bDivStep
bDivNext:
    ld hl,(bLoops)
    dec hl
    ld (bLoops),hl
    ld hl,(bCount)
    dec hl
    ld (bCount),hl
    ld a,h
    or l
    jr nz,bDivideDigit
    call bLength
    ld ix,(bBase)
    ret
#ifndef BIG_FRACTION
bRemainder:
    call peek
    or a
    jr nz,bNonInt
    push ix
    pop hl
    ld de,bScratch
    or a
    sbc hl,de
    jr nz,bNonInt
    ld hl,bPow
    call bStore
    ld ix,(bRight)
    ld hl,bScratch
    ld a,(hl)
    xor (ix+0)
    ld (hl),a
    ld (ix+0),0
    ld a,1
    ld (bFrac),a
    jp bCanonical
bDivSign:
    ld hl,(bRight)
    ld a,(ix+0)
    xor (hl)
    ld (ix+0),a
    jp bTrim
bNonInt:
    ; Restart from the immutable input with a rational stack. An
    ; intermediate denominator is no longer truncated or discarded.
    ld a,45
    ld (nextBank),a
    jp doneEngine
; Euclidean gcd. Preserve the two originals, rotating the quotient
; and remainder workspaces. No long division on an already-unit gcd.
bCanonical:
    ld hl,bScratch+bSize
    ld de,bPow
    call bCopy
    ld hl,bTmp
    ld de,bScratch+(bSize*2)
    call bCopy
    ld ix,bPow
    ld hl,bScratch+(bSize*2)
bGcd:
    ld (bRight),hl
    inc hl
    ld a,(hl)
    dec a
    inc hl
    or (hl)
    jr nz,bGcdStep
    inc hl
    ld a,(hl)
    dec a
    jr z,bCanonicalDone
bGcdStep:
    call bUnsignedDiv
    jr z,bUseGcd
    ld hl,bTmp
    push ix
    pop de
    call bCopy
    ld ix,(bRight)
    ld hl,(bBase)
    jr bGcd
bUseGcd:
    ld ix,bScratch
    call bUnsignedDiv
    jp nz,bNonInt
    call bTrim
    ld ix,bScratch+bSize
    call bUnsignedDiv
    jp nz,bNonInt
    call bTrim
bCanonicalDone:
    ld ix,bScratch
    ret
#else
#include "widefrac.inc"
#include "bigseq.inc"
#endif
bScratch:
