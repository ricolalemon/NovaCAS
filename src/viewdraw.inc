; Plot one clipped point using the complete signed X coordinate and
; unsigned Y. The measured height limit prevents an off-screen point
; from wrapping into the 48-pixel viewport. Borders never get touched.
; HL=x, A=y, preserve BC DE HL.
vpPixel:
    cp 8
    ret c
    cp 56
    ret nc
    bit 7,h
    ret nz
    push af
    ld a,h
    or a
    jr nz,vpOff
    ld a,l
    cp 96
    jr nc,vpOff
    pop af
    push hl
    push de
    push bc
    ld c,l
    ld l,a
    ld h,0
    add hl,hl
    ld d,h
    ld e,l
    add hl,hl
    add hl,de
    add hl,hl
    ld de,lcd
    add hl,de
    ld a,c
    and 7
    ld b,a
    srl c
    srl c
    srl c
    ld d,0
    ld e,c
    add hl,de
    ld a,b
    or a
    ld a,$80
    jr z,vpLit
vpBit:
    rrca
    djnz vpBit
vpLit:
    or (hl)
    ld (hl),a
    pop bc
    pop de
    pop hl
    ret
vpOff:
    pop af
    ret

; Horizontal stroke, HL=x, DE=length, A=y.
vpLine:
    ld c,a
vpStroke:
    ld a,d
    or e
    ret z
    ld a,c
    call vpPixel
    inc hl
    dec de
    jr vpStroke

vpPaint:
    push ix
    call vpIndex
    ld hl,(vpX)
    push hl
    ld a,(vpY)
    push af
    call vpBody
    pop af
    ld (vpY),a
    pop hl
    ld (vpX),hl
    pop ix
    ret
vpInfo:
    push ix
    call vpIndex
    ld e,(ix+4)
    ld d,(ix+5)
    ld b,(ix+6)
    ld c,(ix+7)
    pop ix
    ret
vpWidth:
    ld e,(ix+4)
    ld d,(ix+5)
    ret
vpMove:
    ld hl,(vpX)
    add hl,de
    ld (vpX),hl
    ret
vpBody:
    ld a,(ix+0)
    or a
    jp z,vpLetters
    cp vpSymbol
    jp z,vpMarkInk
    cp vpInt
    jp z,vpIntegralInk
    cp vpStack
    jr z,vpStackDraw
    cp '/'
    jr z,vpFraction
    cp vpRad
    jp z,vpRadical
    cp vpPar
    jp z,vpParen
    cp vpAbs
    jp z,vpParen
    ld a,(ix+1)
    call vpPaint
    ld a,(ix+1)
    call vpInfo
    call vpMove
    ld a,(ix+0)
    cp vpJoin
    jr z,vpLast
    cp '^'
    jr z,vpSuperscript
    ld a,(ix+3)
    ld (vpDrawStyle),a
    ld a,(ix+0)
    call vpChar
vpLast:
    ld a,(ix+2)
    jp vpPaint
vpSuperscript:
    ld a,(vpY)
    sub b
    push af
    ld a,(ix+2)
    call vpInfo
    pop af
    sub c
    ld (vpY),a
    jr vpLast

vpFraction:
    call vpWidth
    dec de
    dec de
    ld hl,(vpX)
    inc hl
    ld a,(vpY)
    call vpLine
vpStackDraw:
    ld hl,(vpX)
    push hl
    ld a,(vpY)
    push af
    ld a,(ix+1)
    call vpCenterPart
    ld a,(vpY)
    sub c
    sub 2
    ld (vpY),a
    ld a,(ix+1)
    call vpPaint
    pop af
    ld (vpY),a
    pop hl
    ld (vpX),hl
    ld a,(ix+2)
    call vpCenterPart
    ld a,(vpY)
    add a,b
    add a,2
    ld (vpY),a
    jr vpLast
vpCenterPart:
    call vpInfo
    ld l,(ix+4)
    ld h,(ix+5)
    or a
    sbc hl,de
    srl h
    rr l
    ex de,hl
    jp vpMove

