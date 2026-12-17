; Top-level colon fields are a left-associated tree. Convert only a
; complete INT(...) form; malformed commands fall back to literal text.
; A virtual node for the bounds reuses the fraction centering rules
; but omits the rule. The integrand and the bounds remain source spans.
vpExpShape:
    ld a,(vpStyle)
    push af
    ld a,1
    ld (vpStyle),a
    inc b
    dec c
    call vpParse
    pop de
    push af
    ld a,d
    ld (vpStyle),a
    ld b,102
    ld d,0
    call vpMark
    ld b,a
    pop af
    ld c,a
    ld a,'^'
    jp vpInfix
vpIntegralShape:
    ld de,$ff58              ; no bounds, default variable X
    ld a,b
    call vpIndex
    ld a,(ix+0)
    cp ':'
    jr nz,vpIntReady
    ld c,(ix+2)
    ld a,(ix+1)
    ld b,a
    call vpIndex
    ld a,(ix+0)
    cp ':'
    jr nz,vpIntVar
    ld a,(ix+1)
    push af
    ld b,c
    ld c,(ix+2)
    ld a,vpStack
    call vpInfix
    ld d,a
    ld e,'X'
    pop af
    ld b,a
    call vpIndex
    ld a,(ix+0)
    cp ':'
    jr nz,vpIntReady
    ld b,(ix+1)
    ld c,(ix+2)
vpIntVar:
    ld a,c
    call vpIndex
    ld a,(ix+0)
    or a
    jp nz,vpFallback
    ld a,(ix+1)
    inc a
    cp (ix+2)
    jp nz,vpFallback
    dec a
    call vpAt
    cp 'A'
    jp c,vpFallback
    cp 'Z'+1
    jp nc,vpFallback
    ld e,a
vpIntReady:
    ld c,d
    ld a,b
    call vpIndex
    ld a,(ix+0)
    cp ':'
    jp z,vpFallback
    ld a,vpInt
    call vpNew
    ld (ix+3),e
    ld a,b
    call vpInfo
    ex de,hl
    ld de,21
    add hl,de
    ld a,(ix+2)
    cp 255
    jr z,vpIntMin
    push hl
    push bc
    call vpInfo
    pop hl
    ld a,h
    cp b
    jr c,vpIntUp
    ld b,a
vpIntUp:
    ld a,l
    cp c
    jr c,vpIntDown
    ld c,a
vpIntDown:
    pop hl
    add hl,de
vpIntMin:
    ld a,b
    cp 8
    jr nc,vpIntHigh
    ld b,8
vpIntHigh:
    ld a,c
    cp 8
    jp nc,vpMetric
    ld c,8
    jp vpMetric

vpIntegralInk:
    ld a,(vpY)
    sub 8
    ld c,a
    ld b,17
    ld hl,vpIntSign
vpIntStroke:
    ld a,(hl)
    inc hl
    call vpBits
    inc c
    djnz vpIntStroke
    ld de,8
    call vpMove
    ld a,(ix+2)
    cp 255
    jr z,vpIntExpr
    call vpPaint
    ld a,(ix+2)
    call vpInfo
    call vpMove
vpIntExpr:
    ld a,(ix+1)
    call vpPaint
    ld a,(ix+1)
    call vpInfo
    inc de
    call vpMove
    xor a
    ld (vpDrawStyle),a
    ld a,101
    call vpChar
    ld a,(ix+3)
    jp vpChar
vpIntSign:
    .db 12,18,16,16,16,16,16,32,32,32,64,64,64,64,64,144,96

; Atom glyphs are full height with an optional leading sign.
vpMathSpan:
    ld a,(vpStyle)
    or a
    jp nz,vpSpan
    ld a,b
    call vpAt
    ld d,0
    cp '-'
    jr z,vpMathSign
    cp '+'
    jr nz,vpCheckMark
vpMathSign:
    ld d,a
    inc hl
vpCheckMark:
    ld a,c
    sub b
    ld e,a
    ld a,d
    or a
    jr z,vpMarkLen
    dec e
vpMarkLen:
    ld a,e
    cp 5
    jr z,vpMarkGamma
    cp 3
    jr z,vpMarkInf
    cp 2
    jp nz,vpSpan
    ld a,(hl)
    cp 'P'
    jp nz,vpSpan
    inc hl
    ld a,(hl)
    cp 'I'
    jp nz,vpSpan
    ld b,100
    jr vpMark
vpGammaWord: .db "GAMMA("
vpMarkGamma:
    ld a,(vpLen)
    cp c
    jp z,vpSpan
    push bc
    push de
    ld de,vpGammaWord
    ld b,6
vpGammaTest:
    ld a,(de)
    cp (hl)
    jr nz,vpGammaDone
    inc hl
    inc de
    djnz vpGammaTest
vpGammaDone:
    pop de
    pop bc
    jp nz,vpSpan
    ld b,103
    jr vpMark
vpMarkInf:
    ld a,(hl)
    cp 'I'
    jp nz,vpSpan
    inc hl
    ld a,(hl)
    cp 'N'
    jp nz,vpSpan
    inc hl
    ld a,(hl)
    cp 'F'
    jp nz,vpSpan
    ld b,99
vpMark:
    ld c,d
    ld a,vpSymbol
    call vpNew
    ld hl,6
    ld a,b
    cp 99
    jr nz,vpMarkWidth
    ld l,8
vpMarkWidth:
    ld a,c
    or a
    jr z,vpNoSign
    ld de,6
    add hl,de
vpNoSign:
    ld bc,$0303
    jp vpMetric
vpMarkInk:
    xor a
    ld (vpDrawStyle),a
    ld a,(ix+2)
    or a
    call nz,vpChar
    ld a,(ix+1)
    jp vpChar
