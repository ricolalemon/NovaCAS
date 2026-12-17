rsInitial:
    call rsLoad
    ld a,(opID)
    or a
    jr z,rsNotUnit
    ld a,h
    xor d
    jr nz,rsNotUnit
    ld a,l
    xor e
    ret z
rsNotUnit:
    ld a,h
    or l
    ret z
    call frac
rsMark:
    ld a,1
    ld (rsSeen),a
    ret
rsPlus:
    ld a,(rsSeen)
    or a
    call nz,plusSign
    jr rsMark
rsSign:
    bit 7,h
    jr z,rsPlus
    call negative
    call minus
    jr rsMark
rsDot:
    ld a,(rsSeen)
    or a
    jr z,rsMark
    ld a,'*'
    jp put
rsMagnitude:
    call rsSign
    ld a,h
    or a
    jr nz,rsCoeff
    ld a,l
    dec a
    jr nz,rsCoeff
    ld a,d
    or a
    jr nz,rsCoeff
    ld a,e
    dec a
    ret z
rsCoeff:
    call frac
    ld a,'*'
    jp put
rsNumerator:
    call rsSign
    call number
    call denom
    jp slash
rsPrefix:
    bit 7,a
    jr nz,rsNegative
    push af
    call rsDot
    pop af
    ret
rsNegative:
    neg
    push af
    ld a,(rsSeen)
    or a
    jr nz,rsSlash
    ld a,'1'
    call put
    call rsMark
rsSlash:
    call slash
    pop af
    ret
rsPost:
    cp 1
    ret z
    ld l,a
    ld h,0
    ld a,'^'
    call put
    jp number
rsWriteTerm:
    ld a,(opID)
    or a
    jr nz,rsPFactor
    ld hl,(rsC)
    ld de,(rsC+2)
    ld a,(rsSide)
    or a
    call nz,negative
    call rsNumerator
    ld a,(rsK)
    jr rsWPower
rsPFactor:
    ld a,(rsSide)
    or a
    ld a,(rsC)
    jr z,rsFactorSign
    neg
rsFactorSign:
    call rsPrefix
rsWPower:
    push af
    ld a,(rsSide)
    ld l,a
    ld h,0
    call rsDiff
    call rsBlock
    pop af
    jp rsPost
rsWriteGroup:
    ld hl,(rsFactor+2)
    dec hl
    ld a,h
    or l
    jp nz,rsUnsupported
    ld a,(opID)
    or a
    jr nz,rsFactorial
    ld hl,(rsC)
    ld de,(rsC+2)
    ld a,(rsSide)
    or a
    call z,negative
    call rsMagnitude
    ld hl,rsHarmonic
    call puts
    call rsLast
    call rsOffset
rsHOrder:
    ld a,(rsK)
    dec a
    jp z,endBracket
    ld a,','
    call put
    ld a,(rsK)
    ld l,a
    ld h,0
    call number
    jp endBracket
rsFactorial:
    ld a,(rsSide)
    or a
    ld a,(rsC)
    jr nz,rsFacSign
    neg
rsFacSign:
    call rsPrefix
    push af
    call rsLast
    call rsBlock
rsFPost:
    ld a,'!'
    call put
    pop af
    jp rsPost
rsLast:
    ld hl,-1
    ld a,(rsSide)
    or a
    jp z,rsDiff
    inc hl
    jp rsDiff
rsBlock:
    ld a,(rsSymbol)
    or a
    jp z,rsBlockNumber
    ld a,h
    or l
    jr z,rsLetter
    call bracket
    call rsOffset
    jp endBracket
rsOffset:
    ld a,(rsSymbol)
    or a
    jp z,rsOffsetNumber
    call rsLetter
    ld a,h
    or l
    ret z
    bit 7,h
    call z,plusSign
    jp frac
rsLetter:
    ld a,(rsSymbol)
rsLetterA:
    cp 1
    jp z,symbolX
    cp 2
    ld a,'Y'
    jp z,put
    ld a,'A'
    jp put
rsScaleProduct:
    ld hl,(rfLeading)
    ld de,(rfLeading+2)
    ld a,h
    xor d
    jr nz,rsScaleShow
    ld a,l
    xor e
    ret z
rsScaleShow:
    call rsDot
    bit 7,h
    jr nz,rsScaleWrap
    ld a,d
    or a
    jr nz,rsScaleWrap
    ld a,e
    dec a
    jr nz,rsScaleWrap
    call number
    jr rsScaleAfter
