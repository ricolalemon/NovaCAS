; BC = half-open span [B,C). Stop gracefully on malformed input.
; At most 24 open groups, 140 boxes. The reader never evaluates text.
vpParse:
    ld hl,vpDepth
    inc (hl)
    ld a,(hl)
    cp 30
    jp nc,vpFallback
    push bc
    call vpUnit
    pop bc
    ld hl,vpDepth
    dec (hl)
    ret
vpUnit:
    ld a,b
    cp c
    jp nc,vpFallback
    ld d,b
    xor a
    ld (vpLevel),a
    dec a
    ld (vpBest),a
    ld (vpOpen),a
    ld (vpClose),a
vpLook:
    ld a,d
    call vpAt
    cp '('
    jr nz,vpNotOpen
    ld hl,vpLevel
    inc (hl)
    ld a,(hl)
    cp 1
    call z,vpAdjacent
    ld a,(vpOpen)
    cp 255
    jp nz,vpMore
    ld a,d
    ld (vpOpen),a
    jp vpMore
vpNotOpen:
    cp ')'
    jr nz,vpNonGroup
    ld hl,vpLevel
    dec (hl)
    jp m,vpFallback
    jp nz,vpMore
    ld a,(vpClose)
    cp 255
    jp nz,vpMore
    ld a,d
    ld (vpClose),a
    jp vpMore
vpNonGroup:
    ld e,a
    ld a,(vpLevel)
    or a
    jp nz,vpMore
    ld a,d
    cp b
    jp z,vpMore
    ld a,e
    cp 'A'
    jr c,vpLiteralOps
    cp 'Z'+1
    jr nc,vpLiteralOps
    call vpAdjacent
    jp vpMore
vpLiteralOps:
    cp '<'
    jp z,vpRelation
    cp '>'
    jp z,vpRelation
    cp '#'
    jr z,vpRank2
    cp ','
    jr z,vpRank1
    cp ':'
    jr z,vpRank1
    cp '='
    jr z,vpRank1
    cp '+'
    jr z,vpRank2
    cp '-'
    jr z,vpRank2
    cp '*'
    jr z,vpRank3
    cp '/'
    jr z,vpRank3
    cp '^'
    jp nz,vpMore
    ld a,(vpBest)
    cp 4
    jp z,vpMore
    ld a,4
    jr vpCandidate
vpRank1:
    ld a,1
    jr vpCandidate
vpRank2:
    ld a,d
    dec a
    call vpAt
    cp '^'
    jp z,vpMore
    cp '+'
    jp z,vpMore
    cp '-'
    jp z,vpMore
    cp '*'
    jp z,vpMore
    cp '/'
    jp z,vpMore
    ld a,2
    jr vpCandidate
vpRank3:
    ld a,3
vpCandidate:
    ld hl,vpBest
    cp (hl)
    jr c,vpSaveSplit
    jp nz,vpMore
vpSaveSplit:
    ld (hl),a
    ld a,d
    ld (vpFound),a
    ld a,e
    ld (vpKind),a
vpMore:
    inc d
    ld a,d
    cp c
    jp c,vpLook
    ld a,(vpLevel)
    or a
    jp nz,vpFallback
    ld a,(vpBest)
    cp 255
    jp z,vpAtom
    ld a,(vpFound)
    ld d,a
    ld a,(vpKind)
    jp vpBinary
; Comparisons are outside arithmetic. A two-character relation is
; drawn as one full-sized glyph, never as part of the exponent.
vpRelation:
    ld a,d
    inc a
    cp c
    jp nc,vpRank1
    call vpAt
    cp '='
    jr z,vpRelEq
    cp '>'
    jp nz,vpRank1
    ld a,e
    cp '<'
    jp nz,vpRank1
    ld a,98
    jr vpRelationReady
vpRelEq:
    ld a,e
    cp '<'
    ld a,96
    jr z,vpRelationReady
    inc a
vpRelationReady:
    ld (vpKind),a
    ld a,1
    ld (vpBest),a
    ld a,d
    ld (vpFound),a
    inc d
    jp vpMore
