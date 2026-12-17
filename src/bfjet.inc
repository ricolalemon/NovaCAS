; Large rational final quotient. For A=B*C the triangular recurrence
; b0*c_n = a_n - sum_(j=1..n) b_j*c_(n-j) requires only coefficients
; of earlier orders. Pack those by actual length outside the six active
; bigint slots. Each stored coefficient has its own numerator and divisor.
bfOrder = base+28
bfKind = base+29
bfN = base+30
bfJ = base+31
bfAny = base+33
bfCursor = base+34
bfIndex = lcd+320
bfCompute:
    ld hl,bScratch+(6*bSize)
    ld (bfCursor),hl
    xor a
bfOuter:
    ld (bfN),a
    ld ix,bScratch
    ld hl,lcd
    call bfRead
    ld a,1
bfMore:
    ld (bfJ),a
    ld hl,bfN
    ld b,a
    ld a,(hl)
    sub b
    jr c,bfFinishTerm
    push af
    ld a,b
    add a,a
    add a,a
    ld e,a
    ld d,0
    ld hl,lcd+132
    add hl,de
    ld a,(hl)
    inc hl
    or (hl)
    jr nz,bfProduct
    pop af
    jr bfSkip
bfProduct:
    call gbPush
    pop af
    call bfLoad
    call gbPush
    ld a,(bfJ)
    ld hl,lcd+132
    call bfRead
    call brTimes
    call bNegate
    call brAdd
bfSkip:
    ld a,(bfJ)
    inc a
    jr bfMore
bfFinishTerm:
    call gbPush
    xor a
    ld hl,lcd+132
    call bfRead
    call brInvert
    call brTimes
    ld a,(bfN)
    ld hl,bfOrder
    cp (hl)
    jr nz,bfSave
    ld a,(bfKind)
    cp 1
    jr nz,bfSave
    ld a,(bfN)
    ld (base+32),a
    jp bsDFactor
bfSave:
    ld a,(bfN)
    call bfOffset
    ld de,(bfCursor)
    ld (hl),e
    inc hl
    ld (hl),d
    call bfPack
    push de
    call bPush
    pop de
    call bfPack
    ld (bfCursor),de
    ld a,(bfN)
    ld hl,bfOrder
    cp (hl)
    jp z,bfShow
    inc a
    jp bfOuter
bfRead:
    add a,a
    add a,a
    ld e,a
    ld d,0
    add hl,de
    ld e,(hl)
    inc hl
    ld d,(hl)
    inc hl
    push hl
    ex de,hl
    call bsLiteral
    call bPush
    pop hl
    ld e,(hl)
    inc hl
    ld d,(hl)
    ex de,hl
    call bsLiteralDen
    jp bPop
bfOffset:
    add a,a
    ld e,a
    ld d,0
    ld hl,bfIndex
    add hl,de
    ret
bfPack:
    push ix
    pop hl
    push hl
    push de
    call bfLength
    ex de,hl
    add hl,bc
    ld de,brCommon
    or a
    sbc hl,de
    jp nc,tooDeep
    pop de
    pop hl
    ldir
    ret
bfLoad:
    call bfOffset
    ld e,(hl)
    inc hl
    ld d,(hl)
    ex de,hl
    call bfRestore
    push hl
    call bPush
    pop hl
    call bfRestore
    jp bPop
bfRestore:
    push ix
    pop de
    push hl
    call bfLength
    pop hl
    ldir
    ret
bfLength:
    inc hl
    ld c,(hl)
    inc hl
    ld b,(hl)
    inc bc
    inc bc
    inc bc
    ret
bfShow:
    call clearRows
    ld hl,bfOrigin
    call puts
    ld hl,(lcd+288)
    ld de,(lcd+290)
    ld a,h
    or l
    jr z,bfHeader
    bit 7,h
    jr nz,bfNeg
    call minus
    jr bfShift
bfNeg:
    call plusSign
    call negative
bfShift:
    call frac
bfHeader:
    call newline
    ld a,'P'
    call tag
    xor a
    ld (bfAny),a
bfDisplay:
    ld (bfN),a
    ld ix,bScratch
    call bfLoad
    call bLength
    jr z,bfAdvance
    ld a,(ix+0)
    or a
    jr z,bfPlus
    call minus
    jr bfNumber
bfPlus:
    ld a,(bfAny)
    or a
    call nz,plusSign
bfNumber:
    ld a,1
    ld (bfAny),a
    ld a,(bfN)
    or a
    jr nz,bfCheckUnit
    call bPrint
    jr bfDen
bfCheckUnit:
    ld hl,bScratch
    call brUnit
    jr z,bfT
    call bPrint
    ld a,'*'
    call put
bfT:
    ld a,(bfN)
    call bfMonomial
bfDen:
    call bPush
    ld hl,bScratch+bSize
    call brUnit
    jr z,bfAdvance
    call slash
    call bPrint
bfAdvance:
    ld a,(bfN)
    ld hl,bfOrder
    cp (hl)
    jr z,bfEnd
    inc a
    jr bfDisplay
bfEnd:
    ld a,(bfAny)
    or a
    jr nz,bfRemainder
    ld a,'0'
    call put
bfRemainder:
    ld hl,bfO
    call puts
    ld a,(bfOrder)
    inc a
    call bfMonomial
    call endBracket
    ld a,(lines)
    cp 24
    jp nc,tooDeep
    jp newline
bfMonomial:
    ld l,a
    ld h,0
    ld a,'T'
    call put
    dec l
    ret z
    inc l
    ld a,'^'
    call put
    jp number
bfOrigin: .db "T=X",0
bfO: .db "+O(",0
