; Invert a single real function after stripping exact rational
; arithmetic on either side of it. No floating point test decides a
; principal domain. A miss leaves the original tree available to xcZero.
eiStart:
    ld hl,0
    ld (attempt),hl
    ld (firsterr),hl
    call clearRows
    xor a
    ld (eiStatus),a
    ld (eiTarget),a
    ld (eiPair),a
    ld a,4
    ld (wRhs),a
    ld a,(varFlags)
    or a
    jr nz,eiEnd
    ld a,(tMark)
    ld (eiOriginal),a
    ld hl,eiWalk
    call protect
    jr c,eiEnd
    ld (eiStatus),a
    ld a,(tCount)
    ld (tMark),a
eiEnd:
    ; A failed single-chain inversion can still be a sum of moduli.
    ; Keep the old path when this is a retry from SOLVE.
    ld hl,varFlags
    ld a,(eiStatus)
    or (hl)
    jr nz,eiLegacy
    ld hl,(input)
    ld de,$4f53             ; first two letters of SOLVE
    sbc hl,de
    jr z,eiLegacy
    ld a,(tRoot)
    call tGet
    cp '+'
    jr z,eiMod
    cp '-'
    jr nz,eiLegacy
eiMod:
    call eiOperands
    jr nz,eiLegacy
    ld a,115
    jr eiDone
eiLegacy:
    ld a,42
eiDone:
    ld (nextBank),a
    jp doneEngine
; Look through arithmetic, never through another function such as
; LN(ABS(u)). The depth is bounded by the original 69-byte input.
eiHasMod:
    call tGet
    cp $81
    ret z
    cp '^'
    jr z,eiOperands
    cp '*'
    jr c,eiAbsent
    cp '/'+1
    jr nc,eiAbsent
eiOperands:
    push bc
    ld a,b
    call eiHasMod
    pop bc
    ret z
    ld a,c
    jr eiHasMod
eiAbsent:
    or 1
    ret
eiWalk:
    ld a,(tRoot)
eiStep:
    call tGet
    jp z,tNo
    cp '+'
    jr z,eiOp
    cp '-'
    jr z,eiOp
    cp '*'
    jr z,eiOp
    cp '/'
    jr nz,eiMatch
eiOp:
    ld (eiOpTag),a
    push bc
    ld a,c
    call wEval
    pop bc
    jr c,eiLeft
    ld a,b
    ld (eiInner),a
    ld a,(eiTarget)
    ld b,a
    ld a,(eiOpTag)
    cp '*'
    ld a,'/'
    jr z,eiCompose
    ld a,(eiOpTag)
    cp '/'
    jr nz,eiSum
    ld a,h
    or l
    jp z,tNo
    ld a,'*'
    jr eiCompose
eiSum:
    xor 6
    jr eiCompose
eiLeft:
    push bc
    ld a,b
    call wEval
    pop bc
    jp c,tNo
    ld a,c
    ld (eiInner),a
    ld a,(eiTarget)
    ld c,a
    ld a,(eiOpTag)
    cp '/'
    jr z,eiReciprocal
    cp '-'
    jr z,eiCompose
    ld a,b
    ld b,c
    ld c,a
    ld a,(eiOpTag)
    cp '+'
    ld a,'-'
    jr z,eiCompose
    ld a,'/'
    jr eiCompose
eiReciprocal:
    ld a,h
    or l
    jp z,tNo
    ld a,'/'
eiCompose:
    call tMake
    call wFold
    ld (eiTarget),a
    ld a,(eiInner)
    jp eiStep
eiMatch:
    ld (eiOpTag),a
    ld a,b
    ld (eiInner),a
    ld a,(eiTarget)
    call wEval
    jp c,tNo
    ld a,(eiOpTag)
    cp $81                    ; absolute value
    jp z,eiAbs
    cp $82                    ; sinh
    ld b,$85
    jp z,eiUnary
    cp $83
    jp z,eiCosh
    cp $84
    jp z,eiTanh
    cp $85
    ld b,$82
    jp z,eiUnary
    cp $86
    jp z,eiAcosh
    cp $87
    ld b,$84
    jp z,eiUnary
    cp 'x'
    jp z,eiLambert
    cp 'b'                    ; asin
    ld b,1
    jr z,eiHalf
    cp 'a'
    ld b,3
    jr z,eiHalf
    cp 8                      ; LN(ABS(u))=v
    jr z,eiLogAbs
    cp $80                    ; acos
    jp nz,tNo
    bit 7,h
    jp nz,eiNone
    ld b,2
    jr eiAngle
eiHalf:
    call absolute
    add hl,hl
eiAngle:
    push bc
    call eiUnderPi
    pop bc
    jp nc,eiNone
    ld a,(eiTarget)
    or a
    jp nz,eiUnary
    ld a,b
    cp 2
    jp z,eiOne
    jp eiZero
eiLogAbs:
    call eiTwo
    ld b,5
    jr eiUnary
eiLambert:
    bit 7,h
    jr z,eiW
    call absolute
    or a
    sbc hl,de
    jr c,eiW
    jr nz,eiNone
eiW:
    ld a,(eiTarget)
    or a
    jr z,eiZero
    ld b,5
    call eiMake
    ld c,a
    ld a,(eiTarget)
    ld b,a
    ld a,'*'
    call tMake
    jr eiStore
eiCosh:
    bit 7,h
    jr nz,eiNone
    or a
    sbc hl,de
    jp m,eiNone
    jr z,eiZero
    call eiTwo
    ld b,$86
    jr eiUnary
eiAcosh:
    bit 7,h
    jr nz,eiNone
    ld a,h
    or l
    jr z,eiOne
    ld b,$83
    jr eiUnary
eiTanh:
    call absolute
    or a
    sbc hl,de
    jr nc,eiNone
    ld b,$87
eiUnary:
    ld a,(eiTarget)
    or a
    jr nz,eiBuild
    ld a,b
    cp 5
    jr z,eiOne
    jr eiZero
eiBuild:
    call eiMake
    jr eiStore
eiMake:
    ld a,(eiTarget)
    ld c,a
    ld a,b
    ld b,c
    ld c,0
    jp tIntern
eiOne:
    ld a,1
    jr eiStore
eiAbs:
    bit 7,h
    jr nz,eiNone
    ld a,h
    or l
    jr z,eiZero
    call eiTwo
    ld a,(eiTarget)
    jr eiStore
eiZero:
    xor a
eiStore:
    ld (eiTarget),a
    ld a,128
    ret
eiTwo:
    ld a,1
    ld (eiPair),a
    ret
eiNone:
    ld a,129
    ret

; Continued fractions compare unsigned HL/DE with pi. After four
; matching partial quotients, the next one must be <292 for this input:
; 292*355+333=103993 > 65535. Thus the measured rational is smaller.
eiUnderPi:
    ld a,3
    call eiTerm
    ret nz
    ld a,7
    call eiTerm
    jr nz,eiReverse
    ld a,15
    call eiTerm
    ret nz
    ld a,1
    call eiTerm
    jr nz,eiReverse
    scf
    ret
eiReverse:
    ccf
    ret
eiTerm:
    push af
    call divide
    pop af
    push de
    ld e,a
    ld d,0
    or a
    sbc hl,de
    pop de
    ret nz
    ld a,b
    or c
    jr nz,eiMore
    inc a
    scf
    ret
eiMore:
    ex de,hl
    ld e,c
    ld d,b
    xor a
    ret