; A following letter or group binds less strongly than a power.
; Avoid boundaries inside a name and between a name and its argument.
vpAdjacent:
    ld a,d
    cp b
    ret z
    dec a
    call vpAt
    cp ')'
    jr z,vpBreak
    cp '0'
    ret c
    cp '9'+1
    jr c,vpBreak
    cp 'X'
    ret nz
    ld a,d
    sub b
    cp 1
    jr z,vpBreak
    ld a,d
    sub 2
    call vpAt
    cp 'E'
    ret z
vpBreak:
    ld a,(vpBest)
    cp 3
    ret c
    ld a,3
    ld (vpBest),a
    ld a,d
    ld (vpFound),a
    ld a,vpJoin
    ld (vpKind),a
    ret
vpSimple:
    ld d,b
vpShortRoot:
    ld a,d
    call vpAt
    cp '$'
    jr z,vpShort
    inc d
    ld a,d
    cp c
    jr c,vpShortRoot
    jp vpMathSpan
vpShort:
    ld a,d
    cp b
    ld a,vpJoin
    jp nz,vpBinary
    inc b
    call vpParse
    ld b,a
    ld c,0
    ld a,vpRad
    jp vpUnary
vpAtom:
    ld a,(vpOpen)
    cp 255
    jp z,vpSimple
    ld d,a
    ld a,(vpClose)
    inc a
    cp c
    jr z,vpOneGroup
    ld d,a
    ld a,vpJoin
    jr vpBinary
vpOneGroup:
    ld a,d
    sub b
    jr z,vpRound
    cp 4
    jr z,vpCheckRoot
    cp 3
    jr nz,vpPrefixText
    ld a,b
    call vpAt
    cp 'E'
    ld hl,vpExpName
    jr z,vpCheckWord
    cp 'I'
    ld hl,vpINTName
    jr z,vpCheckWord
    ld hl,vpABSName
    jr vpCheckWord
vpCheckRoot:
    ld hl,vpRootName
vpCheckWord:
    push bc
    push hl
    ld a,b
    call vpAt
    pop de
vpWordMatch:
    ld a,(de)
    cp (hl)
    jr nz,vpOtherName
    inc de
    inc hl
    ld a,(hl)
    cp '('
    jr nz,vpWordMatch
    ld a,(de)
    ld e,a
    ld a,(vpOpen)
    ld b,a
    ld a,e
    pop de
    jr vpWrapper
vpOtherName:
    pop bc
    ld a,(vpOpen)
    ld d,a
vpPrefixText:
    ld a,vpJoin
    jr vpBinary
vpRound:
    ld a,vpPar
vpWrapper:
    cp vpExponential
    jp z,vpExpShape
    push af
    inc b
    dec c
    call vpParse
    ld b,a
    ld c,0
    pop af
    cp vpInt
    jp z,vpIntegralShape
    jp vpUnary
vpExpName: .db "EXP",vpExponential
vpINTName: .db "INT",vpInt
vpRootName: .db "SQRT",vpRad
vpABSName: .db "ABS",vpAbs
vpBinary:
    ld e,a
    push de
    push bc
    ld c,d
    cp '='
    jr nz,vpRegularLeft
    call vpSpan
    jr vpHaveLeft
vpRegularLeft:
    call vpParse
vpHaveLeft:
    pop bc
    pop de
    ld b,d
    ld d,a
    ld a,e
    cp vpJoin
    jr z,vpRightStart
    inc b
    cp 96
    jr c,vpRightStart
    inc b
vpRightStart:
    ld a,(vpStyle)
    push af
    ld a,e
    cp '^'
    jr nz,vpStyleReady
    ld a,1
    ld (vpStyle),a
vpStyleReady:
    push de
    call vpParse
    pop de
    ld c,a
    ld b,d
    pop af
    ld (vpStyle),a
    ld a,e
    cp '/'
    jr nz,vpExpRight
    ld a,b
    call vpUnwrap
    ld b,a
    jr vpRightOnly
vpExpRight:
    cp '^'
    jr nz,vpBinNormal
    ld a,b
    call vpIndex
    ld a,(ix+0)
    cp '^'
    jr nz,vpRightOnly
    push bc
    ld a,vpPar
    call vpUnary
    pop bc
    ld b,a
    ld e,'^'
vpRightOnly:
    ld a,c
    call vpUnwrap
    ld c,a
vpBinNormal:
    ld a,e
    jp vpInfix
