; Print maximal connected intervals. Singletons are closed [a,a].
; Name non-rational or unrecognized roots by a defining polynomial
; and a rational open interval that contains exactly one of its roots.
sgPrint:
    call clearRows
    ld a,'X'
    call tag
    ld a,(sgTotal)
    or a
    jr nz,sgIntervals
    ld a,(sgPass)
    or a
    ld hl,sgAll
    jr nz,sgConstant
    ld hl,sgNone
sgConstant:
    call puts
    jp newline
sgIntervals:
    xor a
    ld (sgPrinted),a
    ld a,(sgPass)
    or a
    jr z,sgBegin
    call sgUnion
    ld hl,sgMinusInf
    call puts
sgBegin:
    call sgInitScan
sgBoundary:
    ld a,(sgFlip)
    and (ix+8)
    ld hl,sgPass
    xor (hl)
    ld (sgAfter),a
    ld a,(sgInclude)
    bit 1,(ix+8)
    jr z,sgAllowed
    xor a
sgAllowed:
    ld (sgKeep),a
    ld a,(sgPass)
    or a
    jr z,sgOutside
    ld a,(sgAfter)
    ld hl,sgKeep
    and (hl)
    jr nz,sgContinue
    call sgComma
    call sgPoint
    call sgClose
    ld a,(sgAfter)
    or a
    jr z,sgContinue
    jr sgOpen
sgOutside:
    ld a,(sgAfter)
    ld hl,sgKeep
    or (hl)
    jr z,sgContinue
sgOpen:
    call sgUnion
    ld a,(sgKeep)
    or a
    ld a,'('
    jr z,sgOpenSet
    ld a,'['
sgOpenSet:
    call put
    call sgPoint
    ld a,(sgAfter)
    or a
    jr nz,sgContinue
    call sgComma
    call sgPoint
    call sgClose
sgContinue:
    ld a,(sgAfter)
    ld (sgPass),a
    call sgNextRoot
    jr c,sgBoundary
    ld a,(sgPass)
    or a
    jr z,sgEmptyTest
    ld hl,sgPlusInf
    call puts
sgEmptyTest:
    ld a,(sgPrinted)
    or a
    ld hl,sgNone
    call z,puts
    call newline
    call sgInitScan
sgEachDef:
    bit 3,(ix+8)
    jr z,sgSkipDef
    call sgLabel
    call equals
    bit 4,(ix+8)
    jr z,sgOrdinary
    call sgShowRadical
    jr sgDefDone
sgOrdinary:
    ld a,'D'
    bit 1,(ix+8)
    jr nz,sgDenominator
    ld a,'N'
sgDenominator:
    call put
    call bracket
    push ix
    pop hl
    call sgBound
    call sgComma
    push ix
    pop hl
    ld de,4
    add hl,de
    call sgBound
    call endBracket
sgDefDone:
    call newline
sgSkipDef:
    call sgNextRoot
    jr c,sgEachDef
    ld a,(lines)
    cp 25
    jp nc,tooBig
    ret
sgInitScan:
    ld ix,lcd
    ld a,1
    ld (sgNumber),a
    ret
sgNextRoot:
    ld de,9
    add ix,de
    ld a,(sgNumber)
    ld hl,sgTotal
    cp (hl)
    inc a
    ld (sgNumber),a
    ret
sgComma:
    ld a,','
    jp put
sgUnion:
    ld a,(sgPrinted)
    or a
    jr z,sgFirstSpan
    ld a,'U'
    jp put
sgFirstSpan:
    inc a
    ld (sgPrinted),a
    ret
sgClose:
    ld a,(sgKeep)
    or a
    ld a,')'
    jp z,put
    ld a,']'
    jp put
sgPoint:
    bit 2,(ix+8)
    jr nz,sgMark
    push ix
    pop hl
sgBound:
    call rpPair
    ld a,d
    or e
    jp nz,frac
    bit 7,h
    call nz,minus
    ld hl,sgInf
    jp puts
sgMark:
    set 3,(ix+8)
sgLabel:
    ld a,'R'
    call put
    ld a,(sgNumber)
    ld h,0
    ld l,a
    jp number
sgInf: .db "INF",0
sgMinusInf: .db "(-INF",0
sgPlusInf: .db ",INF)",0
sgAll: .db "ALL",0
sgNone: .db "NONE",0
