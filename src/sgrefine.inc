; Find small rational roots by exact Horner deflation. An isolated
; interval is replaced only when the verified root lies strictly
; inside. Cross-multiply into signed 32-bit products, including infinity.
sgRefine:
    ld a,(sgTotal)
    or a
    ret z
    call sgUnknowns
    or a
    ret z
    ld a,(sgWanted)
    or a
    ld hl,sgCache
    jr z,sgUseCache
    ld hl,sgCacheD
sgUseCache:
    ld de,rpD
    call rpMove
    ld hl,rpD
    call rpMonic
sgTryFactor:
    ld hl,rpD
    call rpDegree
    or a
    ret z
    ld (rfDegree),a
    call rfFind
    jp c,sgQuadratic
    call sgAssign
    ld hl,rpA
    ld de,rpD
    call rpMove
    call sgUnknowns
    or a
    jr nz,sgTryFactor
    ret
sgSelected:
    ld a,(sgWanted)
    xor (ix+8)
    and 6
    cp 4
    ret
sgUnknowns:
    call sgInitScan
    ld b,0
sgCountMore:
    call sgSelected
    jr nz,sgDefined
    inc b
sgDefined:
    call sgNextRoot
    jr c,sgCountMore
    ld a,b
    ld (sgUnresolved),a
    ret
sgAssign:
    call sgInitScan
sgAssignCheck:
    call sgSelected
    jr nz,sgAssignNext
    push ix
    pop hl
    call sgCompare
    jr z,sgAssignNext
    jp m,sgAssignNext
    push ix
    pop hl
    ld de,4
    add hl,de
    call sgCompare
    jp p,sgAssignNext
    push ix
    pop de
    ld hl,rfRoot
    ld bc,4
    ldir
    res 2,(ix+8)
    ret
sgAssignNext:
    call sgNextRoot
    jr c,sgAssignCheck
    ret
sgCompare:
    call rpPair
    push hl
    ld hl,(rfRoot)
    call sgSignedProduct
    pop de
    push bc
    push hl
    ex de,hl
    ld de,(rfRoot+2)
    call sgSignedProduct
    ex de,hl
    pop hl
    or a
    sbc hl,de
    ex de,hl
    pop hl
    sbc hl,bc
    ret nz
    ld a,d
    or e
    ret z
    ld a,1
    or a
    ret
sgSignedProduct:
    ld a,h
    or a
    push af
    call absolute
    call lgProduct
    pop af
    ret p
    jp sgNegative32

; Last two roots of a monic quadratic. Both are already certified
; real, ordered and distinct. Complete the square in Q.
sgQuadratic:
    ld a,(rfDegree)
    cp 2
    ret nz
    ld a,(sgUnresolved)
    cp 2
    ret nz
    ld hl,rpD+4
    call rpPair
    call fKeep
    ld hl,-1
    ld de,2
    call fTimes
    ld (sgCenter),hl
    ld (sgCenter+2),de
    call fKeep
    call fTimes
    call fKeep
    ld hl,rpD
    call rpPair
    call fMinus
    bit 7,h
    ret nz
    ld a,h
    or l
    ret z
    ld (sgRad),hl
    ld (sgRad+2),de
    call sgSquareRoot
    jr c,sgTwoSurds
    ld (sgExactValue),hl
    ld hl,(sgRad+2)
    call sgSquareRoot
    jr c,sgTwoSurds
    ld (sgExactValue+2),hl
    ld a,1
    call sgExactSign
    xor a
sgExactSign:
    push af
    ld hl,(sgCenter)
    ld de,(sgCenter+2)
    call fKeep
    ld hl,(sgExactValue)
    ld de,(sgExactValue+2)
    pop af
    or a
    call nz,negative
    call fPlus
    ld (rfRoot),hl
    ld (rfRoot+2),de
    jp sgAssign
sgSquareRoot:
    ld de,1
    ld bc,0
sgRemoveOdd:
    or a
    sbc hl,de
    ret c
    inc bc
    inc de
    inc de
    jr nz,sgRemoveOdd
    ld h,b
    ld l,c
    ret
sgTwoSurds:
    call sgInitScan
    ld b,16
sgMarkSurd:
    call sgSelected
    jr nz,sgOtherRoot
    ld a,(ix+8)
    or b
    ld (ix+8),a
    push bc
    push ix
    pop de
    ld hl,sgRad
    ld bc,8
    ldir
    pop bc
    ld b,48
sgOtherRoot:
    call sgNextRoot
    jr c,sgMarkSurd
    ret
sgShowRadical:
    push ix
    pop hl
    ld de,4
    add hl,de
    call rpPair
    ld a,h
    or l
    jr z,sgNoCenter
    call frac
    bit 5,(ix+8)
    call nz,plusSign
sgNoCenter:
    bit 5,(ix+8)
    call z,minus
    ld hl,sgSquareText
    call puts
    push ix
    pop hl
    call rpPair
    call frac
    jp endBracket
sgSquareText: .db "SQRT(",0