vpUnwrap:
    call vpIndex
    bit 0,(ix+0)
    ret nz
    push af
    ld a,(ix+0)
    cp vpPar
    jr nz,vpUnchanged
    pop af
    ld a,(ix+1)
    ret
vpUnchanged:
    pop af
    ret
vpAt:
    ld hl,(vpSource)
    add a,l
    ld l,a
    jr nc,vpAtRead
    inc h
vpAtRead:
    ld a,(hl)
    ret

; Return IX for a box, preserving AF BC DE. The 8-byte stride is
; independent of source length and of the selected screen.
vpIndex:
    push de
    ld l,a
    ld h,0
    add hl,hl
    add hl,hl
    add hl,hl
    ld de,vpNodes
    add hl,de
    push hl
    pop ix
    pop de
    ret
vpNew:
    push af
    ld a,(vpCount)
    cp vpNmax
    jp nc,vpFallback
    call vpIndex
    inc a
    ld (vpCount),a
    pop af
    ld (ix+0),a
    ld (ix+1),b
    ld (ix+2),c
    ld a,(vpStyle)
    ld (ix+3),a
    or a
    ret
vpSpan:
    xor a
    call vpNew
    ld a,c
    sub b
    ld l,a
    ld h,0
    add hl,hl
    ld d,h
    ld e,l
    add hl,hl
    ld a,(vpStyle)
    or a
    ld a,2
    jr nz,vpSmallWidth
    add hl,de
    inc a
vpSmallWidth:
    ld b,a
    ld c,a
    jp vpMetric
vpUnary:
    push af
    push bc
    ld a,b
    call vpIndex
    ld de,vpL
    ld bc,8
    ldir
    pop bc
    pop af
    call vpNew
    ld hl,(vpL+4)
    ld a,(vpL+6)
    ld b,a
    ld a,(vpL+7)
    ld c,a
    ld a,(ix+0)
    cp vpRad
    ld de,8
    jr nz,vpAddSpace
    inc b
    inc b
    inc c
    ld e,9
vpAddSpace:
    add hl,de
    jp vpMetric
vpInfix:
    push af
    push bc
    ld a,b
    call vpIndex
    ld de,vpL
    ld a,c
    ld bc,8
    ldir
    call vpIndex
    ld de,vpR
    ld bc,8
    ldir
    pop bc
    pop af
    call vpNew
    ld hl,(vpL+4)
    ld de,(vpR+4)
    ld a,(ix+0)
    cp vpStack
    jr z,vpFracSize
    cp '/'
    jr z,vpFracSize
    add hl,de
    cp '^'
    jr z,vpPowerSize
    cp vpJoin
    jr z,vpJoinSize
    ld a,(ix+3)
    or a
    ld de,4
    jr nz,vpSymbolSize
    ld e,6
vpSymbolSize:
    add hl,de
vpJoinSize:
    ld a,(vpL+6)
    ld b,a
    ld a,(vpR+6)
    cp b
    jr c,vpKeepAsc
    ld b,a
vpKeepAsc:
    ld a,(vpL+7)
    ld c,a
    ld a,(vpR+7)
    cp c
    jr c,vpMetric
    ld c,a
    jr vpMetric
vpPowerSize:
    ld a,(vpL+6)
    ld b,a
    ld a,(vpR+6)
    add a,b
    ld b,a
    ld a,(vpR+7)
    add a,b
    jp c,vpFallback
    ld b,a
    ld a,(vpL+7)
    ld c,a
    jr vpMetric
vpFracSize:
    or a
    sbc hl,de
    jr nc,vpTakeLeft
    ld hl,(vpR+4)
    jr vpWider
vpTakeLeft:
    ld hl,(vpL+4)
vpWider:
    ld de,4
    add hl,de
    ld a,(vpL+6)
    ld b,a
    ld a,(vpL+7)
    add a,b
    add a,2
    ld b,a
    ld a,(vpR+6)
    ld c,a
    ld a,(vpR+7)
    add a,c
    add a,2
    ld c,a
vpMetric:
    ld a,b
    add a,c
    jp c,vpFallback
    cp 160
    jp nc,vpFallback
    ld (ix+4),l
    ld (ix+5),h
    ld (ix+6),b
    ld (ix+7),c
    ld a,(vpCount)
    dec a
    ret