rsScaleWrap:
    call bracket
    call frac
    call endBracket
rsScaleAfter:
    ld a,'^'
    call put
    ld a,(sqHKind)
    or a
    jr z,rsScaleLong
    ld a,(sqLKind)
    or a
    jr nz,rsScaleLong
    ld hl,(sqIndex)
    call negative
    ld de,1
    call add16
    ld de,1
    ld a,(sqHKind)
    ld (rsSymbol),a
    jp rsBlock
rsScaleLong:
    call bracket
    ld a,(sqHKind)
    or a
    jr z,rsNumHigh
    call rsLetterA
    jr rsScaleBelow
rsNumHigh:
    ld hl,(sqStop)
    call signedNum
rsScaleBelow:
    call minus
    ld a,(sqLKind)
    or a
    jr z,rsNumLow
    call rsLetterA
    jr rsPlusOne
rsNumLow:
    call bracket
    ld hl,(sqIndex)
    call signedNum
    call endBracket
rsPlusOne:
    call plusSign
    ld a,'1'
    call put
    jp endBracket
rsConstants:
    ld a,(opID)
    or a
    jp nz,rsPiFactor
    ld a,1
rsConstant:
    ld (rsIndex),a
    ld hl,rsPowers
    call rpFetch
    ld a,h
    or l
    jr z,rsSkipConstant
    ld a,(rsIndex)
    cp 1
    jr z,rsLog
    cp 2
    ld bc,6
    jr z,rsEven
    cp 4
    ld bc,90
    jr z,rsEven
    cp 6
    ld bc,945
    jr z,rsEven
    cp 8
    ld bc,9450
    jr nz,rsZetaName
rsEven:
    push de
    ld d,b
    ld e,c
    call reduce
    call rsSign
    call magnitude
    push de
    ld hl,rsPi
    call puts
    ld a,(rsIndex)
    call rsPost
    pop de
    pop hl
    call lgProduct
    ld a,b
    or c
    or h
    jr nz,rsWideDen
    ld a,l
    dec a
    jr z,rsSkipConstant
rsWideDen:
    call slash
    call lrNumber
    jr rsSkipConstant
rsZetaName:
    call rsMagnitude
    ld hl,rsZetaText
    call puts
    ld a,(rsIndex)
    ld l,a
    ld h,0
    call number
    call endBracket
    jr rsSkipConstant
rsLog:
    call rsMagnitude
    ld hl,rsLn2
    call puts
rsSkipConstant:
    ld a,(rsIndex)
    inc a
    cp 16
    jp c,rsConstant
    ret
rsPiFactor:
    ld hl,(rsTop)
    ld a,h
    or l
    ret z
    sra h
    rr l
    jp c,rsUnsupported
    ld a,l
    call rsPrefix
    push af
    ld hl,rsPi
    call puts
    pop af
    jp rsPost
rsGuard:
    ld a,(sqLKind)
    or a
    jr z,rsGuardHigh
    ld a,(rsSeenRoot)
    or a
    jr z,rsGuardHigh
    ld hl,rsIf
    call puts
    ld a,(sqLKind)
    call rsLetterA
    ld a,'>'
    call put
    ld hl,(rsMax)
    call signedNum
    call newline
rsGuardHigh:
    ld a,(sqHKind)
    cp 5
    ret z
    ld hl,sqLKind
    or (hl)
    ret z
    ld hl,rsIf
    call puts
    ld a,(sqHKind)
    or a
    jr z,rsGuardFixed
    call rsLetterA
    jr rsGuardLow
rsGuardFixed:
    ld hl,(sqStop)
    call signedNum
rsGuardLow:
    ld hl,rsGte
    call puts
    ld a,(sqLKind)
    or a
    jr z,rsGuardNum
    call rsLetterA
    ld a,(rfZero)
    or a
    jp nz,newline
    call minus
    ld a,'1'
    call put
    jp newline
rsGuardNum:
    ld hl,(sqIndex)
    ld a,(rfZero)
    or a
    jr nz,rsLowClosed
    ld de,-1
    call add16
rsLowClosed:
    call signedNum
    jp newline
rsIf: .db "IF ",0
rsGte: .db ">=",0
rsHarmonic: .db "H(",0
rsZetaText: .db "ZETA(",0
rsPi: .db "PI",0
rsLn2: .db "LN(2)",0