vpParen:
    ld hl,(vpX)
    inc hl
    ld de,1
    call vpSide
    call vpWidth
    ld hl,(vpX)
    add hl,de
    dec hl
    dec hl
    dec hl
    ld de,-1
    call vpSide
    ld de,4
    call vpMove
    ld a,(ix+1)
    jp vpPaint
vpSide:
    ld a,(vpY)
    sub (ix+6)
    ld c,a
    ld a,(ix+6)
    add a,(ix+7)
    ld b,a
    ld a,(ix+0)
    cp vpAbs
    jr z,vpBarSide
    add hl,de
    add hl,de
    ld a,c
    call vpPixel
    inc c
    or a
    sbc hl,de
    ld a,c
    call vpPixel
    inc c
    or a
    sbc hl,de
    dec b
    dec b
    dec b
    call vpVerticalLine
    add hl,de
    ld a,c
    call vpPixel
    inc c
    add hl,de
    ld a,c
    jp vpPixel
vpBarSide:
    inc b
vpVerticalLine:
    ld a,c
    call vpPixel
    inc c
    djnz vpVerticalLine
    ret

vpRadical:
    ld hl,(vpX)
    ld de,6
    add hl,de
    push hl
    call vpWidth
    ld a,e
    sub 7
    ld e,a
    jr nc,vpRadWidth
    dec d
vpRadWidth:
    ld a,(vpY)
    sub (ix+6)
    call vpLine
    pop hl
    ld a,(vpY)
    sub (ix+6)
    ld c,a
    ld a,(ix+6)
    add a,(ix+7)
    sub 3
    ld b,a
    call vpVerticalLine
    ld b,3
vpCheck:
    dec hl
    ld a,c
    call vpPixel
    inc c
    djnz vpCheck
    dec c
    dec hl
    ld a,c
    call vpPixel
    dec c
    ld a,c
    call vpPixel
    dec hl
    dec c
    ld a,c
    call vpPixel
    dec hl
    ld a,c
    call vpPixel
    ld de,8
    call vpMove
    ld a,(ix+1)
    jp vpPaint

vpLetters:
    ld a,(ix+3)
    ld (vpDrawStyle),a
    ld b,(ix+1)
vpLetter:
    ld a,b
    cp (ix+2)
    ret nc
    call vpAt
    call vpChar
    inc b
    jr vpLetter
vpChar:
    push bc
    cp 32
    jr c,vpUnknown
    cp 96
    jr c,vpOK
    cp 104
    jr nc,vpUnknown
    ld b,a
    ld a,(vpDrawStyle)
    or a
    ld a,b
    jr z,vpOK
vpUnknown:
    ld a,'?'
vpOK:
    sub 32
    ld l,a
    ld h,0
    ld a,(vpDrawStyle)
    or a
    jr nz,vpSmall
    ld d,h
    ld e,l
    add hl,hl
    add hl,hl
    add hl,hl
    or a
    sbc hl,de
    ld de,vpFont
    add hl,de
    ld a,(vpY)
    sub 3
    ld c,a
    ld b,7
vpGlyph:
    ld a,(hl)
    inc hl
    call vpBits
    inc c
    djnz vpGlyph
    ld de,6
    jr vpAdvanceChar
vpSmall:
    add hl,hl
    ld de,panel_font
    add hl,de
    ld a,(hl)
    inc hl
    ld h,(hl)
    ld l,a
    ld a,(vpY)
    sub 2
    ld c,a
    ld b,5
vpSmallGlyph:
    ld a,h
    and $e0
    call vpBits
    add hl,hl
    add hl,hl
    add hl,hl
    inc c
    djnz vpSmallGlyph
    ld de,4
vpAdvanceChar:
    call vpMove
    pop bc
    ret
vpBits:
    or a
    ret z
    push hl
    ld hl,(vpX)
vpBitsMore:
    add a,a
    jr nc,vpClearBit
    push af
    ld a,c
    call vpPixel
    pop af
vpClearBit:
    inc hl
    or a
    jr nz,vpBitsMore
    pop hl
    ret
